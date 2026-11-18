#!/usr/bin/env python3
"""UI profile discovery and non-overwriting Skill dependency installation."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

import yaml


ASSETS = Path(__file__).resolve().parents[1] / "assets"
REGISTRY = json.loads((ASSETS / "ui-skills.json").read_text(encoding="utf-8"))
SKIP_DIRS = {".git", ".sdd", "node_modules", ".venv", "venv", "dist", "build"}


def detect_stack(root: Path) -> str:
    stacks: set[str] = set()
    visual = False
    for directory, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in SKIP_DIRS and not name.startswith(".")]
        if "package.json" in files:
            package = json.loads((Path(directory) / "package.json").read_text(encoding="utf-8"))
            deps = set(package.get("dependencies", {})) | set(package.get("devDependencies", {}))
            if deps & {"vue", "nuxt"}:
                stacks.add("vue")
            if deps & {"react", "next"}:
                stacks.add("react")
            visual |= bool(deps & {"svelte", "@angular/core", "astro"})
        stacks.update("vue" for name in files if name.endswith(".vue"))
        visual |= any(name.endswith((".html", ".jsx", ".tsx")) for name in files)
    if len(stacks) > 1:
        raise ValueError("UI_STACK_AMBIGUOUS: Vue and React found; select a UI profile explicitly")
    return next(iter(stacks)) if stacks else "design" if visual else "none"


def make_profile(stack: str) -> dict:
    if stack == "none":
        return {"enabled": False, "stack": "none", "skills": [], "extra_skills": []}
    names = ["ui-ux-pro-max", "frontend-design"]
    if stack == "vue":
        names.append("vue-best-practices")
    elif stack == "react":
        names.append("vercel-react-best-practices")
    return {"enabled": True, "stack": stack, "contract_kind": "ui", "skills": names, "extra_skills": []}


def skill_roots(explicit: list[str]) -> list[Path]:
    if explicit:
        return [Path(raw).expanduser().resolve() for raw in explicit]
    home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    return [home / "skills", Path.home() / ".agents/skills"]


def inspect_skill(name: str, path: Path, required: list[str]) -> dict:
    missing = [item for item in required if not (path / item).is_file()]
    result = {"name": name, "path": str(path), "state": "missing" if not path.exists() else "invalid", "missing_files": missing}
    if missing:
        return result
    content = (path / "SKILL.md").read_text(encoding="utf-8")
    parts = content.split("---", 2)
    metadata = yaml.safe_load(parts[1]) if len(parts) == 3 and not parts[0].strip() else None
    if not isinstance(metadata, dict) or metadata.get("name") != name or not metadata.get("description"):
        result["reason"] = "Skill frontmatter name/description does not match the dependency"
        return result
    receipt = path / ".sdd-source.json"
    if receipt.is_file():
        origin = json.loads(receipt.read_text(encoding="utf-8"))
        if not isinstance(origin, dict) or not re.fullmatch(r"[0-9a-f]{40}", str(origin.get("commit", ""))):
            result["reason"] = "Source receipt has no usable upstream commit"
            return result
        hashes = origin.get("files", {})
        if not isinstance(hashes, dict) or not hashes or any(
            not (path / item).resolve().is_relative_to(path.resolve()) or not (path / item).is_file()
            or hashlib.sha256((path / item).read_bytes()).hexdigest() != digest for item, digest in hashes.items()
        ):
            result["reason"] = "Installed content differs from its source receipt; preserve and review local changes"
            return result
        if any(origin.get(key) != REGISTRY[name][key] for key in ("repo", "path") if name in REGISTRY):
            result["reason"] = "Source receipt does not match the selected provider"
            return result
        result["source"] = {key: origin.get(key) for key in ("repo", "path", "commit", "archive_sha256")}
    else:
        result["source"] = "unverified-existing; inspect provenance and content before adopting"
    result["state"] = "available"
    return result


def check_dependencies(profile: dict, roots: list[Path], root: Path) -> list[dict]:
    if not profile.get("enabled"):
        return []
    results = []
    for name in profile["skills"]:
        candidates = [base / name for base in roots]
        path = next((candidate for candidate in candidates if candidate.exists()), candidates[0])
        item = inspect_skill(name, path, REGISTRY[name]["required_files"])
        item["role"] = REGISTRY[name]["role"]
        results.append(item)
    for extra in profile.get("extra_skills", []):
        path = (root / extra["path"]).expanduser().resolve()
        item = inspect_skill(extra["name"], path, ["SKILL.md"])
        item["role"] = extra["role"]
        results.append(item)
    return results


def resolve_commit(repo: str, ref: str) -> str:
    if re.fullmatch(r"[0-9a-f]{40}", ref):
        return ref
    result = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{repo}.git", f"refs/heads/{ref}", f"refs/tags/{ref}", f"refs/tags/{ref}^{{}}"],
        check=True, capture_output=True, text=True, timeout=30,
    )
    entries = [line.split() for line in result.stdout.splitlines()]
    commits = {entry[0] for entry in entries if entry[1].endswith("^{}")}
    if not commits:
        commits = {entry[0] for entry in entries}
    if len(commits) != 1:
        raise ValueError(f"UI_SOURCE_REF: ref is missing or ambiguous: {repo}@{ref}")
    return commits.pop()


def copy_archive(data: bytes, source: str, target: Path) -> None:
    """Copy only regular files inside the selected Skill; reject escaping paths and links."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        prefix = archive.namelist()[0].split("/")[0] + "/" + source.strip("/") + "/"
        for member in archive.infolist():
            if not member.orig_filename.startswith(prefix) or member.is_dir():
                continue
            rel = PurePosixPath(member.orig_filename[len(prefix):])
            if rel.is_absolute() or ".." in rel.parts or "\\" in str(rel) or ":" in str(rel):
                raise ValueError("UI_ARCHIVE_PATH: invalid archive path")
            if stat.S_ISLNK(member.external_attr >> 16):
                raise ValueError("UI_ARCHIVE_LINK: Skill archive must contain regular files")
            destination = (target / str(rel)).resolve()
            destination.relative_to(target.resolve())
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(member))


