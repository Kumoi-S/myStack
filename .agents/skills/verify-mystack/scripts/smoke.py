#!/usr/bin/env python3
"""Run the fixed addition control. Only suite.py can verify end-to-end coverage."""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from verify import cli, git, oid, require, source

TASK = "tasks/00-smoke-test"
FILE = "math_utils.py"
TEST = "tests/test_math_utils.py"
RUN_TESTS = """
import runpy
tests = runpy.run_path('tests/test_math_utils.py')
for name in ('test_add_positive', 'test_add_zero'):
    try:
        tests[name]()
    except AssertionError:
        print(name, 'FAIL')
    else:
        print(name, 'PASS')
"""


def fixture(commit):
    path, pin = source(commit, "coding-agent-benchmark")
    spec = f"{pin}:{TASK}"
    # Only execute the two reviewed inputs, even on a branch that repins the source.
    require(oid(f"{spec}/repo/{FILE}", path) == "7fab91d28d03be73533066ef306e1c7c28f16364"
            and oid(f"{spec}/{TEST}", path) == "b2005ca8c8e83f4ebc26cc935b3b020e160f7a2d",
            "Review the changed task before running it")
    print(TASK, "reviewed control fix, no coding agent")
    parent = git("show", f"{spec}/repo/{FILE}", cwd=path)
    head = parent.replace(b"return a * b  # BUG: should be a + b", b"return a + b")
    return parent, head, git("show", f"{spec}/{TEST}", cwd=path)


def exercise(parent, head, tests):
    for label, code, expected in (("parent", parent, "FAIL"), ("head", head, "PASS")):
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in ((f"repo/{FILE}", code), (TEST, tests)):
                dest = Path(tmp, name)
                dest.parent.mkdir()
                dest.write_bytes(data)
            p = subprocess.run([sys.executable, "-I", "-B", "-c", RUN_TESTS], cwd=tmp,
                               capture_output=True, text=True, timeout=60)
            print(label, TEST, "exit", p.returncode, p.stdout, p.stderr)
            require(p.returncode == 0 and p.stdout.splitlines() ==
                    [f"test_add_positive {expected}", f"test_add_zero {expected}"],
                    f"Unexpected results for {label}")


def check(args, commit):
    data = fixture(commit)
    if args.action == "local":
        exercise(*data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["doctor", "local"])
    cli(parser, check)
