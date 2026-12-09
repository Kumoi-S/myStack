"""Extract pstack's Claude Code agents and skills plus selected Cursor Team Kit skills."""

import sys
from argparse import ArgumentParser
from pathlib import Path

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from extract_selection import extract_directories

TEAM_KIT_SKILLS = ("deslop", "control-ui", "control-cli", "verify-this")


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Destination tree to replace.")
    output = parser.parse_args().output
    upstream = ROOT / "sources/cursor-plugins"
    source = upstream / "harness/pstack/claude-code"
    team_kit = upstream / "cursor-team-kit/skills"
    extract_directories(
        output,
        [source / "agents", source / "skills"],
        nested=((team_kit / name, Path("skills") / name) for name in TEAM_KIT_SKILLS),
    )
    print(f"Extracted agents and skills to {output.resolve()}")


if __name__ == "__main__":
    main()
