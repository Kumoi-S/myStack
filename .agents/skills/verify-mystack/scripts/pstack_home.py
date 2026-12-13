"""Install a committed pstack tree for one isolated app-server process."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

from verify import Blocked, files, git, oid, require

OUTPUT = "releases/codex-noCloud/output"


def roles(source):
    text = (source / "AGENTS.md").read_text(encoding="utf-8-sig")
    begin, end = "<!-- pstack-models:begin -->", "<!-- pstack-models:end -->"
    if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) >= text.index(end):
        raise Blocked("Run $setup-pstack and confirm the global role table first")
    return text[text.index(begin):text.index(end) + len(end)] + "\n"


def install(home, revision):
    tree = oid(f"{revision}:{OUTPUT}")
    expected = files(tree)
    archive = git("archive", "--format=zip", tree)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        require({f.filename for f in z.infolist() if not f.is_dir()} == set(expected),
                "Archive differs from the release")
        for name, meta in expected.items():
            path = home / name
            require(name.startswith(("agents/", "skills/")) and path.resolve().is_relative_to(home)
                    and meta.startswith((b"100644 blob ", b"100755 blob ")), "Unexpected release entry")
            data = z.read(name)
            actual = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
            require(actual == meta.split()[-1].decode(), "Archive changed a release file")
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
            if meta.startswith(b"100755"):
                path.chmod(0o755)
    skill = home / "skills/poteto-mode/SKILL.md"
    require(skill.is_file() and skill.with_name("worker.md").is_file()
            and (home / "agents/poteto-agent.toml").is_file(), "Incomplete pstack installation")
    if "AGENTS.md" not in skill.read_text(encoding="utf8"):
        raise Blocked("Select a pstack release that reads the global AGENTS.md role table")
    return tree


def profile(root, revision):
    home = root / "home"
    home.mkdir(mode=0o700)
    source = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex").resolve()
    table = roles(source)
    config = tomllib.loads((source / "config.toml").read_text(encoding="utf-8-sig"))
    settings = {k: config[k] for k in ("model", "model_reasoning_effort", "openai_base_url")
                if k in config}
    if catalog := config.get("model_catalog_json"):
        shutil.copyfile(source / catalog, home / "catalog.json")
        settings["model_catalog_json"] = "catalog.json"
    text = "".join(f"{k} = {json.dumps(v)}\n" for k, v in settings.items())
    if os.name == "nt":
        text += '\n[windows]\nsandbox = "mxc"\n'
    (home / "config.toml").write_text(text, encoding="utf8")
    (home / "AGENTS.md").write_text(table, encoding="utf8")
    tree = install(home, revision)
    if (source / "auth.json").is_file():
        try:
            (home / "auth.json").symlink_to(source / "auth.json")
        except OSError as exc:
            raise Blocked("Cannot link the existing Codex login in the temporary profile") from exc
    return dict(release=revision, tree=tree, roles=hashlib.sha256(table.encode()).hexdigest(),
                settings=hashlib.sha256(text.encode()).hexdigest())


def launch(home):
    exe = shutil.which("codex")
    if not exe or "windowsapps" in exe.lower():
        raise Blocked("Put the standalone Codex CLI first on PATH")
    env = {k: v for k, v in os.environ.items() if k.upper() == "CODEX_API_KEY"
           or not k.upper().startswith(("CODEX_", "GH_", "GITHUB_", "GIT_", "SSH_"))}
    env.update(CODEX_HOME=str(home), GH_CONFIG_DIR=str(home / "empty-gh"),
               GIT_TERMINAL_PROMPT="0", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    if os.name == "nt":
        env["PATH"] = os.pathsep.join(p for p in env["PATH"].split(os.pathsep)
                                      if p and not (Path(p) / "gh.exe").exists())
    others = [{"path": str(p.resolve()), "enabled": False}
              for p in (Path.home() / ".agents/skills").glob("*/SKILL.md")]
    disabled = ",".join("{path=" + json.dumps(x["path"]) + ",enabled=false}" for x in others)
    command = [exe, "app-server", "--stdio", "--enable", "multi_agent", "--disable", "multi_agent_v2",
               "--disable", "apps", "--disable", "plugins", "-c", 'web_search="disabled"',
               "-c", "agents.max_depth=1", "-c", "allow_login_shell=false",
               "-c", "skills.config=[" + disabled + "]"]
    if os.name == "nt":
        command += ["-c", 'windows.sandbox="mxc"']
    version = subprocess.check_output([exe, "--version"], env=env, text=True, timeout=15).strip()
    return command, env, version
