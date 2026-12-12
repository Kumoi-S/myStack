"""Check tracked work paths in the Git index, including generated release files."""
import os
import subprocess
import sys

SCOPE = ("stages", "releases", ".agents/skills", "tools", "AGENTS.md")
# Match a complete name, including a bare directory in a shell command.
SINGULAR = r"(^|[^[:alnum:]_.-])[.]agent([^[:alnum:]_.-]|$)"
OLD_DIRECTORY = b"." + b"agent"


def main():
    names = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    failed = False
    for name in names:
        parts = name.lower().replace(b"\\", b"/").split(b"/")
        if OLD_DIRECTORY in parts:
            print(f"Use .agents for the directory in {os.fsdecode(name)!r}", flush=True)
            failed = True
        if (len(parts) > 1 and parts[0] == b".agents"
                and (parts[1].startswith(b"verify-") or parts[1] == b"workers")):
            print(f"Keep local evidence out of Git: {os.fsdecode(name)!r}", flush=True)
            failed = True

    result = subprocess.run(["git", "grep", "--cached", "--no-color", "-nIiE",
                             "-e", SINGULAR, "--", *SCOPE],
                            # Treat adjacent Chinese text as a word boundary.
                            env={**os.environ, "LC_ALL": "C"})
    if result.returncode == 0:
        print("Use .agents/ for project work paths in the files above.")
        failed = True
    elif result.returncode != 1:
        return result.returncode
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
