"""Compare executable marks in two explicit Git trees without changing either."""

import argparse
import os
import subprocess
from pathlib import Path


def read_tree(repo, spec):
    oid = subprocess.check_output(
        ["git", "-C", repo, "rev-parse", "--verify", "--end-of-options", spec],
        text=True,
    ).strip()
    if subprocess.check_output(["git", "-C", repo, "cat-file", "-t", oid]).strip() != b"tree":
        raise ValueError(f"{spec}: expected a Git tree (use REF^{{tree}} or REF:path)")
    data = subprocess.check_output(["git", "-C", repo, "ls-tree", "-rz", oid])
    result = {}
    for row in data.split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            mode, _, blob = meta.decode("ascii").split()
            result[os.fsdecode(name)] = (mode, blob)
    return oid, result


def compare(before, after, *, exact, moves=(), add=(), drop=()):
    if exact:
        for path in sorted(before.keys() | after.keys()):
            old = before.get(path)
            new = after.get(path)
            if old != new:
                yield f"{path!r}: expected {old}, got {new}"
        return

    expected = {path for path, (mode, _) in before.items() if mode == "100755"}
    actual = {path for path, (mode, _) in after.items() if mode == "100755"}
    for old, new in moves:
        if old.endswith("/") != new.endswith("/"):
            raise ValueError("--move must name two files or two directory prefixes ending in /")
        hits = {p for p in expected if p.startswith(old)} if old.endswith("/") else expected & {old}
        if not hits:
            raise ValueError(f"no executable matches move source {old!r}")
        targets = {new + p[len(old):] for p in hits}
        if targets & (expected - hits):
            raise ValueError(f"move target overlaps another executable: {new!r}")
        expected = (expected - hits) | targets
    for path in drop:
        if path not in expected:
            raise ValueError(f"cannot drop an undeclared executable: {path!r}")
        expected.remove(path)
    for path in add:
        if path in expected:
            raise ValueError(f"already an expected executable: {path!r}")
        expected.add(path)
    for path in sorted(expected - actual):
        mode = after.get(path, ("missing", ""))[0]
        yield f"{path!r}: expected 100755, got {mode}"
    for path in sorted(actual - expected):
        yield f"{path!r}: unexpected 100755"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", help="source tree, e.g. COMMIT:path")
    parser.add_argument("after", help="candidate tree, e.g. TREE:path")
    parser.add_argument("--before-repo", type=Path, default=Path("."))
    parser.add_argument("--after-repo", type=Path, default=Path("."))
    parser.add_argument("--exact", action="store_true", help="compare paths, modes and object IDs")
    parser.add_argument("--move", action="append", nargs=2, default=[], metavar=("OLD", "NEW"))
    parser.add_argument("--add-executable", action="append", default=[])
    parser.add_argument("--drop-executable", action="append", default=[])
    args = parser.parse_args()
    if args.exact and (args.move or args.add_executable or args.drop_executable):
        parser.error("--exact does not accept exceptions")
    try:
        before_id, before = read_tree(args.before_repo, args.before)
        after_id, after = read_tree(args.after_repo, args.after)
        print(f"input {before_id}; candidate {after_id}")
        problems = list(compare(before, after, exact=args.exact, moves=args.move,
                                add=args.add_executable, drop=args.drop_executable))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"could not verify: {exc}\n")
    if problems:
        print("\n".join(problems))
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
