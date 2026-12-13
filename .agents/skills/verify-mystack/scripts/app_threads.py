"""Dispatch one fresh top-level Codex conversation per remote task checkout."""
import concurrent.futures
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

from delegation import InvalidDelegation, request, snapshot, summarize, validate
from pstack_home import launch, profile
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

    def __init__(self, cwd, evidence=None, stop=None):
        self.evidence, self.stop = evidence or cwd / "raw", stop
        self.cwd = cwd
        self.events = queue.Queue()
        self.completed = {}
        self.progress = time.monotonic()
        self.serial = 0
        self.home = self.cwd / "home"
        self.skill = self.home / "skills/poteto-mode/SKILL.md"

    def __enter__(self):
        command, env, self.version = launch(self.home)
        print("Using", self.version, "with subagents v1", flush=True)
        self.evidence.mkdir(parents=True, exist_ok=True)
        # Let the process write diagnostics directly, including errors after the last event.
        with (self.evidence / "stderr.txt").open("xb") as diagnostics:
            self.proc = subprocess.Popen(
                command, cwd=self.cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=diagnostics)
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()
        return self

    def read(self):
        try:
            with (self.evidence / "events.jsonl").open("xb", buffering=0) as out:
                for line in self.proc.stdout:
                    out.write(line)
                    self.events.put(line)
        except OSError as exc:
            self.events.put(exc)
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
            self.reader.join(timeout=5)
            require(not self.reader.is_alive(), "Incomplete server log")
            self.proc.stdout.close()
        if exc_type is None:
            require(self.proc.returncode == 0, "Codex app-server exited abnormally")

    def send(self, **message):
        if message.get("method") == "turn/start":
            (self.evidence / "request.json").write_text(json.dumps(message), encoding="utf8")
        self.proc.stdin.write(json.dumps(message).encode() + b"\n")
        self.proc.stdin.flush()

    def receive(self, deadline, *, tick=False):
        while True:
            if self.stop and self.stop.is_set():
                raise Blocked("Another task lost v1 delegation")
            try:
                line = self.events.get(timeout=max(0, min(1, deadline - time.monotonic())))
                break
            except queue.Empty as exc:
                if time.monotonic() < deadline:
                    continue
                if tick:
                    return None
                raise Blocked("Timed out waiting for Codex app-server") from exc
        if isinstance(line, OSError):
            raise Blocked(f"Could not save app-server events: {line}")
        require(line, "Codex app-server disconnected")
        message = json.loads(line)
        method = message.get("method")
        if not method:
            return message
        if "id" in message:
            raise InvalidDelegation(f"Unexpected server request {method}. No approvals granted.")
        data = message.get("params", {})
        if method == "error" and not data.get("willRetry"):
            error = data.get("error") or {}
            if error.get("codexErrorInfo") in ("unauthorized", "usageLimitExceeded"):
                raise InvalidDelegation(f"Codex access unavailable: {error.get('message')}")
        if method in ("item/started", "item/completed", "turn/completed"):
            self.progress = time.monotonic()
        if method == "turn/completed":
            self.completed[data["threadId"], data["turn"]["id"]] = data["turn"]
        return None

    def wait(self, thread, turn):
        """Wait for the requested top-level turn. Let pstack handle its own workers."""
        self.progress = time.monotonic()
        end = self.progress + 1800
        while (thread, turn) not in self.completed:
            deadline = min(end, self.progress + 300)
            if time.monotonic() >= deadline:
                self.send(id=self.serial + 1, method="turn/interrupt",
                          params=dict(threadId=thread, turnId=turn))
                raise Blocked("Task reached its time or idle limit")
            require(self.receive(deadline, tick=True) is None, "Unexpected RPC response")
        result = self.completed[thread, turn]
        if result["status"] != "completed" or result.get("error"):
            raise Blocked(f"Parent turn {result['status']}: {result.get('error')}")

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

    def initialize(self):
        self.call("initialize", clientInfo={"name": "verify_mystack", "version": "1"})
        self.send(method="initialized", params={})

    def doctor(self, model, effort):
        self.initialize()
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
        self.probe_job = self.solve("preflight", folder, prompt, ("output.txt",), model, effort)
        if (folder / "output.txt").read_text(encoding="utf-8-sig").strip() != nonce:
            raise Blocked("Sandbox read/write probe failed. Check standalone CLI and MXC.")
        print("Verified sandbox read/write and v1 delegation", flush=True)

    def solve(self, task, folder, original, names, model, effort):
        cwd = folder.resolve()
        result = self.call("thread/start", model=model, cwd=str(cwd), ephemeral=True,
                           approvalPolicy="never", sandbox="workspace-write",
                           config={"model_reasoning_effort": effort, "sandbox_workspace_write": {
                               "network_access": False, "exclude_tmpdir_env_var": True,
                               "exclude_slash_tmp": True}})
        thread = fresh_thread(result, cwd, model, effort)
        initial = snapshot(cwd, names)
        if task == "preflight":
            prompt = ("This is a sandbox probe. Use exactly one writer and one independent "
                      "read-only reviewer. Stay read-only yourself. The reviewer must run a "
                      "command and end their own report with ACCEPT or REJECT. Collect both "
                      "reports before returning. " + original.decode())
            inputs = [{"type": "text", "text": prompt}]
        else:
            inputs = [{"type": "text", "text": request(original, names)},
                      {"type": "skill", "name": "poteto-mode", "path": str(self.skill)}]
        result = self.call("turn/start", threadId=thread, model=model, effort=effort, input=inputs)
        turn = result["turn"]["id"]
        print("Started", task, thread, turn, flush=True)
        self.wait(thread, turn)
        delegates = summarize(self.evidence / "events.jsonl", thread, turn)
        job = dict(thread=thread, turn=turn, status="completed", initial=initial,
                   final=snapshot(cwd, names), delegates=delegates, probe=task == "preflight")
        validate(job)
        return job


def collect(work, prompts, tasks, context, attempt):
    """Each checkout gets a fresh process. Only the caller writes checkpoints."""
    stop = threading.Event()

    def run(task):
        with checkout_root() as tmp:
            install = profile(tmp, context["install"]["release"])
            require(install == context["install"], "Profile changed after preflight")
            with Server(tmp, attempt.proof / "raw" / task, stop) as server:
                require(server.version == context["cli"], "CLI changed after preflight")
                server.initialize()
                return server.solve(task, work[task], prompts[task], tasks[task][0],
                                    context["model"], context["effort"])

    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as pool:
        futures = {pool.submit(run, task): task for task in work}
        for future in concurrent.futures.as_completed(futures):
            task = futures[future]
            try:
                job = future.result()
                attempt.save(task, job, work[task])
            except InvalidDelegation:
                stop.set()
                raise
            except (Blocked, ValueError, OSError, subprocess.SubprocessError) as exc:
                failures.append(f"{task}: {exc}")
                print("Incomplete", failures[-1], flush=True)
    if failures:
        raise Blocked("; ".join(failures))
