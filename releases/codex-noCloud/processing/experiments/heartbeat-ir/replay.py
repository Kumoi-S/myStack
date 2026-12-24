"""Replay this experiment against immutable Git objects. No checkout or writes."""
import argparse
import difflib
import io
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "4ca83502793847f712737314a11382960b09bae1"
REFERENCE = "dc588cf95b10b4d3eecada983c1332218c0ca39b"
MODE = "skills/poteto-mode/"
BOOK = MODE + "playbooks/"
HELP = "skills/poteto-help/"
BOT = "skills/make-bot-ui/SKILL.md"


def read_tree(tree):
    entries = {}
    rows = subprocess.check_output(["git", "ls-tree", "--full-tree", "-r", tree], cwd=HERE)
    for row in rows.splitlines():
        mode, kind, oid, path = row.split(maxsplit=3)
        if kind != b"blob":
            raise ValueError(path)
        entries[path.decode()] = mode, oid
    batch = b"".join(oid + b"\n" for mode, oid in entries.values())
    stream = io.BytesIO(subprocess.check_output(
        ["git", "cat-file", "--batch"], input=batch, cwd=HERE
    ))
    result = {}
    for path, (mode, oid) in entries.items():
        key, kind, size = stream.readline().split()
        data = stream.read(int(size))
        if key != oid or kind != b"blob" or stream.read(1) != b"\n":
            raise ValueError(path)
        result[path] = mode, data
    return result


def apply(source, filename):
    result = source.copy()
    edits = json.loads((HERE / filename).read_text(encoding="utf-8"))
    seen = set()
    # Descending input line numbers keep earlier anchors stable after deletions.
    for path, number, old, new in sorted(edits, reverse=True):
        if (path, number) in seen:
            raise ValueError(f"Repeated location: {path}:{number}")
        seen.add((path, number))
        mode, data = result[path]
        if number == 0 and old == "*" and not new:
            del result[path]
            continue
        lines = data.decode().splitlines(keepends=True)
        if not 1 <= number <= len(lines):
            raise ValueError(f"Out of range: {path}:{number}")
        line = lines[number - 1]
        if old == "*" and not new:
            del lines[number - 1]
        elif old and line.count(old) == 1:
            lines[number - 1] = line.replace(old, new)
        else:
            raise ValueError(f"Bad anchor: {path}:{number}")
        result[path] = mode, "".join(lines).encode()
    return result


def changed(source, target):
    return {p for p in source.keys() | target.keys() if source.get(p) != target.get(p)}


def diff(source, target):
    for path in sorted(changed(source, target)):
        before = source[path][1].decode().splitlines(keepends=True)
        after = target.get(path, (None, b""))[1].decode().splitlines(keepends=True)
        yield from difflib.unified_diff(before, after, "a/" + path,
                                       "b/" + path if path in target else "/dev/null")


def locations(source, target):
    """Count pure insertions by gap, file removals as a single decision."""
    result = set()
    for path in changed(source, target):
        if path not in target:
            result.add((path, "remove"))
            continue
        before = source[path][1].splitlines()
        after = target[path][1].splitlines()
        for tag, start, end, _, _ in difflib.SequenceMatcher(
                None, before, after, autojunk=False).get_opcodes():
            if tag == "insert":
                result.add((path, f"after {start}"))
            elif tag != "equal":
                result.update((path, n + 1) for n in range(start, end))
    return result


def checks(source, target, expected):
    def read(path, tree=target):
        return tree.get(path, (None, b""))[1].decode()

    def book(title):
        return read(BOOK + title + ".md")

    shipping = book("shipping")
    old = read(BOOK + "shipping.md", source)
    full = book("autopilot-full")
    shared = read(MODE + "SKILL.md").lower()
    auto = book("autonomous-run")
    help_text = read(HELP + "SKILL.md")
    return {
        "locations": locations(source, target) == expected,
        "modes": all(source[p][0] == mode for p, (mode, _) in target.items()),
        "no /loop": all(b"/loop" not in data for p, (_, data) in target.items()
                        if p.endswith(".md")),
        "webhook": BOT not in target and "make-bot-ui" not in help_text,
        "help": "07-overnight.md" not in help_text and "Custom Modes" in help_text
                and "/create-skill" not in help_text,
        "shared": all(t in shared for t in ("heartbeat", "thread", "prompt", "stop", "delete")),
        "event": "watcher subagent" not in auto and "long" in auto and "fixed" in auto,
        "audit": "operator's go" in full and "hourly" in full and
                 "no delegated work is left" in full and "from trunk" in full,
        "stack": "heartbeat" in book("autopilot-stack") and
                 any(t in book("autopilot-stack") for t in ("no-merge rule", "forbids merging")),
        "watcher": "scripts/watch-pr/watch-pr --queued-stack" in shipping and
                   "--timeout" not in shipping and "COMPLETE" in shipping and
                   shipping.endswith(old[old.index("Pass the run's PR numbers"):]),
        "hillclimb unchanged": book("hillclimb") == read(BOOK + "hillclimb.md", source),
    }


def probe(target):
    """Print the same scenario questions and selected passages for one candidate."""
    print((HERE / "questions.md").read_text(encoding="utf-8"))
    intro = target[MODE + "SKILL.md"][1].decode().split("## Subagents")[1]
    print(intro.split("**Use")[0])
    for title, prefixes in [
        ("autonomous-run", ("1.", "2.", "6.")),
        ("shipping", ("5.", "6.")),
        ("autopilot-full", ("1.", "   On the operator", "7.")),
        ("autopilot-stack", ("Run ", "1.")),
        ("hillclimb", ("1.", "   Each iteration", "7.")),
        ("visual-parity", ("2.", "3.", "4.")),
    ]:
        lines = target[BOOK + title + ".md"][1].decode().splitlines()
        print(title, *(line for line in lines if line.startswith(prefixes)), sep="\n")


def main():
    parser = argparse.ArgumentParser()
    view = parser.add_mutually_exclusive_group()
    view.add_argument("--diff", choices=["literal", "direct", "stage", "first", "ir"])
    view.add_argument("--probe", choices=["direct", "stage", "first", "ir"])
    args = parser.parse_args()
    source = read_tree(SOURCE)
    reference = read_tree(REFERENCE)
    expected = locations(source, reference)
    candidates = {
        "literal": {p: (mode, data.replace(b"/loop", b"heartbeat") if p.endswith(".md") else data)
                    for p, (mode, data) in source.items()},
        "direct": apply(source, "direct.json"),
        "stage": reference,
        "first": apply(source, "first.json"),
        "ir": apply(source, "output/edits.json"),
    }
    if args.probe:
        probe(candidates[args.probe])
        return
    if args.diff:
        print("".join(diff(source, candidates[args.diff])), end="")
        return
    print(f"{len(source)} files, {len(expected)} reference locations")
    for name, target in candidates.items():
        hits = locations(source, target)
        failures = [k for k, ok in checks(source, target, expected).items() if not ok]
        if name == "ir":
            for path in (MODE + "SKILL.md", BOOK + "autonomous-run.md"):
                if target.get(path) != reference[path]:
                    failures.append(f"required wording in {path}")
        print(f"{name}: {len(changed(source, target))} paths, {len(hits & expected)} hits,"
              f" {len(hits - expected)} extra, flags: {', '.join(failures) or 'none'}")
        for path, n in sorted(hits ^ expected, key=str):
            print("  extra" if (path, n) in hits else "  missed", path, n)
        if name in ("stage", "ir") and failures:
            raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
