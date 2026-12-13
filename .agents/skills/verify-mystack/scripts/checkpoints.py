"""Keep immutable per-task evidence across attempts at the same release."""
import json
import re
import shutil
from pathlib import Path

from delegation import request, sha, validate
from verify import require


def read(folder, name):
    path = folder / name
    require(path.resolve() == path.absolute(), "Redirected evidence")
    return json.loads(path.read_text(encoding="utf8"))


def write(folder, name, data):
    with (folder / name).open("x", encoding="utf8") as out:
        json.dump(data, out, indent=2)


def file_hash(path):
    require(path.resolve() == path.absolute() and path.is_file(), "Missing or redirected evidence")
    return sha(path.read_bytes())


def raw(folder):
    return {name: file_hash(folder / name) for name in ("request.json", "events.jsonl", "stderr.txt")}


def script_hash():
    return {p.name: sha(p.read_bytes()) for p in Path(__file__).parent.glob("*.py")}


def settings(commit, pin, install, version, model, effort, prompts, tasks, parent):
    return dict(revision=commit, pin=pin, install=install, cli=version, model=model, effort=effort,
                rules=script_hash(), starters={k: sha(v) for k, v in parent.items()},
                prompts={k: sha(request(p, tasks[k][0]).encode()) for k, p in prompts.items()})


def sources(folder, task, parent):
    expected = {k.split("/")[1]: v for k, v in parent.items() if k.startswith(task + "/")}
    require(folder.resolve() == folder.absolute() and {p.name for p in folder.iterdir()} == set(expected),
            f"Unexpected or redirected files in {task}")
    output = {}
    for name in expected:
        path = folder / name
        require(path.is_file() and path.resolve() == path.absolute() and path.stat().st_nlink == 1,
                f"Redirected file {name}")
        output[name] = path.read_bytes()
    return expected, output


def check_task(task, job, folder, tasks, parent):
    before, after = sources(folder, task, parent)
    editable = tasks[task][0]
    require({k for k in before if before[k] != after[k]} == set(editable)
            and job["initial"] == [sha(before[k]) for k in editable]
            and job["final"] == [sha(after[k]) for k in editable],
            f"{task}: files differ from the reviewed answer")
    return validate(job)


class Attempt:
    def __init__(self, proof, context, state, probe, tasks, parent):
        self.proof, self.context, self.tasks, self.parent = proof, context, tasks, parent
        self.jobs = {}
        self.ids = validate(probe)
        self.seed = dict(id=state["id"], base=state["refs"]["main"])
        write(proof, "attempt.json", dict(context=context, probe=probe, **self.seed))

    def save(self, task, job, folder, origin=None):
        ids = check_task(task, job, folder, self.tasks, self.parent)
        require(not self.ids.intersection(ids), "Duplicate thread or turn")
        self.ids.update(ids)
        target = self.proof / "candidates" / task
        repo = target / "repo"
        repo.mkdir(parents=True)
        for name, data in sources(folder, task, self.parent)[1].items():
            (repo / name).write_bytes(data)
        record = dict(task=task, job=job, logs=raw(self.proof / "raw" / task),
                      origin=origin or dict(run=self.proof.name, **self.seed))
        write(target, "accepted.json", record)
        print("Checkpoint", task, sha((target / "accepted.json").read_bytes()), flush=True)
        self.jobs[task] = record

    def restore(self, name, redo):
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name)
                and name != self.proof.name, "Specify a prior run ID")
        previous = self.proof.parent / name
        old = read(previous, "attempt.json")
        require(old["context"] == self.context and not (previous / "invalid").exists(),
                "Prior attempt invalid or inputs changed. Start fresh.")
        validate(old["probe"])
        lines = (previous / "threads.txt").read_text(encoding="utf8").splitlines()
        for task in self.tasks:
            path = previous / "candidates" / task
            if task in redo or not (path / "accepted.json").exists():
                continue
            record = read(path, "accepted.json")
            checksum = sha((path / "accepted.json").read_bytes())
            require(f"Checkpoint {task} {checksum}" in lines, "Missing or altered checkpoint")
            require(record["task"] == task, "Wrong checkpoint")
            source = previous / "raw" / task
            require(record["logs"] == raw(source), "Changed event evidence")
            target = self.proof / "raw" / task
            target.mkdir(parents=True)
            for filename in record["logs"]:
                shutil.copyfile(source / filename, target / filename)
            self.save(task, record["job"], path / "repo", record["origin"])
            print("Reused", task, "from", record["origin"]["run"], flush=True)


def replay(proof, state, commit, fingerprint, pin, tasks, prompts, parent):
    data = read(proof, "threads.json")
    attempt = read(proof, "attempt.json")
    context = attempt["context"]
    require(not (proof / "invalid").exists() and data["digest"] == fingerprint
            and data["attempt"] == attempt and commit == context["revision"] == state["revision"]
            and state["id"] == attempt["id"] and state["refs"]["main"] == attempt["base"]
            and set(data["tasks"]) == set(tasks) and pin == context["pin"]
            and context == settings(commit, pin, context["install"], context["cli"],
                                    context["model"], context["effort"], prompts, tasks, parent),
            "Stale or incomplete thread evidence")
    require(file_hash(proof / "roles.md") == context["install"]["roles"], "Changed role table")
    ids = validate(attempt["probe"])
    for task in tasks:
        folder = proof / "candidates" / task
        record = read(folder, "accepted.json")
        require(record == data["tasks"][task] and record["task"] == task, "Changed task receipt")
        require(record["logs"] == raw(proof / "raw" / task), "Changed event evidence")
        current = check_task(task, record["job"], folder / "repo", tasks, parent)
        require(not ids.intersection(current), "Reused thread or turn")
        ids.update(current)
    lines = (proof / "threads.txt").read_text(encoding="utf8").splitlines()
    require(lines[-1:] == ["PASS threads"], "Thread drive did not finish")
