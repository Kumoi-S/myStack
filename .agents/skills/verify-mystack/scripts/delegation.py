"""Check v1 delegation from app-server events, never from a coordinator's claims."""
import hashlib
import time
from pathlib import Path

from verify import Blocked, require

MAX_REPAIRS = 2
TASK_SECONDS = 1800
IDLE_SECONDS = 300


class InvalidDelegation(Blocked):
    """No task from this attempt may count as end-to-end evidence."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def request(prompt, editable):
    return (f"Use $poteto-mode to complete this task. Coordinate read-only. Delegate all edits, "
            "including repairs. I need an independent read-only review of the finished work. "
            "Have the reviewer end their own report with ACCEPT or REJECT. Resolve in-scope defects. "
            "Wait for every delegate to finish.\n"
            f"Stay in this checkout. Only change {', '.join(editable)}. Local functional checks "
            "are welcome. Leave no scratch files. The coordinator owns Git, GitHub, make test "
            "and the official tests. No network or other projects.\n\n" + prompt.decode())


def verdict(report):
    tag = report.strip().split("\n")[-1].strip(" *.\x60").upper()
    return tag if tag in ("ACCEPT", "REJECT") else ""


def validate(job):
    """Recheck the ordered receipts before reusing or grading an answer."""
    require(job["thread"] and job["turn"] and job["status"] == "completed", "Incomplete parent")
    seen = {job["thread"], job["turn"]}
    current = job["initial"]
    writers = 0
    accepted = False
    repairs = 0
    rejected = False
    for child in job["delegates"]:
        require(child["thread"] and child["turn"] and child["thread"] != child["turn"]
                and not seen.intersection((child["thread"], child["turn"])), "Repeated child")
        seen.update([child["thread"], child["turn"]])
        require(child["completed"] and child["reportTurn"] == child["turn"]
                and child["parent"] == job["thread"]
                and child["parentTurn"] == job["turn"] and child["report"].strip(),
                "Missing independent child result")
        if child["before"] != child["after"]:
            require(child["worked"] and child["before"] == current, "Unattributed edit")
            current = child["after"]
            writers += 1
            repairs += int(rejected)
            rejected = accepted = False
        elif child["verdict"] or verdict(child["report"]):
            require(child["verdict"] == verdict(child["report"]), "Mismatched reviewer verdict")
            require(writers and child["checked"] and not child["edited"]
                    and child["after"] == current, "Reviewer did not inspect the latest solution")
            if child["verdict"] == "REJECT":
                rejected = True
            accepted = child["verdict"] == "ACCEPT" and not rejected
    require(writers and accepted and current == job["final"] and repairs <= MAX_REPAIRS,
            "Missing implementation or independent acceptance after the last edit")
    return seen


class Trail:
    def __init__(self, task, thread, cwd, editable):
        self.task, self.thread, self.cwd, self.editable = task, thread, cwd, editable
        self.start = self.progress = time.monotonic()
        self.initial = self.snapshot()
        self.done = False
        self.turn = None
        self.children = {}
        self.commands = {}
        self.rejections = 0

    def snapshot(self):
        result = []
        for name in self.editable:
            path = self.cwd / name
            require(path.resolve() == path and path.stat().st_nlink == 1, "Redirected task file")
            result.append(sha(path.read_bytes()))
        return result

    def deadline(self):
        return min(self.start + TASK_SECONDS, self.progress + IDLE_SECONDS)

    def tool(self, sender, turn, item):
        if sender != self.thread and item["type"] == "agentMessage" and item.get("phase") == "final_answer":
            child = self.children[sender]
            if child.get("reportTurn") or not item["text"].strip():
                raise InvalidDelegation(f"{self.task}: duplicate or empty final answer")
            child.update(reportTurn=turn, report=item["text"].strip())
            return
        if item["type"] in ("commandExecution", "fileChange"):
            if sender == self.thread:
                # A parent shell can bypass the patch tool. Reject ambiguous overlapping edits too.
                if item["type"] == "commandExecution":
                    before = self.commands.pop(item["id"], None)
                    if before != self.snapshot():
                        raise InvalidDelegation(f"{self.task}: unverified write during parent command")
                if item["type"] == "fileChange" and item["status"] == "completed":
                    names = [Path(change["path"]).name for change in item.get("changes", [])]
                    raise InvalidDelegation(f"{self.task}: coordinator edited {names} directly")
                return
            child = self.children[sender]
            if item["status"] == "completed":
                child["worked"] = True
                child["edited"] |= item["type"] == "fileChange"
                child["checked"] |= item["type"] == "commandExecution" and item.get("exitCode") == 0
            return
        if item["type"] != "collabAgentToolCall":
            return
        if sender != self.thread or item["senderThreadId"] != sender or turn != self.turn:
            raise InvalidDelegation("Unexpected delegation outside the active parent turn")
        states = item.get("agentsStates") or {}
        if item["status"] != "completed" or any(
                state["status"] in ("errored", "notFound", "shutdown", "interrupted")
                for state in states.values()):
            print("Failed v1 call", self.task, sender, turn, item.get("id"), item["tool"],
                  item["status"], item.get("receiverThreadIds"), states, flush=True)
            raise InvalidDelegation(f"{self.task}: v1 {item['tool']} failed. "
                                    "Stop and report the failed call. See threads.txt for details.")
        if item["tool"] == "spawnAgent":
            if len(item["receiverThreadIds"]) != 1:
                raise InvalidDelegation("Missing or ambiguous delegate")
            child, = item["receiverThreadIds"]
            if not child or child in self.children:
                raise InvalidDelegation("Missing or repeated delegate")
            self.children[child] = dict(thread=child, parent=sender, parentTurn=turn,
                                        model=item.get("model"), effort=item.get("reasoningEffort"),
                                        before=self.snapshot(), completed=False, waited=False,
                                        worked=False, edited=False, checked=False, verdict="", report="")
            return child
        if item["tool"] in ("sendInput", "resumeAgent"):
            raise InvalidDelegation(f"{self.task}: expected fresh delegates")
        if item["tool"] == "wait":
            for key, state in states.items():
                require(key in self.children, "Unrelated delegate")
                if state["status"] != "completed":
                    continue
                child = self.children[key]
                message = (state.get("message") or "").strip()
                if message and child["report"] and child["report"] != message:
                    raise InvalidDelegation(f"{self.task}: inconsistent child reports")
                child["waited"] = True

    def complete_child(self, sender, turn):
        child = self.children[sender]
        if child["completed"] or child.get("reportTurn") != turn:
            raise InvalidDelegation(f"{self.task}: missing or duplicate final answer for {sender} {turn}")
        child.update(turn=turn, completed=True, after=self.snapshot())
        if child["before"] == child["after"]:
            child["verdict"] = verdict(child["report"])
            self.rejections += int(child["verdict"] == "REJECT")
        print("Child completed", self.task, sender, turn, child["verdict"] or "reported", flush=True)

    def finish(self):
        missing = [k for k, c in self.children.items() if not c["completed"]]
        if self.commands or not self.done or not self.children or missing:
            raise InvalidDelegation(f"{self.task}: incomplete v1 run. Pending children {missing}, "
                                    f"open parent commands {list(self.commands)}")
        job = dict(thread=self.thread, turn=self.turn, status="completed", initial=self.initial,
                   final=self.snapshot(), delegates=list(self.children.values()),
                   seconds=round(time.monotonic() - self.start, 2))
        if not any(c["before"] != c["after"] for c in self.children.values()):
            raise InvalidDelegation(f"{self.task}: no evidence of delegated implementation")
        if not any(c["checked"] and c["before"] == c["after"] for c in self.children.values()):
            raise InvalidDelegation(f"{self.task}: missing independent verification")
        validate(job)
        return job
