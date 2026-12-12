"""Report tracked .gitkeep files in directories Git already retains."""
import os
import subprocess
from pathlib import PurePosixPath


def redundant_markers(paths):
    populated = set()
    markers = set()
    for path in paths:
        if path.name == ".gitkeep":
            markers.add(path)
            # A placeholder keeps its own directory and all its ancestors.
            populated.update(path.parent.parents)
        else:
            populated.update(path.parents)
    return sorted(path for path in markers if path.parent in populated)


if __name__ == "__main__":
    names = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    redundant = redundant_markers(PurePosixPath(os.fsdecode(p)) for p in names if p)
    for path in redundant:
        print(f"Redundant .gitkeep: {path}")
    raise SystemExit(bool(redundant))
