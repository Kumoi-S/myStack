"""Extract pstack's Claude Code agents and skills."""

import sys
from argparse import ArgumentParser
from pathlib import Path

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from extract_selection import extract_directories


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Destination tree to replace.")
    output = parser.parse_args().output
    source = ROOT / "sources/cursor-plugins/harness/pstack/claude-code"
    extract_directories(output, [source / "agents", source / "skills"])
    print(f"Extracted agents and skills to {output.resolve()}")


if __name__ == "__main__":
    main()
