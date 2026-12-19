"""Extract pstack's Claude Code agents and skills plus selected Cursor Team Kit skills."""

from collections.abc import Iterable
from argparse import ArgumentParser
from pathlib import Path
from shutil import copytree, rmtree
from tempfile import mkdtemp

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]

TEAM_KIT_SKILLS = ("deslop", "control-ui", "control-cli", "verify-this")


def extract_directories(
    output: Path,
    sources: Iterable[Path],
    *,
    nested: Iterable[tuple[Path, Path]] = (),
    replace_destinations: Iterable[Path] = (),
) -> None:
    if output.is_symlink() or (output.exists() and not output.is_dir()):
        raise ValueError(f"Expected a directory, not a symlink or file: {output}")
    output = output.resolve()
    if output.is_relative_to(ROOT):
        parts = output.relative_to(ROOT).parts
        if len(parts) < 4 or parts[0] != "releases" or parts[2] != "processing":
            raise ValueError(f"Repository output must be inside releases/<name>/processing/: {output}")
    entries = [(source, Path(source.name)) for source in sources]
    entries.extend(nested)
    replacements = set(replace_destinations)
    for source, destination in entries:
        if destination.is_absolute() or not destination.parts or ".." in destination.parts:
            raise ValueError(f"Expected a relative destination inside the output: {destination}")
        resolved = source.resolve()
        if resolved.is_relative_to(output) or output.is_relative_to(resolved):
            raise ValueError(f"Output overlaps an input: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(mkdtemp(prefix=".extract-", dir=output.parent))
    candidate = staging / "new"
    previous = staging / "previous"
    try:
        candidate.mkdir()
        for source, destination in entries:
            parents = (candidate / parent for parent in destination.parents)
            if any(parent.is_symlink() for parent in parents):
                raise ValueError(f"Destination goes through a symlink: {destination}")
            target = candidate / destination
            if destination in replacements and target.exists():
                rmtree(target)
            copytree(source, target, symlinks=True)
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
    upstream = ROOT / "sources/cursor-plugins"
    source = upstream / "harness/pstack/claude-code"
    team_kit = upstream / "cursor-team-kit/skills"
    local_setup = ROOT / "sources/mine/setup-pstack-models"
    setup_destination = Path("skills/setup-pstack")
    extract_directories(
        output,
        [source / "agents", source / "skills"],
        nested=tuple((team_kit / name, Path("skills") / name) for name in TEAM_KIT_SKILLS)
        + ((local_setup, setup_destination),),
        replace_destinations=(setup_destination,),
    )
    skill = output / setup_destination / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    text = text.replace(
        "name: setup-pstack-models",
        "name: setup-pstack\ndisable-model-invocation: true",
        1,
    )
    skill.write_text(text, encoding="utf-8")
    print(f"Extracted agents and skills to {output.resolve()}")


if __name__ == "__main__":
    main()
