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

from delegation import InvalidDelegation, MAX_REPAIRS, Trail, request
from pstack_home import launch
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
        self.owners = {}
        self.cancelled = set()
        self.serial = 0
        self.home = self.cwd / "home"
        self.skill = self.home / "skills/poteto-mode/SKILL.md"

    def __enter__(self):
        command, env, self.version = launch(self.home)
        print("Using", self.version, "with subagents v1", flush=True)
        self.proc = subprocess.Popen(
            command, cwd=self.cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL)
        threading.Thread(target=self.read, daemon=True).start()
        return self

    def read(self):
        try:
            for line in self.proc.stdout:
                self.events.put(line)
        finally:
            self.events.put(None)

    def __exit__(self, exc_type, *_):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=15)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            self.proc.kill()
            self.proc.wait()
        finally:
            self.proc.stdout.close()
        if exc_type is None:
            require(self.proc.returncode == 0, "Codex app-server exited abnormally")

    def send(self, **message):
        self.proc.stdin.write(json.dumps(message).encode() + b"\n")
        self.proc.stdin.flush()

    def receive(self, deadline, *, tick=False):
        try:
            line = self.events.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty as exc:
            if tick:
                return None
            raise Blocked("Timed out waiting for Codex app-server") from exc
        require(line, "Codex app-server disconnected")
        message = json.loads(line)
        method = message.get("method")
        if not method:
            return message
        if "id" in message:
            raise InvalidDelegation(f"Unexpected server request {method}. No approvals granted.")
        data = message.get("params", {})
        if method == "error":
            print("App-server error", data.get("threadId"), data.get("turnId"),
                  data.get("error"), "retrying", data.get("willRetry"), flush=True)
        if method == "model/rerouted":
            raise InvalidDelegation("Codex rerouted the selected model")
        if method == "item/completed":
            item = data["item"]
            if "runtime provisioning service is unavailable" in (item.get("aggregatedOutput") or ""):
                raise Blocked("Use standalone Codex CLI on PATH")
        if method in ("turn/completed", "item/started", "item/completed"):
            self.observe(method, data)
        return None

    def observe(self, method, data):
        sender = data["threadId"]
        trail = self.owners.get(sender)
        if not trail:
            if method == "turn/completed":
                raise InvalidDelegation("Unknown turn completion")
            return
        if trail.thread in self.cancelled:
            return
        if method == "item/started":
            item = data["item"]
            if sender == trail.thread and item["type"] == "commandExecution":
                trail.commands[item["id"]] = trail.snapshot()
            return
        trail.progress = time.monotonic()
        if method == "item/completed":
            child = trail.tool(sender, data["turnId"], data["item"])
            if child:
                if child in self.owners:
                    raise InvalidDelegation("Reused a thread")
                self.owners[child] = trail
                print("Delegate", trail.task, child, data["item"].get("model"),
                      data["item"].get("reasoningEffort"), flush=True)
            return
        turn = data["turn"]
        if turn["status"] != "completed" or turn.get("error"):
            raise InvalidDelegation(f"{trail.task}: {sender} turn {turn['status']}: {turn.get('error')}")
        if sender == trail.thread:
            require(turn["id"] == trail.turn and not trail.done,
                    "Wrong or repeated parent turn")
            trail.done = True
        else:
            trail.complete_child(sender, turn["id"])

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
                    self.probe(model, effort)
                    return
            cursor = page.get("nextCursor")
            if not cursor:
                raise Blocked("Check the selected model and effort in Codex app-server")

    def probe(self, model, effort):
        page = self.call("skills/list", cwds=[str(self.cwd)], forceReload=True)["data"][0]
        enabled = {Path(s["path"]).resolve() for s in page["skills"]
                   if s.get("enabled", True) and s["scope"] != "system"}
        require(enabled == set((self.home / "skills").glob("*/SKILL.md")),
                "Unexpected skills in isolation")
        folder = self.cwd / "preflight"
        folder.mkdir()
        nonce = uuid.uuid4().hex
        (folder / "input.txt").write_text(nonce, encoding="ascii")
        (folder / "output.txt").write_text("empty", encoding="ascii")
        prompt = b"Copy the contents of input.txt to output.txt. Verify the copy with a shell command."
        jobs = self.solve({"preflight": folder}, {"preflight": prompt},
                          {"preflight": (("output.txt",), {})}, model, effort)
        if (folder / "output.txt").read_text(encoding="utf-8-sig").strip() != nonce:
            raise Blocked("Sandbox read/write probe failed. Check standalone CLI and MXC.")
        print("Verified sandbox read/write and v1 delegation", flush=True)
        self.probe_job = jobs["preflight"]

    def solve(self, work, prompts, tasks, model, effort, save=None):
        pending = {}
        for task, folder in work.items():
            cwd = folder.resolve()
            result = self.call("thread/start", model=model, cwd=str(cwd), ephemeral=True,
                               approvalPolicy="never", sandbox="workspace-write",
                               config={"model_reasoning_effort": effort, "sandbox_workspace_write": {
                                   "network_access": False, "exclude_tmpdir_env_var": True,
                                   "exclude_slash_tmp": True}})
            thread = fresh_thread(result, cwd, model, effort)
            require(thread not in self.owners, "Codex reused a thread")
            trail = Trail(task, thread, cwd, tasks[task][0])
            self.owners[thread] = pending[task] = trail
        for task, trail in pending.items():
            prompt = request(prompts[task], tasks[task][0])
            if task == "preflight":
                prompt = ("This is a sandbox probe. Use exactly one writer and one independent "
                          "read-only reviewer. Stay read-only yourself. The reviewer must run a "
                          "command and end their own report with ACCEPT or REJECT. Collect both "
                          "reports before returning. " + prompts[task].decode())
            inputs = [{"type": "text", "text": prompt}]
            if task != "preflight":
                inputs.append({"type": "skill", "name": "poteto-mode", "path": str(self.skill)})
            result = self.call("turn/start", threadId=trail.thread, model=model, effort=effort, input=inputs)
            trail.turn = result["turn"]["id"]
            require(trail.turn, "Missing turn ID")
            print("Started", task, trail.thread, trail.turn, flush=True)
        jobs, failures = {}, []
        while pending:
            for task, trail in list(pending.items()):
                if trail.done:
                    try:
                        job = trail.finish()
                    except ValueError as exc:
                        failures.append(f"{task}: {exc}")
                        print("Rejected", failures[-1], flush=True)
                        del pending[task]
                        continue
                    if save:
                        save(task, job)
                    jobs[task] = job
                    print("Accepted", task, job["seconds"], "seconds", flush=True)
                    del pending[task]
                elif trail.rejections > MAX_REPAIRS or time.monotonic() >= trail.deadline():
                    if not trail.children:
                        raise InvalidDelegation(f"{task}: timeout before any v1 delegation")
                    reason = "repair limit" if trail.rejections > MAX_REPAIRS else "time or idle limit"
                    failures.append(f"{task}: {reason}")
                    self.cancelled.add(trail.thread)
                    self.call("turn/interrupt", threadId=trail.thread, turnId=trail.turn)
                    del pending[task]
            if pending:
                deadline = min(t.deadline() for t in pending.values())
                require(self.receive(deadline, tick=True) is None, "Unexpected RPC response")
        if failures:
            raise Blocked("; ".join(failures) + ". See per-task evidence before retrying.")
        return jobs
