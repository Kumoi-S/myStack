"""Dispatch one fresh top-level Codex conversation per remote task checkout."""
import json
import os
import queue
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from verify import Blocked, require


@contextmanager
def checkout_root():
    # Windows sandbox users cannot traverse an owner-only TemporaryDirectory parent.
    if os.name != "nt":
        with tempfile.TemporaryDirectory() as tmp:
            yield Path(tmp)
        return
    root = Path(tempfile.gettempdir()).resolve() / ("mystack-e2e-" + uuid.uuid4().hex)
    root.mkdir()

    def retry_readonly(func, path, exc):
        if not isinstance(exc, PermissionError) or func is not os.unlink:
            raise exc
        os.chmod(path, stat.S_IWRITE)
        func(path)

    try:
        yield root
    finally:
        require(root.resolve() == root, "Refusing redirected checkout root")
        shutil.rmtree(root, onexc=retry_readonly)


def fresh_thread(result, cwd, model, effort):
    thread = result["thread"]
    require(thread["id"] and thread["ephemeral"] and not thread["turns"]
            and not thread.get("parentThreadId") and not thread.get("forkedFromId")
            and thread["source"] in ("appServer", "vscode") and Path(thread["cwd"]).resolve() == cwd,
            "Expected a fresh app-server thread in the task checkout")
    require(result["approvalPolicy"] == "never" and result["sandbox"]["type"] == "workspaceWrite"
            and not result["sandbox"].get("writableRoots")
            and not result["sandbox"].get("networkAccess"), "Unexpected thread permissions")
    if (result["model"], result["reasoningEffort"]) != (model, effort):
        raise Blocked("Codex changed the selected model or effort")
    return thread["id"]


class Server:
    """One stdio connection. Notifications may arrive before later RPC replies."""

    def __init__(self, cwd):
        self.cwd = cwd
        self.events = queue.Queue()
        self.finished = {}
        self.serial = 0

    def __enter__(self):
        # A standalone server cannot use the Desktop parent thread's runtime pipes.
        env = {k: v for k, v in os.environ.items()
               if (not k.startswith("CODEX_") or k in ("CODEX_HOME", "CODEX_API_KEY"))
               and k not in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")}
        self.proc = subprocess.Popen(
            ["codex", "app-server", "--stdio", "--disable", "multi_agent",
             "--disable", "multi_agent_v2", "--disable", "apps", "--disable", "plugins"],
            cwd=self.cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL)
        threading.Thread(target=self.read, daemon=True).start()
        return self

    def read(self):
        try:
            for line in self.proc.stdout:
                self.events.put(line)
        finally:
            self.events.put(None)

    def __exit__(self, *_):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=15)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            self.proc.kill()
            self.proc.wait()
        finally:
            self.proc.stdout.close()
        require(self.proc.returncode == 0, "Codex app-server exited abnormally")

    def send(self, **message):
        self.proc.stdin.write(json.dumps(message).encode() + b"\n")
        self.proc.stdin.flush()

    def receive(self, deadline):
        try:
            line = self.events.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty as exc:
            raise Blocked("Timed out waiting for Codex app-server") from exc
        require(line, "Codex app-server disconnected")
        message = json.loads(line)
        method = message.get("method")
        if not method:
            return message
        if "id" in message:
            raise Blocked(f"Unexpected server request {method}. No approvals granted.")
        data = message.get("params", {})
        if method == "turn/completed":
            turn = data["turn"]
            key = (data["threadId"], turn["id"])
            require(key not in self.finished, "Duplicate turn completion")
            self.finished[key] = turn
        elif method == "model/rerouted":
            raise Blocked("Codex rerouted the selected model")
        elif method in ("item/started", "item/completed"):
            require(data["item"]["type"] not in ("collabAgentToolCall", "subAgentActivity"),
                    "Nested delegation is outside the benchmark")
            if method == "item/completed" and data["item"]["type"] in ("commandExecution", "fileChange"):
                print("Tool", data["threadId"], data["item"]["type"], data["item"]["status"], flush=True)
                if "runtime provisioning service is unavailable" in (data["item"].get("aggregatedOutput") or ""):
                    raise Blocked("Use standalone Codex CLI on PATH. The Desktop runtime is unavailable.")
        return None

    def call(self, method, **params):
        self.serial += 1
        self.send(id=self.serial, method=method, params=params)
        deadline = time.monotonic() + 90
        while True:
            reply = self.receive(deadline)
            if reply is not None:
                require(reply["id"] == self.serial, "Unexpected app-server reply")
                if "error" in reply:
                    raise Blocked(f"{method} failed: {reply['error']['message']}")
                return reply["result"]

    def doctor(self, model, effort):
        self.call("initialize", clientInfo={"name": "verify_mystack", "version": "1"})
        self.send(method="initialized", params={})
        cursor = None
        while True:
            page = self.call("model/list", includeHidden=True, cursor=cursor)
            for item in page["data"]:
                if item["model"] == model and effort in {
                        v["reasoningEffort"] for v in item["supportedReasoningEfforts"]}:
                    print("Codex app-server supports", model, effort, flush=True)
                    return
            cursor = page.get("nextCursor")
            if not cursor:
                raise Blocked("Check the selected model and effort in Codex app-server")

    def solve(self, work, prompts, tasks, model, effort):
        jobs = {}
        for task in tasks:
            cwd = work[task].resolve()
            result = self.call("thread/start", model=model, cwd=str(cwd), ephemeral=True,
                               approvalPolicy="never", sandbox="workspace-write",
                               config={"model_reasoning_effort": effort, "sandbox_workspace_write": {
                                   "network_access": False, "exclude_tmpdir_env_var": True,
                                   "exclude_slash_tmp": True}})
            thread = fresh_thread(result, cwd, model, effort)
            require(thread not in jobs, "Codex reused a thread")
            jobs[thread] = task
            print("Thread", task, thread, flush=True)
        pending = {}
        for thread, task in jobs.items():
            editable = ", ".join(tasks[task][0])
            prompt = (f"Implement the task below in this checkout. Edit only {editable}. "
                      "Work independently. Do not delegate or use other directories, network, "
                      "or Git operations. Leave no generated files. The verifier holds all tests "
                      "and runs them separately, including make test. Do not run the tests.\n\n"
                      + prompts[task].decode())
            result = self.call("turn/start", threadId=thread, model=model, effort=effort,
                               input=[{"type": "text", "text": prompt}])
            turn = result["turn"]["id"]
            require(turn, "Missing turn ID")
            pending[thread, turn] = task
            print("Turn", task, turn, flush=True)
        deadline = time.monotonic() + 900
        receipts = {}
        while pending:
            for key in list(self.finished):
                turn = self.finished.pop(key)
                require(key in pending, "Completion from an unrelated thread or turn")
                task = pending.pop(key)
                require(turn["status"] == "completed" and not turn.get("error"),
                        f"{task} turn {turn['status']}: {turn.get('error')}")
                receipts[task] = dict(thread=key[0], turn=key[1], status="completed")
                print("Completed", task, flush=True)
            if pending:
                require(self.receive(deadline) is None, "Unexpected RPC response")
        return receipts
