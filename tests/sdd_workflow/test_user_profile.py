from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "skills/sdd-workflow/scripts/user_profile.py"
EXAMPLE = ROOT / "examples/profile"

# Portable, public content must not carry personal or sensitive material.
FORBIDDEN = [
    r"[A-Za-z]:[\\/]Users[\\/]",
    r"/Users/[A-Za-z]|/home/[A-Za-z]",
    r"\b(?!127\.0\.0\.1\b|0\.0\.0\.0\b)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    r"(?i)\b(?:password|passwd|secret|token)\s*[=:]\s*\S{8,}",
]


def run(*args: str, env: dict[str, str] | None = None, home: Path) -> subprocess.CompletedProcess[str]:
    environment = {k: v for k, v in os.environ.items() if k not in {"SDD_PROFILE", "XDG_CONFIG_HOME", "CODEX_HOME"}}
    environment.update({"HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config")})
    environment.update(env or {})
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=environment)


def write_profile(root: Path, manifest: str, files: dict[str, str] | None = None) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "profile.yaml").write_text(manifest, encoding="utf-8")
    for relative, content in (files or {}).items():
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        (root / relative).write_text(content, encoding="utf-8")
    return root


def write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_example_profile_is_valid_and_indexed(tmp_path: Path) -> None:
    result = run("--profile", str(EXAMPLE), "show", home=tmp_path)
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert (data["name"], data["source"], data["language"]) == ("example", "flag", "en")
    assert [entry["when"] for entry in data["habits"]][0] == "always"
    assert all(Path(entry["path"]).is_file() for entry in data["habits"])
    assert data["standards"] is None and data["scaffold_overlay"] is None


def test_resolution_order_and_absent_profile(tmp_path: Path) -> None:
    none = run("show", home=tmp_path)
    assert none.returncode == 0 and json.loads(none.stdout) is None
    assert run("validate", home=tmp_path).returncode == 2

    manifest = "schema_version: 1\nname: {}\n"
    write_profile(tmp_path / ".config/sdd-workflow/profile", manifest.format("default-one"))
    write_profile(tmp_path / "env", manifest.format("env-one"))
    write_profile(tmp_path / "flag", manifest.format("flag-one"))
    assert json.loads(run("show", home=tmp_path).stdout)["source"] == "default"
    env = {"SDD_PROFILE": str(tmp_path / "env")}
    assert json.loads(run("show", env=env, home=tmp_path).stdout)["name"] == "env-one"
    flagged = run("--profile", str(tmp_path / "flag"), "show", env=env, home=tmp_path)
    assert json.loads(flagged.stdout)["name"] == "flag-one"


def test_explicit_missing_profile_is_an_error_not_a_fallback(tmp_path: Path) -> None:
    write_profile(tmp_path / ".config/sdd-workflow/profile", "schema_version: 1\nname: default-one\n")
    result = run("show", env={"SDD_PROFILE": str(tmp_path / "missing")}, home=tmp_path)
    assert result.returncode == 2
    assert "not found" in json.loads(result.stderr)["error"]


