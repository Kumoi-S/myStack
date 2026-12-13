"""Render setup instructions into a new skill directory without running setup."""

import argparse
from pathlib import Path
import shutil


def render(source: Path, target: Path) -> None:
    policy = source / "agents/openai.yaml"
    if {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()} != {
        "SKILL.md", "agents/openai.yaml"
    }:
        raise ValueError("Unexpected setup files. Check the input before replacing this skill.")

    text = (source / "SKILL.md").read_text(encoding="utf-8")
    header, title, body = text.partition("# Setup pstack\n")
    if not title or "name: setup-pstack\n" not in header:
        raise ValueError("Expected setup-pstack")
    if ("disable-model-invocation: true\n" not in header or
            "allow_implicit_invocation: false" not in policy.read_text(encoding="utf-8")):
        raise ValueError("Check the explicit invocation settings")

    intro, steps, body = body.partition("## Steps\n")
    intro = intro.removesuffix(
        "Write `~/.cursor/rules/pstack-models.mdc`, an always-applied rule "
        "that sets pstack's model per role.\n\n"
    )
    core, offers, tail = body.partition("### 7. Offer a verification skill (optional)\n")
    tail, _, lookup = tail.partition("### 9. Tell Codex where to find skills\n")
    if not steps or not offers or "### 8. Offer a formal verification skill (optional)" not in tail:
        raise ValueError("Check the setup steps and optional offers")
    if lookup.strip() and lookup.strip() != (
        "Append the line `Find skills in ~/.codex/skills/$skill-name` to `~/.codex/AGENTS.md`."
    ):
        raise ValueError("Unexpected instructions after the optional offers")

    # Keep the input's tool name until the naming stage. Also allow a Codex preview.
    callers = [name for name in ("Task", "spawn_agent") if f"`{name}`" in core]
    if len(callers) != 1 or "feature, refactoring" not in core or "### 6. Confirm" not in core:
        raise ValueError("Unknown setup input")
    template = Path(__file__).with_name("worksheet.md").read_text(encoding="utf-8")
    instructions = template.replace("{{caller}}", callers[0]).rstrip()
    result = header + title + intro + instructions + "\n\n" + offers + tail.rstrip() + "\n"

    target.mkdir(parents=True, exist_ok=False)
    (target / "SKILL.md").write_text(result, encoding="utf-8", newline="\n")
    (target / "agents").mkdir()
    shutil.copyfile(policy, target / "agents/openai.yaml")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Input setup-pstack directory")
    parser.add_argument("target", type=Path, help="New setup-pstack directory")
    args = parser.parse_args()
    render(args.source, args.target)
