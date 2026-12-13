"""Read a finished task's v1 events. Playbook decisions belong to an independent reader."""
import hashlib
import json

from verify import Blocked, require


class InvalidDelegation(Blocked):
    """No task from this attempt may count as end-to-end evidence."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def request(prompt, editable):
    return ("Use $poteto-mode for this task. Include an independent review of the final solution.\n"
            f"Keep the final diff to {', '.join(editable)}. Stay in this checkout. "
            "Leave Git, GitHub and official tests to the external verifier. "
            "No network or other projects.\n\n" + prompt.decode())


def snapshot(folder, names):
    result = []
    for name in names:
        path = folder / name
        require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
                "Missing or redirected task file")
        result.append(sha(path.read_bytes()))
    return result


def summarize(log, parent, turn):
    """Join successful spawns, actions, reports and completed turns by their actual IDs."""
    spawned, turns, finished = {}, {}, set()
    with log.open(encoding="utf8") as events:
        for line, raw in enumerate(events, 1):
            event = json.loads(raw)
            method, data = event.get("method"), event.get("params", {})
            sender = data.get("threadId")
            if method == "turn/completed":
                result = data["turn"]
                if result["status"] == "completed" and not result.get("error"):
                    finished.add((sender, result["id"]))
                if (sender, result["id"]) == (parent, turn):
                    break
                continue
            if method != "item/completed":
                continue
            item, key = data["item"], (sender, data["turnId"])
            if key in finished:
                continue
            if key == (parent, turn):
                if (item["type"] == "collabAgentToolCall" and item["tool"] == "spawnAgent"
                        and item.get("senderThreadId") == parent and item["status"] == "completed"):
                    for child in item["receiverThreadIds"]:
                        spawned[child] = dict(model=item.get("model"), effort=item.get("reasoningEffort"))
                continue
            record = turns.setdefault(key, dict(thread=sender, turn=key[1], commands=[], patches=[],
                                                report="", reportLine=None))
            if item["type"] == "agentMessage" and item.get("phase") == "final_answer":
                # Some providers also mark progress as final. Keep the last message of the turn.
                if item["text"].strip():
                    record.update(report=item["text"].strip(), reportLine=line)
            elif item.get("status") == "completed":
                if item["type"] == "fileChange":
                    record["patches"].append(line)
                elif item["type"] == "commandExecution" and item.get("exitCode") == 0:
                    record["commands"].append(line)
    require((parent, turn) in finished, "Missing successful parent turn")
    return [record | spawned[key[0]] for key, record in turns.items()
            if key in finished and key[0] in spawned and record["report"]]


def validate(job):
    parent, turn = job["thread"], job["turn"]
    require(parent and turn and parent != turn and job["status"] == "completed", "Incomplete parent")
    ids, agents = {parent, turn}, set()
    for child in job["delegates"]:
        thread, child_turn = child["thread"], child["turn"]
        require(thread and child_turn and thread != child_turn and child_turn not in ids
                and (thread not in ids or thread in agents) and child["report"].strip(),
                "Missing or duplicate delegate turn")
        agents.add(thread)
        ids.update((thread, child_turn))
    active = {c["thread"] for c in job["delegates"] if c["commands"] or c["patches"]}
    readers = {c["thread"] for c in job["delegates"] if c["commands"] and not c["patches"]}
    if len(active) < 2 or not readers:
        raise InvalidDelegation("Missing completed v1 delegates for implementation and inspection")
    if job.get("probe"):
        accepted = [c for c in job["delegates"] if c["commands"] and not c["patches"]
                    and c["report"].splitlines()[-1].strip(" *.\x60").upper() == "ACCEPT"]
        require(len(active) == 2 and any(
            writer["thread"] != reader["thread"]
            and any(n < max(reader["commands"]) for n in writer["commands"] + writer["patches"])
            for reader in accepted for writer in job["delegates"]),
            "Preflight needs an independent acceptance after the copy")
    return ids
