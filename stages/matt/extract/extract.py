"""Extract Matt's published skills and the three selected writing skills."""

import json
from collections.abc import Iterable
from argparse import ArgumentParser
from pathlib import Path
from shutil import copytree, rmtree
from tempfile import mkdtemp

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]

WRITING_SKILLS = ("writing-beats", "writing-fragments", "writing-shape")


def extract_directories(output: Path, sources: Iterable[Path]) -> None:
    if output.is_symlink() or (output.exists() and not output.is_dir()):
        raise ValueError(f"Expected a directory, not a symlink or file: {output}")
    output = output.resolve()
    if output.is_relative_to(ROOT):
        parts = output.relative_to(ROOT).parts
        if len(parts) < 4 or parts[0] != "releases" or parts[2] != "processing":
            raise ValueError(f"Repository output must be inside releases/<name>/processing/: {output}")
    sources = tuple(sources)
    for source in sources:
        resolved = source.resolve()
        if resolved.is_relative_to(output) or output.is_relative_to(resolved):
            raise ValueError(f"Output overlaps an input: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(mkdtemp(prefix=".extract-", dir=output.parent))
    candidate = staging / "new"
    previous = staging / "previous"
    try:
        candidate.mkdir()
        for source in sources:
            copytree(source, candidate / source.name, symlinks=True)
        if output.exists():
            output.rename(previous)
        try:
            candidate.rename(output)
        except OSError:
            if previous.exists():
                previous.rename(output)
            raise
        if previous.exists():
            rmtree(previous)
    finally:
        if not previous.exists():
            rmtree(staging)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Destination tree to replace.")
    output = parser.parse_args().output
    upstream = ROOT / "sources" / "mattpocock-skills"
    skills = upstream / "skills"
    manifest = json.loads((upstream / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    published = [upstream / item for item in manifest["skills"]]
    if not published:
        raise ValueError("The published skills list is empty")
    published_names = {path.name.casefold() for path in published}
    selected = published + [
        skills / "in-progress" / name for name in WRITING_SKILLS if name not in published_names
    ]
    for path in selected:
        if not path.resolve().is_relative_to(skills) or not (path / "SKILL.md").is_file():
            raise ValueError(f"Invalid skill directory: {path}")
    if len({path.name.casefold() for path in selected}) != len(selected):
        raise ValueError("Selected skills have conflicting directory names")
    extract_directories(output, selected)
    print(f"Extracted {len(selected)} skills to {output.resolve()}")


if __name__ == "__main__":
    main()
