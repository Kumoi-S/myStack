"""Freeze and replay text changes against the two pinned source trees."""
import argparse
import difflib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
TREES = {
    "h": "4ca83502793847f712737314a11382960b09bae1",
    "w": "8d4ec8f1da28e46d1b0123723c0b3fb6617692f8",
}
ARMS = ("h7", "h2", "w4", "w9")


def source(case):
    data = subprocess.check_output(["git", "archive", "--format=zip", TREES[case]],
                                   cwd=ROOT.parents[4])
    with ZipFile(io.BytesIO(data)) as archive:
        files = {p: archive.read(p) for p in archive.namelist() if not p.endswith("/")}
    if len(files) != {"h": 522, "w": 586}[case]:
        raise ValueError("Unexpected input tree")
    return files


def digest(files):
    h = hashlib.sha256()
    for name, data in sorted(files.items()):
        h.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
    return h.hexdigest()


def lines(data):
    return data.decode().splitlines(keepends=True)


def freeze(folder, original):
    if not folder.is_dir():
        raise FileNotFoundError(folder)
    actual = {p.relative_to(folder).as_posix(): p.read_bytes()
              for p in folder.rglob("*") if p.is_file()}
    changes = {}
    for name in sorted(original.keys() | actual.keys()):
        if name not in actual:
            changes[name] = None
        elif original.get(name) != actual[name]:
            old = lines(original.get(name, b""))
            new = lines(actual[name])
            changes[name] = [[i + 1, j - i, new[a:b]] for op, i, j, a, b in
                             difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
                             if op != "equal"]
    return {"sha256": digest(actual), "changes": changes}


def replay(original, record):
    files = original.copy()
    for name, edits in record["changes"].items():
        if edits is None:
            del files[name]
            continue
        content = lines(files.get(name, b""))
        for line, count, replacement in reversed(edits):
            content[line-1:line-1+count] = replacement
        files[name] = "".join(content).encode()
    if digest(files) != record["sha256"]:
        raise ValueError("Replayed file names or bytes differ from the frozen copy")
    return files


def show(before, after):
    for path in sorted(before.keys() | after.keys()):
        if before.get(path) == after.get(path):
            continue
        old = lines(before.get(path, b""))
        new = lines(after.get(path, b""))
        print("".join(difflib.unified_diff(old, new, "a/" + path, "b/" + path)), end="")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("arm", nargs="?", choices=ARMS)
    parser.add_argument("--round", choices=["draft", "final"], default="final")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--freeze", action="store_true")
    mode.add_argument("--diff", action="store_true")
    mode.add_argument("--revision", action="store_true")
    args = parser.parse_args()
    if not args.arm and (args.freeze or args.diff or args.revision):
        parser.error("select an arm")
    for arm in ([args.arm] if args.arm else ARMS):
        original = source(arm[0])
        for phase in ([args.round] if args.arm else ["draft", "final"]):
            folder = ROOT / arm[0] / arm
            path = folder / (phase + ".json")
            if args.freeze:
                record = freeze(Path("build/trials") / arm, original)
                replay(original, record)
                folder.mkdir(parents=True, exist_ok=True)
                with path.open("x", encoding="utf-8", newline="\n") as out:
                    json.dump(record, out, ensure_ascii=False, indent=2)
                    out.write("\n")
            record = json.loads(path.read_text(encoding="utf-8"))
            result = replay(original, record)
            if args.diff or args.revision:
                before = original
                if args.revision:
                    draft = json.loads((folder / "draft.json").read_text(encoding="utf-8"))
                    before = replay(original, draft)
                show(before, result)
            else:
                print(arm, phase, len(original), len(result), len(record["changes"]), digest(result))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
