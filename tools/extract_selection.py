"""Replace an explicitly selected output directory with the selected directories."""

from collections.abc import Iterable
from pathlib import Path
from shutil import copytree, rmtree
from tempfile import mkdtemp


def extract_directories(
    output: Path,
    sources: Iterable[Path],
    *,
    nested: Iterable[tuple[Path, Path]] = (),
) -> None:
    if output.is_symlink() or (output.exists() and not output.is_dir()):
        raise ValueError(f"Expected a directory, not a symlink or file: {output}")
    output = output.resolve()
    root = Path(__file__).resolve().parents[1]
    if output.is_relative_to(root):
        parts = output.relative_to(root).parts
        if len(parts) < 4 or parts[0] != "releases" or parts[2] != "processing":
            raise ValueError(f"Repository output must be inside releases/<name>/processing/: {output}")
    entries = [(source, Path(source.name)) for source in sources]
    entries.extend(nested)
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
            copytree(source, candidate / destination, symlinks=True)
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
