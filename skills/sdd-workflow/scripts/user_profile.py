#!/usr/bin/env python3
"""Manage the optional user profile that personalizes sdd-workflow.

A profile is a private directory outside this Skill. It ranks below the user's
current instructions, project rules and SDD Gates; it adds no Gate and owns no artifact.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from typing import Any

import yaml

SCHEMA_VERSION = 1
PROFILE_KEYS = {
    "schema_version", "name", "language", "distilled", "sources",
    "habits", "standards", "scaffold_overlay",
}
HABIT_KEYS = {"when", "file"}
SOURCE_KEYS = {"provider", "source_path", "sha256"}
PROVIDERS = ("claude", "codex", "cursor", "antigravity")
TEXT_SUFFIXES = {".md", ".mdc", ".txt"}

# Guidance is loaded into agent context, so cap individual files and aggregate size.
MAX_TEXT_BYTES = 64 * 1024
MAX_TOTAL_GUIDANCE_BYTES = 128 * 1024
MAX_SOURCE_BYTES = 256 * 1024

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\b(?:ghp|gho|ghs|ghu|ghr|github_pat)_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"(?i)\bBearer\s+(?!<REDACTED:)[A-Za-z0-9._~+/=-]{16,}"),
    re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:(?!<REDACTED:)[^@\s/]+@"),
    re.compile(
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key|token)"
        r"\s*[=:]\s*['\"]?(?!<REDACTED:)[^\s'\"`<>{}]{8,}"
    ),
]
HOME_PATH_PATTERN = re.compile(r"[A-Za-z]:[\\/]Users[\\/][A-Za-z0-9._-]+|/(?:Users|home)/[A-Za-z0-9._-]+")
IPV4_PATTERN = re.compile(
    r"\b(?!127\.0\.0\.1\b|0\.0\.0\.0\b)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
)
AUTHORITY_PATTERNS = [
    re.compile(r"(?i)\b(?:skip|bypass|disable|auto[- ]?approve|waive)\s+gate\s+[abc]\b"),
    re.compile(r"(?i)\b(?:add|introduce|create)\s+gate\s+[d-z]\b"),
    re.compile(r"(?i)\b(?:this\s+)?profile\s+(?:owns|approves|overrides)\s+(?:prd|prds|contract|contracts|gate|gates|evidence)\b"),
    re.compile(r"(?i)\b(?:write|sync|populate)\s+openspec/specs\b"),
    re.compile(r"(?:跳过|绕过|免除|自动批准)\s*Gate\s*[ABC]"),
    re.compile(r"(?:新增|增加)\s*Gate\s*[D-Z]"),
    re.compile(r"(?:写入|同步)\s*openspec/specs"),
]
WHY_PATTERN = re.compile(r"(?im)(?:^\s*[-*]?\s*(?:why|reason|rationale)\s*[:：]|(?:为什么|原因)\s*[:：])")
BOUNDARY_PATTERN = re.compile(
    r"(?im)(?:^\s*[-*]?\s*(?:not applicable|when not to apply|does not apply|exception)\s*[:：]|(?:不适用|例外)\s*[:：])"
)
CURSOR_NOTE = (
    "Cursor User Rules and Memories stored in the Cursor app database or account are not plain files on disk; "
    "export them to a Markdown file and pass --source path:<file>."
)


class ProfileError(Exception):
    """The requested profile operation cannot proceed safely."""


def default_location() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME")
    return (Path(base) if base else Path.home() / ".config") / "sdd-workflow" / "profile"


def locate(explicit: str | None) -> tuple[Path | None, str]:
    """Return the profile directory and how it was selected."""
    if explicit:
        return Path(explicit).expanduser().absolute(), "flag"
    if os.environ.get("SDD_PROFILE"):
        return Path(os.environ["SDD_PROFILE"]).expanduser().absolute(), "env"
    candidate = default_location()
    if candidate.exists():
        return candidate, "default"
    return None, "none"


def target_location(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().absolute()
    if os.environ.get("SDD_PROFILE"):
        return Path(os.environ["SDD_PROFILE"]).expanduser().absolute()
    return default_location().expanduser().absolute()


def ensure_absent_or_empty_dir(target: Path, label: str) -> None:
    if target.is_symlink() or (target.exists() and (not target.is_dir() or any(target.iterdir()))):
        raise ProfileError(f"{label} target must be absent or empty: {target}")


def reject_symlinks_in_tree(root: Path) -> None:
    if root.is_symlink():
        raise ProfileError(f"Profile must not be a symlink: {root}")
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        for entry_name in [*dirnames, *filenames]:
            candidate = current / entry_name
            if candidate.is_symlink():
                raise ProfileError(f"Profile must not contain symlinks: {candidate.relative_to(root).as_posix()}")


def contained(root: Path, raw: Any, label: str) -> Path:
    if not isinstance(raw, str) or not raw.strip():
        raise ProfileError(f"{label} must be a non-empty relative path")
    relative = Path(raw)
    if relative.is_absolute() or ".." in relative.parts:
        raise ProfileError(f"{label} must stay inside the profile: {raw}")
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()):
        raise ProfileError(f"{label} resolves outside the profile: {raw}")
    return path


def scan_text(path: Path, label: str, *, portable_guidance: bool = False) -> tuple[list[str], int, str]:
    data = path.read_bytes()
    problems = []
    if len(data) > MAX_TEXT_BYTES:
        problems.append(f"{label} exceeds {MAX_TEXT_BYTES} bytes")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        problems.append(f"{label} must be UTF-8 text")
        return problems, len(data), ""
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            problems.append(f"{label} contains a likely secret ({pattern.pattern[:24]}...)")
            break
    if portable_guidance:
        if HOME_PATH_PATTERN.search(text):
            problems.append(f"{label} contains an unredacted user home path")
        for pattern in AUTHORITY_PATTERNS:
            if pattern.search(text):
                problems.append(f"{label} claims forbidden Gate or artifact authority ({pattern.pattern[:28]}...)")
                break
    return problems, len(data), text


def check_distilled_habits(text: str, label: str) -> list[str]:
    stripped = re.sub(r"```[\s\S]*?```", "", text)
    blocks = [chunk for chunk in re.split(r"(?m)^(?=\d+\.\s+)", stripped) if re.match(r"^\d+\.\s+", chunk)]
    if not blocks:
        return [f"{label} must contain at least one numbered rule (1. ...)"]
    problems = []
    for block in blocks:
        number_match = re.match(r"^(\d+)\.\s+", block)
        number = number_match.group(1) if number_match else "?"
        if not WHY_PATTERN.search(block):
            problems.append(f"{label} rule {number} is missing a rationale (Why: / 为什么：)")
        if not BOUNDARY_PATTERN.search(block):
            problems.append(f"{label} rule {number} is missing an applicability boundary (Not applicable: / 不适用：)")
    return problems


def validate_sources_field(raw_sources: Any, *, required: bool) -> list[dict[str, str]]:
    if raw_sources is None:
        if required:
            raise ProfileError("distilled profile must declare non-empty 'sources' provenance in profile.yaml")
        return []
    if not isinstance(raw_sources, list) or (required and not raw_sources):
        raise ProfileError("sources must be a non-empty list when distilled")
    validated = []
    for index, item in enumerate(raw_sources):
        label = f"sources[{index}]"
        if not isinstance(item, dict) or set(item) - SOURCE_KEYS or not SOURCE_KEYS <= set(item):
            raise ProfileError(f"{label} must contain exactly provider, source_path, and sha256")
        provider, source_path, digest = item["provider"], item["source_path"], item["sha256"]
        if not isinstance(provider, str) or not provider.strip():
            raise ProfileError(f"{label}.provider must be a non-empty string")
        if not isinstance(source_path, str) or not source_path.strip() or HOME_PATH_PATTERN.search(source_path):
            raise ProfileError(f"{label}.source_path must be a non-empty anonymized path")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ProfileError(f"{label}.sha256 must be a 64-character lowercase hex SHA-256")
        validated.append({"provider": provider, "source_path": source_path, "sha256": digest})
    return validated


def load(root: Path, *, require_distilled: bool = False) -> dict[str, Any]:
    """Validate the profile and return its resolved index; raise on any problem."""
    if not root.is_dir():
        raise ProfileError(f"Profile directory not found: {root}")
    reject_symlinks_in_tree(root)
    manifest = root / "profile.yaml"
    if not manifest.is_file():
        raise ProfileError(f"Missing profile.yaml in {root}")
    try:
        data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ProfileError(f"profile.yaml is not valid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ProfileError("profile.yaml must be a mapping")
    unknown = sorted(set(data) - PROFILE_KEYS)
    if unknown:
        raise ProfileError(f"profile.yaml has unknown keys: {', '.join(unknown)}")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ProfileError(f"profile.yaml schema_version must be {SCHEMA_VERSION}")
    name = data.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", name):
        raise ProfileError("name must be a lowercase slug (1-64 characters)")
    language = data.get("language")
    if language is not None and not isinstance(language, str):
        raise ProfileError("language must be a string such as zh-CN or en")
    distilled_flag = data.get("distilled", False)
    if not isinstance(distilled_flag, bool):
        raise ProfileError("distilled must be a boolean")
    enforce_distilled = require_distilled or distilled_flag
    sources = validate_sources_field(data.get("sources"), required=enforce_distilled)

    problems: list[str] = []
    guidance_sizes: dict[Path, int] = {}
    habits = []
    raw_habits = data.get("habits", [])
    if not isinstance(raw_habits, list):
        raise ProfileError("habits must be a list")
    for index, entry in enumerate(raw_habits):
        label = f"habits[{index}]"
        if not isinstance(entry, dict) or set(entry) - HABIT_KEYS or not {"when", "file"} <= set(entry):
            raise ProfileError(f"{label} must contain exactly 'when' and 'file'")
        if not isinstance(entry["when"], str) or not entry["when"].strip():
            raise ProfileError(f"{label}.when must describe the situation, or be 'always'")
        path = contained(root, entry["file"], f"{label}.file")
        if path.suffix != ".md" or not path.is_file():
            raise ProfileError(f"{label}.file must be an existing Markdown file: {entry['file']}")
        file_problems, size, text = scan_text(path, entry["file"], portable_guidance=True)
        problems += file_problems
        guidance_sizes[path.resolve()] = size
        if enforce_distilled and text:
            problems += check_distilled_habits(text, entry["file"])
        habits.append({"when": entry["when"].strip(), "path": str(path)})

    standards = None
    if data.get("standards") is not None:
        path = contained(root, data["standards"], "standards")
        if path.suffix != ".md" or not path.is_file():
            raise ProfileError(f"standards must be an existing Markdown file: {data['standards']}")
        file_problems, size, _ = scan_text(path, data["standards"], portable_guidance=True)
        problems += file_problems
        guidance_sizes[path.resolve()] = size
        standards = str(path)

    if enforce_distilled and not habits and standards is None:
        problems.append("distilled profile must include at least one habit file or standards file")
    total_guidance = sum(guidance_sizes.values())
    if total_guidance > MAX_TOTAL_GUIDANCE_BYTES:
        problems.append(f"total profile guidance ({total_guidance} bytes) exceeds {MAX_TOTAL_GUIDANCE_BYTES} bytes")

    overlay = None
    if data.get("scaffold_overlay") is not None:
        path = contained(root, data["scaffold_overlay"], "scaffold_overlay")
        if not path.is_dir():
            raise ProfileError(f"scaffold_overlay must be an existing directory: {data['scaffold_overlay']}")
        for item in sorted(path.rglob("*")):
            if item.is_file():
                file_problems, _, _ = scan_text(
                    item, f"{data['scaffold_overlay']}/{item.relative_to(path).as_posix()}"
                )
                problems += file_problems
        overlay = str(path)

    if problems:
        raise ProfileError("; ".join(problems))
    result: dict[str, Any] = {
        "profile": str(root), "name": name, "language": language, "distilled": distilled_flag,
        "habits": habits, "standards": standards, "scaffold_overlay": overlay,
    }
    if sources:
        result["sources"] = sources
    return result


def resolve(explicit: str | None = None, disabled: bool = False) -> dict[str, Any] | None:
    """Resolve the active profile. An explicitly requested profile must exist and be valid."""
    if disabled:
        return None
    root, source = locate(explicit)
    if root is None:
        return None
    resolved = load(root)
    resolved["source"] = source
    return resolved


def walk_files(directory: Path, suffixes: set[str]) -> list[Path]:
    if not directory.exists() or directory.is_symlink() or not directory.is_dir():
        return []
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(directory, followlinks=False):
        current = Path(dirpath)
        dirnames[:] = sorted(d for d in dirnames if not (current / d).is_symlink())
        for filename in sorted(filenames):
            candidate = current / filename
            if not candidate.is_symlink() and candidate.suffix.lower() in suffixes:
                found.append(candidate)
    return found


def single_file(path: Path) -> list[Path]:
    if path.exists() and not path.is_symlink() and path.is_file():
        return [path]
    return []


def provider_candidates(provider: str, home: Path, workspace: Path | None) -> list[tuple[str, Path]]:
    items: list[tuple[str, Path]] = []
    if provider == "claude":
        for path in [home / ".claude/CLAUDE.md", *walk_files(home / ".claude/rules", {".md"})]:
            items.append(("user", path))
        projects_dir = home / ".claude/projects"
        if projects_dir.exists() and not projects_dir.is_symlink() and projects_dir.is_dir():
            for project in sorted(projects_dir.iterdir()):
                if not project.is_symlink() and project.is_dir():
                    for path in walk_files(project / "memory", {".md"}):
                        items.append(("user", path))
        if workspace is not None:
            for name in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"):
                for path in single_file(workspace / name):
                    items.append(("workspace", path))
            for path in walk_files(workspace / ".claude/rules", {".md"}):
                items.append(("workspace", path))
    elif provider == "codex":
        codex_home = Path(os.environ["CODEX_HOME"]).expanduser() if os.environ.get("CODEX_HOME") else home / ".codex"
        for name in ("AGENTS.override.md", "AGENTS.md"):
            for path in single_file(codex_home / name):
                items.append(("user", path))
        for path in walk_files(codex_home / "memories", {".md"}):
            items.append(("user", path))
        if workspace is not None:
            for name in ("AGENTS.override.md", "AGENTS.md"):
                for path in single_file(workspace / name):
                    items.append(("workspace", path))
    elif provider == "cursor":
        for path in walk_files(home / ".cursor/rules", {".mdc", ".md"}):
            items.append(("user", path))
        if workspace is not None:
            for path in walk_files(workspace / ".cursor/rules", {".mdc", ".md"}):
                items.append(("workspace", path))
            for name in (".cursorrules", "AGENTS.md"):
                for path in single_file(workspace / name):
                    items.append(("workspace", path))
    elif provider == "antigravity":
        for rel in (".gemini/GEMINI.md", ".gemini/AGENTS.md", ".gemini/config/GEMINI.md",
                    ".gemini/config/AGENTS.md", ".gemini/antigravity/GEMINI.md"):
            for path in single_file(home / rel):
                items.append(("user", path))
        for rel in (".gemini/config/rules", ".gemini/antigravity/knowledge"):
            for path in walk_files(home / rel, {".md"}):
                items.append(("user", path))
        if workspace is not None:
            for name in ("GEMINI.md", "AGENTS.md"):
                for path in single_file(workspace / name):
                    items.append(("workspace", path))
            for rel in (".agents/rules", ".agent/rules"):
                for path in walk_files(workspace / rel, {".md"}):
                    items.append(("workspace", path))
    return items


def display_source_path(path: Path, home: Path, workspace: Path | None) -> str:
    if workspace is not None:
        for candidate, base in ((path.resolve(), workspace.resolve()), (path.absolute(), workspace.absolute())):
            if candidate.is_relative_to(base):
                return f"<workspace>/{candidate.relative_to(base).as_posix()}"
    for candidate, base in ((path.resolve(), home.resolve()), (path.absolute(), home.absolute())):
        if candidate.is_relative_to(base):
            return f"~/{candidate.relative_to(base).as_posix()}"
    return f"<external>/{path.name}"


def redact_text(text: str, home: Path) -> tuple[str, dict[str, int]]:
    secrets = 0
    rules: list[tuple[re.Pattern[str], str]] = [
        (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), "<REDACTED:SECRET>"),
        (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "<REDACTED:SECRET>"),
        (re.compile(r"([a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:)(?!<REDACTED:)[^@\s/]+(@)"), r"\1<REDACTED:SECRET>\2"),
        (re.compile(r"(?i)(\bBearer\s+)(?!<REDACTED:)[A-Za-z0-9._~+/=-]{16,}"), r"\1<REDACTED:SECRET>"),
        (re.compile(r"\b(?:AKIA[0-9A-Z]{16}|(?:ghp|gho|ghs|ghu|ghr|github_pat)_[A-Za-z0-9_]{20,}"
                    r"|sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})"), "<REDACTED:SECRET>"),
        (re.compile(r"(?i)(\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key|token)"
                    r"\s*[=:]\s*['\"]?)(?!<REDACTED:)[^\s'\"`<>{}]{8,}"), r"\1<REDACTED:SECRET>"),
    ]
    for pattern, replacement in rules:
        text, count = pattern.subn(replacement, text)
        secrets += count

    text, ips = IPV4_PATTERN.subn("<REDACTED:IP>", text)

    home_paths = 0
    for variant in sorted({str(home), str(home.resolve())}, key=len, reverse=True):
        if len(variant) > 1 and variant in text:
            occurrences = text.count(variant)
            text = text.replace(variant, "~")
            home_paths += occurrences
    text, extra_homes = HOME_PATH_PATTERN.subn("~", text)
    home_paths += extra_homes
    return text, {"secrets": secrets, "ips": ips, "home_paths": home_paths}


def parse_source_specs(raw_specs: list[str] | None) -> tuple[list[str], list[Path]]:
    specs = raw_specs or ["all"]
    providers: list[str] = []
    explicit_paths: list[Path] = []
    for spec in specs:
        if spec == "all":
            for name in PROVIDERS:
                if name not in providers:
                    providers.append(name)
        elif spec in PROVIDERS:
            if spec not in providers:
                providers.append(spec)
        elif spec.startswith("path:"):
            target_str = spec.partition(":")[2].strip()
            if not target_str:
                raise ProfileError("--source path:<file-or-dir> requires a non-empty path")
            target = Path(target_str).expanduser()
            if target.is_symlink() or not target.exists():
                raise ProfileError(f"Explicit source path must exist and not be a symlink: {target_str}")
            if target.is_file() and target.suffix.lower() not in TEXT_SUFFIXES:
                raise ProfileError(f"Explicit source file must be .md, .mdc, or .txt: {target_str}")
            explicit_paths.append(target)
        else:
            raise ProfileError(f"Unknown --source '{spec}'; expected claude, codex, cursor, antigravity, all, or path:<path>")
    return providers, explicit_paths


def collect_memories(raw_specs: list[str] | None, output: Path, workspace_raw: str | None) -> dict[str, Any]:
    providers, explicit_paths = parse_source_specs(raw_specs)
    ensure_absent_or_empty_dir(output, "Staging")
    home = Path.home()
    workspace: Path | None = None
    if workspace_raw is not None:
        workspace = Path(workspace_raw).expanduser().absolute()
        if workspace.is_symlink() or not workspace.is_dir():
            raise ProfileError(f"Workspace must be an existing directory: {workspace_raw}")

    discovered: dict[Path, dict[str, Any]] = {}

    def register(provider: str, scope: str, path: Path) -> None:
        key = path.resolve()
        if key not in discovered:
            discovered[key] = {"path": path, "scope": scope, "providers": [provider]}
        elif provider not in discovered[key]["providers"]:
            discovered[key]["providers"].append(provider)

    for provider in providers:
        for scope, path in provider_candidates(provider, home, workspace):
            register(provider, scope, path)
    for explicit in explicit_paths:
        if explicit.is_file():
            register("path", "explicit", explicit)
        else:
            for path in walk_files(explicit, TEXT_SUFFIXES):
                register("path", "explicit", path)

    items: list[dict[str, Any]] = []
    skipped: list[dict[str, str]] = []
    staged_payloads: list[tuple[str, str]] = []
    totals = {"files": 0, "bytes": 0, "redactions": {"secrets": 0, "ips": 0, "home_paths": 0}}

    for entry in discovered.values():
        path = entry["path"]
        display = display_source_path(path, home, workspace)
        data = path.read_bytes()
        if not data.strip():
            skipped.append({"source_path": display, "reason": "empty"})
            continue
        if len(data) > MAX_SOURCE_BYTES:
            skipped.append({"source_path": display, "reason": f"exceeds {MAX_SOURCE_BYTES} bytes"})
            continue
        try:
            raw_text = data.decode("utf-8")
        except UnicodeDecodeError:
            skipped.append({"source_path": display, "reason": "not UTF-8 text"})
            continue
        sanitized, redactions = redact_text(raw_text, home)
        index = len(items) + 1
        primary = entry["providers"][0]
        safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "-", path.stem).strip("-") or "source"
        staged_rel = f"sources/{index:03d}-{primary}-{safe_stem}.md"
        staged_payloads.append((staged_rel, sanitized))
        items.append({
            "id": f"src-{index:03d}",
            "provider": primary,
            "providers": entry["providers"],
            "scope": entry["scope"],
            "source_path": display,
            "sha256": sha256(data).hexdigest(),
            "bytes": len(data),
            "staged_file": staged_rel,
            "redactions": redactions,
        })
        totals["files"] += 1
        totals["bytes"] += len(data)
        for category, count in redactions.items():
            totals["redactions"][category] += count

    notes = [CURSOR_NOTE] if "cursor" in providers else []
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "requested_sources": raw_specs or ["all"],
        "workspace_included": workspace is not None,
        "items": items,
        "skipped": skipped,
        "notes": notes,
        "totals": totals,
    }
    output.mkdir(parents=True, exist_ok=True)
    if staged_payloads:
        (output / "sources").mkdir(parents=True, exist_ok=True)
    for staged_rel, content in staged_payloads:
        (output / staged_rel).write_text(content, encoding="utf-8")
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"staging_dir": str(output), **manifest}


def install_profile(source_raw: str, explicit_dest: str | None, *, require_distilled: bool = False) -> dict[str, Any]:
    source = Path(source_raw).expanduser().absolute()
    resolved_source = load(source, require_distilled=require_distilled)
    dest = target_location(explicit_dest)
    ensure_absent_or_empty_dir(dest, "Profile")
    if source.resolve().is_relative_to(dest.resolve()) or dest.resolve().is_relative_to(source.resolve()):
        raise ProfileError("Source draft and destination profile directories must not overlap")

    files_to_copy: list[tuple[Path, bytes]] = []
    for dirpath, dirnames, filenames in os.walk(source, followlinks=False):
        current = Path(dirpath)
        dirnames.sort()
        for filename in sorted(filenames):
            src_file = current / filename
            files_to_copy.append((src_file.relative_to(source), src_file.read_bytes()))

    dest.mkdir(parents=True, exist_ok=True)
    for relative, payload in files_to_copy:
        out = dest / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(payload)
    installed = load(dest, require_distilled=require_distilled)
    return {
        "installed": str(dest),
        "name": installed["name"],
        "distilled": installed["distilled"],
        "habits": len(installed["habits"]),
        "standards": installed["standards"] is not None,
        "scaffold_overlay": installed["scaffold_overlay"] is not None,
        "files_written": len(files_to_copy),
        "language": resolved_source["language"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", help="Profile directory; overrides SDD_PROFILE and the default location")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("show", help="Print the active profile index as JSON (null when none is configured)")
    validate = sub.add_parser("validate", help="Validate the profile; exit 2 with the reason when invalid")
    validate.add_argument("--distilled", action="store_true",
                          help="Require distilled rule rationale/boundaries and source provenance")
    collect = sub.add_parser("collect", help="Collect and redact local coding-agent memories into a staging directory")
    collect.add_argument("--source", action="append",
                         help="Repeatable: claude, codex, cursor, antigravity, all (default), or path:<file-or-dir>")
    collect.add_argument("--workspace", help="Optional workspace root to also include project-level instruction files")
    collect.add_argument("--output", type=Path, required=True, help="Absent or empty directory for staged sanitized files")
    install = sub.add_parser("install", help="Validate and copy a draft profile into a new or empty profile target")
    install.add_argument("--from", dest="source_dir", required=True, help="Draft profile directory to install")
    install.add_argument("--distilled", action="store_true",
                         help="Enforce distilled profile checks before installing")
    args = parser.parse_args(argv)
    try:
        if args.command == "collect":
            payload = collect_memories(args.source, args.output.expanduser().absolute(), args.workspace)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        if args.command == "install":
            payload = install_profile(args.source_dir, args.profile, require_distilled=args.distilled)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        if args.command == "validate":
            root, _ = locate(args.profile)
            if root is None:
                raise ProfileError(f"No profile found; expected {default_location()} or SDD_PROFILE")
            payload = load(root, require_distilled=args.distilled)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        resolved = resolve(args.profile)
    except (ProfileError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(resolved, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