@pytest.mark.parametrize(("manifest", "files", "reason"), [
    ("schema_version: 2\nname: p\n", {}, "schema_version"),
    ("schema_version: 1\nname: Bad Name\n", {}, "slug"),
    ("schema_version: 1\nname: p\nextra: 1\n", {}, "unknown keys"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: ../outside.md\n", {}, "inside the profile"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: /etc/hosts.md\n", {}, "inside the profile"),
    ("schema_version: 1\nname: p\nhabits:\n  - file: a.md\n", {"a.md": "x"}, "'when' and 'file'"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: a.txt\n", {"a.txt": "x"}, "Markdown"),
    ("schema_version: 1\nname: p\nstandards: s.md\n", {"s.md": "api_key = sk-abcdefghijklmnopqrstuvwx"}, "secret"),
    ("schema_version: 1\nname: p\nscaffold_overlay: o\n", {"o/a.py": "-----BEGIN RSA PRIVATE KEY-----"}, "secret"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: big.md\n", {"big.md": "x" * 70000}, "exceeds"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: a.md\n  - when: debug\n    file: b.md\n"
     "standards: c.md\n",
     {"a.md": "x" * 50000, "b.md": "y" * 50000, "c.md": "z" * 50000}, "total profile guidance"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: path.md\n",
     {"path.md": "Read /" + "Users/alice/.zshrc first.\n"}, "unredacted user home path"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: gate.md\n",
     {"gate.md": "For small edits, skip Gate B and proceed.\n"}, "forbidden Gate or artifact authority"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: spec.md\n",
     {"spec.md": "Always sync openspec/specs after coding.\n"}, "forbidden Gate or artifact authority"),
    ("schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: zh.md\n",
     {"zh.md": "紧急改动可以直接绕过 Gate A。\n"}, "forbidden Gate or artifact authority"),
])
def test_invalid_profiles_are_rejected(tmp_path: Path, manifest: str, files: dict[str, str], reason: str) -> None:
    profile = write_profile(tmp_path / "profile", manifest, files)
    result = run("--profile", str(profile), "validate", home=tmp_path)
    assert result.returncode == 2
    assert reason in json.loads(result.stderr)["error"]


def test_distilled_profile_requires_rationale_boundary_and_sources(tmp_path: Path) -> None:
    digest = "a" * 64
    valid_manifest = (
        "schema_version: 1\nname: distilled-zh\nlanguage: zh-CN\ndistilled: true\n"
        f"sources:\n  - provider: claude\n    source_path: ~/.claude/CLAUDE.md\n    sha256: {digest}\n"
        "habits:\n  - when: always\n    file: habits/core.md\n"
    )
    good_rule = (
        "# 核心习惯\n\n"
        "1. **提交仅限本地。** 未经明确要求不执行推送。\n"
        "   - 为什么：远端分支会被他人依赖。\n"
        "   - 不适用：用户明确说出“提交并推送”。\n"
        "   - 来源：`claude:~/.claude/CLAUDE.md`\n"
    )
    good = write_profile(tmp_path / "good", valid_manifest, {"habits/core.md": good_rule})
    validated = run("--profile", str(good), "validate", "--distilled", home=tmp_path)
    assert validated.returncode == 0, validated.stderr
    payload = json.loads(validated.stdout)
    assert payload["distilled"] is True and payload["sources"][0]["sha256"] == digest

    missing_why = write_profile(
        tmp_path / "no-why", valid_manifest,
        {"habits/core.md": "1. **Rule.**\n   - Not applicable: none.\n"},
    )
    assert "missing a rationale" in run("--profile", str(missing_why), "validate", home=tmp_path).stderr

    missing_boundary = write_profile(
        tmp_path / "no-boundary", valid_manifest,
        {"habits/core.md": "1. **Rule.**\n   - Why: safety.\n"},
    )
    assert "applicability boundary" in run("--profile", str(missing_boundary), "validate", home=tmp_path).stderr

    no_sources = write_profile(
        tmp_path / "no-sources",
        "schema_version: 1\nname: no-src\nhabits:\n  - when: always\n    file: habits/core.md\n",
        {"habits/core.md": good_rule},
    )
    assert run("--profile", str(no_sources), "validate", home=tmp_path).returncode == 0
    assert "sources" in run("--profile", str(no_sources), "validate", "--distilled", home=tmp_path).stderr


def test_overlay_and_habit_symlinks_are_rejected(tmp_path: Path) -> None:
    profile = write_profile(tmp_path / "profile", "schema_version: 1\nname: p\nscaffold_overlay: o\n", {"o/a.txt": "x"})
    (profile / "o/link.txt").symlink_to(tmp_path / "elsewhere.txt")
    result = run("--profile", str(profile), "validate", home=tmp_path)
    assert result.returncode == 2 and "symlink" in result.stderr

    habit_profile = write_profile(
        tmp_path / "habit-link",
        "schema_version: 1\nname: p\nhabits:\n  - when: always\n    file: habits/a.md\n",
    )
    outside = write_file(tmp_path / "outside.md", "# outside\n")
    (habit_profile / "habits").mkdir(parents=True, exist_ok=True)
    (habit_profile / "habits/a.md").symlink_to(outside)
    assert "symlink" in run("--profile", str(habit_profile), "validate", home=tmp_path).stderr


def test_collect_discovers_four_agents_deduplicates_and_redacts(tmp_path: Path) -> None:
    home = tmp_path / "home"
    workspace = tmp_path / "workspace"
    exported = write_file(tmp_path / "cursor-export.md", "Prefer concise replies.\nToken = ghp_1234567890abcdefghijklmnop\n")

    claude_global = write_file(
        home / ".claude/CLAUDE.md",
        f"Config lives in {home}/.claude and C:\\" + "Users\\alice\\.claude.\n"
        "API_KEY=" + "sk-proj-1234567890abcdefghijklmnop\n"
        "Prod DB at postgres://admin:s3cr3tPass!@" + "10.24.8.19:5432/app, local at 127.0.0.1.\n",
    )
    write_file(home / ".claude/projects/demo-app/memory/MEMORY.md", "Run pytest -q before committing.\n")
    write_file(home / ".codex/AGENTS.md", "Commit locally; never push without asking.\n")
    write_file(home / ".codex/memories/debugging.md", "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\n")
    write_file(home / ".gemini/GEMINI.md", "Reply in Chinese by default.\n")
    write_file(home / ".gemini/antigravity/knowledge/testing.md", "Reproduce failures before editing.\n")
    write_file(home / ".gemini/antigravity/knowledge/knowledge.lock", "ignored-non-markdown")
    write_file(home / ".codex/memories/empty.md", "   \n")
    write_file(home / ".codex/memories/huge.md", "x" * 300_000)

    # Workspace rule files: AGENTS.md is shared by codex, cursor, and antigravity and must be collected once.
    write_file(workspace / ".cursor/rules/ui.mdc", "---\nalwaysApply: true\n---\nReuse design tokens.\n")
    write_file(workspace / "AGENTS.md", "Shared workspace instructions.\n")
    # Symlinked memory file must be ignored rather than traversed.
    secret_target = write_file(tmp_path / "secret.md", "do not follow symlinks\n")
    (home / ".claude/rules").mkdir(parents=True, exist_ok=True)
    (home / ".claude/rules/linked.md").symlink_to(secret_target)

    staging = tmp_path / "staging"
    result = run(
        "collect", "--source", "all", "--source", f"path:{exported}",
        "--workspace", str(workspace), "--output", str(staging),
        home=home,
    )
    assert result.returncode == 0, result.stderr
    manifest = json.loads((staging / "manifest.json").read_text(encoding="utf-8"))
    manifest_raw = (staging / "manifest.json").read_text(encoding="utf-8")
    assert str(home) not in manifest_raw and "alice" not in manifest_raw

    by_source = {item["source_path"]: item for item in manifest["items"]}
    assert {
        "~/.claude/CLAUDE.md",
        "~/.claude/projects/demo-app/memory/MEMORY.md",
        "~/.codex/AGENTS.md",
        "~/.codex/memories/debugging.md",
        "~/.gemini/GEMINI.md",
        "~/.gemini/antigravity/knowledge/testing.md",
        "<workspace>/.cursor/rules/ui.mdc",
        "<workspace>/AGENTS.md",
        "<external>/cursor-export.md",
    } == set(by_source)
    assert by_source["<workspace>/AGENTS.md"]["providers"] == ["codex", "cursor", "antigravity"]
    assert by_source["~/.claude/CLAUDE.md"]["sha256"] == sha256(claude_global.read_bytes()).hexdigest()
    assert any("Cursor User Rules" in note for note in manifest["notes"])
    skipped_reasons = {entry["source_path"]: entry["reason"] for entry in manifest["skipped"]}
    assert skipped_reasons["~/.codex/memories/empty.md"] == "empty"
    assert "exceeds" in skipped_reasons["~/.codex/memories/huge.md"]

    staged_claude = (staging / by_source["~/.claude/CLAUDE.md"]["staged_file"]).read_text(encoding="utf-8")
    assert "sk-proj-" not in staged_claude and "s3cr3tPass!" not in staged_claude
    assert ("10.24." + "8.19") not in staged_claude and "127.0.0.1" in staged_claude
    assert str(home) not in staged_claude and ("C:\\" + "Users\\alice") not in staged_claude
    assert "~/.claude" in staged_claude
    assert "<REDACTED:SECRET>" in staged_claude and "<REDACTED:IP>" in staged_claude
    assert manifest["totals"]["redactions"]["secrets"] >= 4
    assert manifest["totals"]["redactions"]["ips"] == 1
    assert manifest["totals"]["redactions"]["home_paths"] >= 2

    # Without --workspace, workspace files are excluded; non-empty --output is refused.
    assert run("collect", "--output", str(staging), home=home).returncode == 2
    user_only = tmp_path / "user-only"
    assert run("collect", "--source", "claude", "--output", str(user_only), home=home).returncode == 0
    user_paths = {item["source_path"] for item in json.loads((user_only / "manifest.json").read_text())["items"]}
    assert all(not p.startswith("<workspace>") for p in user_paths)


def test_install_validates_and_refuses_overwrite(tmp_path: Path) -> None:
    home = tmp_path / "home"
    installed = run("install", "--from", str(EXAMPLE), home=home)
    assert installed.returncode == 0, installed.stderr
    dest = home / ".config/sdd-workflow/profile"
    assert (dest / "profile.yaml").is_file()
    shown = json.loads(run("show", home=home).stdout)
    assert shown["name"] == "example" and shown["source"] == "default"

    # Installing again into a non-empty destination must fail without altering existing files.
    sentinel = write_file(dest / "habits/collaboration.md", "# Custom user edit\n")
    collision = run("install", "--from", str(EXAMPLE), home=home)
    assert collision.returncode == 2 and "absent or empty" in collision.stderr
    assert sentinel.read_text(encoding="utf-8") == "# Custom user edit\n"

    # An invalid draft must fail before creating the target directory.
    bad_draft = write_profile(tmp_path / "bad-draft", "schema_version: 1\nname: bad\nstandards: missing.md\n")
    fresh_target = tmp_path / "fresh-target"
    bad_install = run("--profile", str(fresh_target), "install", "--from", str(bad_draft), home=home)
    assert bad_install.returncode == 2
    assert not fresh_target.exists()


def test_skill_treats_profile_as_optional_and_non_authoritative() -> None:
    text = (ROOT / "skills/sdd-workflow/SKILL.md").read_text(encoding="utf-8")
    section = text.split("## Apply the user profile", 1)[1].split("\n## ", 1)[0]
    assert "scripts/user_profile.py show" in section
    assert "references/profile-distill.md" in section
    assert "adds no Gate" in section and "never counts as approval" in section
    assert section.index("current explicit instruction") < section.index("outrank the profile")
    assert "sdd-habits" not in text
    text.encode("cp1252")


def test_public_content_has_no_personal_or_sensitive_material() -> None:
    excluded = {".git", ".venv", ".install-test", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache", "results"}
    for path in sorted(ROOT.rglob("*")):
        if any(part in excluded for part in path.parts) or not path.is_file():
            continue
        if path == Path(__file__).resolve():
            continue
        body = path.read_text(encoding="utf-8")
        for pattern in FORBIDDEN:
            assert not re.search(pattern, body), f"{path.relative_to(ROOT)} matches {pattern}"
    assert not (ROOT / "plan").exists()
    assert not (ROOT / "docs/superpowers").exists()
