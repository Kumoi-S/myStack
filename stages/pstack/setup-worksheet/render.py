"""Render the setup skill in a fresh directory. Never run the skill."""

import argparse
from pathlib import Path
import shutil


def render(source: Path, target: Path) -> None:
    skill = source / "SKILL.md"
    policy = source / "agents/openai.yaml"
    text = skill.read_text(encoding="utf-8")
    header, separator, body = text.partition("# Setup pstack\n")
    if not separator or "name: setup-pstack\n" not in header:
        raise ValueError("Expected the role-models version of setup-pstack")
    if {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()} != {
        "SKILL.md", "agents/openai.yaml"
    }:
        raise ValueError("Unexpected setup files. Check the input before replacing this skill.")
    if ("disable-model-invocation: true\n" not in header or
            "allow_implicit_invocation: false" not in policy.read_text(encoding="utf-8")):
        raise ValueError("Check the explicit invocation settings")

    def paragraph(prefix: str) -> str:
        matches = [p for p in body.split("\n\n") if p.startswith(prefix)]
        if len(matches) != 1:
            raise ValueError(f"Expected one paragraph starting with {prefix!r}")
        return matches[0]

    # The naming stage translates these calls. Keep the input's spelling
    # so we can also preview the worksheet against an existing Codex build.
    intro = body.partition("## Steps\n")[0].strip()
    template = Path(__file__).with_name("worksheet.md").read_text(encoding="utf-8")
    sections = {
        "read": paragraph("Read `").strip(),
        "catalog": paragraph("List the model IDs").split(" Check local workers")[0],
        "save": paragraph("Only after confirmation, replace").strip(),
    }
    for name, value in sections.items():
        template = template.replace("{{" + name + "}}", value)
    if intro:
        template = template.replace("# Set up pstack\n", "# Set up pstack\n\n" + intro + "\n", 1)

    target.mkdir(parents=True, exist_ok=False)
    (target / "SKILL.md").write_text(header + template, encoding="utf-8", newline="\n")
    (target / "agents").mkdir()
    shutil.copyfile(policy, target / "agents/openai.yaml")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Input setup-pstack directory")
    parser.add_argument("target", type=Path, help="New setup-pstack directory")
    args = parser.parse_args()
    render(args.source, args.target)