def install_skill(name: str, destination: Path, ref: str = "main") -> dict:
    spec = REGISTRY[name]
    destination = destination.expanduser().resolve()
    target = destination / name
    if target.exists() or target.is_symlink():
        raise ValueError(f"UI_INSTALL_EXISTS: preserve existing Skill: {target}")
    commit = resolve_commit(spec["repo"], ref)
    url = f"https://codeload.github.com/{spec['repo']}/zip/{commit}"
    with urllib.request.urlopen(url, timeout=30) as response:
        data = response.read()
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".sdd-ui-", dir=destination) as temporary:
        stage = Path(temporary) / name
        stage.mkdir()
        copy_archive(data, spec["path"], stage)
        checked = inspect_skill(name, stage, spec["required_files"])
        if checked["state"] != "available":
            raise ValueError(f"UI_INSTALL_INVALID: {checked}")
        receipt = {"repo": spec["repo"], "path": spec["path"], "commit": commit,
                   "archive_sha256": hashlib.sha256(data).hexdigest(),
                   "files": {path.relative_to(stage).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in stage.rglob("*") if path.is_file()}}
        (stage / ".sdd-source.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        # Exclusive mkdir catches a target created since preflight; never merge an existing tree.
        target.mkdir()
        try:
            shutil.copytree(stage, target, dirs_exist_ok=True)
        except OSError:
            target.resolve().relative_to(destination)
            shutil.rmtree(target)
            raise
    return inspect_skill(name, target, spec["required_files"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--config")
    parser.add_argument("--ui-stack", choices=["auto", "none", "design", "vue", "react"])
    parser.add_argument("--skills-root", action="append", default=[])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Read-only structural dependency and source report")
    install = sub.add_parser("install", help="Install missing built-in dependencies after setup authorization")
    install.add_argument("--dest", required=True, help="Explicit host Skill directory")
    install.add_argument("--ref", default="main", help="Upstream branch, tag or commit")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if args.ui_stack is not None:
        profile = make_profile(detect_stack(root) if args.ui_stack == "auto" else args.ui_stack)
    else:
        from sdd import load_project
        root, _, config = load_project(root, args.config)
        profile = config["extensions"].get("ui", make_profile("none"))
    roots = skill_roots(args.skills_root)
    if args.command == "install":
        roots.insert(0, Path(args.dest).expanduser().resolve())
    report = check_dependencies(profile, roots, root)
    if args.command == "install":
        invalid = [item for item in report if item["state"] == "invalid"]
        if invalid:
            raise ValueError(f"UI_EXISTING_INVALID: review existing dependencies before installing: {invalid}")
        for item in report:
            if item["state"] == "missing" and item["name"] in profile["skills"]:
                install_skill(item["name"], roots[0], args.ref)
        report = check_dependencies(profile, roots, root)
    print(json.dumps({"profile": profile, "dependencies": report, "semantic_review_required": bool(report)}, indent=2))
    return int(any(item["state"] != "available" for item in report))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, RuntimeError, yaml.YAMLError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
