#!/usr/bin/env python3
"""Deterministic project operations for the sdd-workflow skill."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any, Iterable

from ui import detect_stack, make_profile

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment failure
    raise SystemExit("PyYAML is required: python -m pip install -r scripts/requirements.txt") from exc

try:
    from jsonschema import Draft202012Validator
except ImportError as exc:  # pragma: no cover - environment failure
    raise SystemExit("jsonschema is required: python -m pip install -r scripts/requirements.txt") from exc


PROTOCOL = "sdd/v1"
TOP_LEVEL_KEYS = {
    "version", "project", "paths", "identity", "contracts", "workflow",
    "openspec", "verification", "extensions",
}
PATH_KEYS = {
    "prds", "features", "decisions", "migration_archive",
    "template_overrides", "cache",
}
TERMINAL_PRD = {"approved", "superseded", "withdrawn"}
ACTIVE_PRD = {"discovery", "draft", "in-review"}
CHANGE_ARTIFACTS = {
    "change-proposal": "proposal.md",
    "contract-impact": "contract-impact.md",
    "change-contract-impact": "contract-impact.md",
    "change-design": "design.md",
    "change-tasks": "tasks.md",
    "change-evidence": "evidence.md",
}
REF_KEY = re.compile(r"(?:^|[-_])(refs?|owner[-_]rules?)$")
REFERENCE_TOKEN = re.compile(r"\b(?:[A-Za-z][A-Za-z0-9._-]*/)?(?:PRD|CHG|REQ|AC|TC|RULE|ADR|EV)-[A-Za-z0-9._-]+\b")
RULE_HEADING = re.compile(r"^###\s+(RULE-[A-Za-z0-9._-]+)\b", re.MULTILINE)
PRD_ITEM_HEADING = re.compile(r"^#{2,6}\s+((?:REQ|AC|TC)-[A-Za-z0-9._-]+)\b", re.MULTILINE)
CHECKBOX = re.compile(r"^\s*-\s*\[[ xX]\]\s+(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    message: str
    artifact: str | None = None
    reference: str | None = None
    remediation: str | None = None


@dataclass
class Artifact:
    path: Path
    metadata: dict[str, Any]
    body: str

    @property
    def kind(self) -> str:
        return str(self.metadata.get("kind", ""))

    @property
    def object_id(self) -> str | None:
        value = self.metadata.get("id") or self.metadata.get("change_id")
        return str(value) if value is not None else None


class SddError(RuntimeError):
    pass


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def repo_root(raw: str | None) -> Path:
    return Path(raw or os.getcwd()).resolve()


def relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def discover_config(start: Path, explicit: str | None = None) -> Path:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    elif os.environ.get("SDD_CONFIG"):
        candidates.append(Path(os.environ["SDD_CONFIG"]).expanduser())
    else:
        current = start.resolve()
        candidates.extend(parent / ".sdd" / "config.yaml" for parent in (current, *current.parents))
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved.is_file():
            return resolved
    raise SddError("SDD_CONFIG_NOT_FOUND: no .sdd/config.yaml was discovered")


def require_mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SddError(f"CONFIG_TYPE: {label} must be a mapping")
    return value


def reject_unknown(mapping: dict[str, Any], allowed: set[str], label: str) -> None:
    unknown = sorted(set(mapping) - allowed)
    if unknown:
        raise SddError(f"CONFIG_UNKNOWN_FIELD: {label} contains {', '.join(unknown)}")


def load_project(start: Path, explicit: str | None = None) -> tuple[Path, Path, dict[str, Any]]:
    config_path = discover_config(start, explicit)
    root = config_path.parent.parent.resolve()
    config = require_mapping(yaml.safe_load(config_path.read_text(encoding="utf-8")), "config")
    schema = json.loads((skill_root() / "assets" / "schemas" / "config.schema.json").read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(config), key=lambda item: list(item.absolute_path))
    if errors:
        first = errors[0]
        location = ".".join(str(item) for item in first.absolute_path) or "config"
        raise SddError(f"CONFIG_SCHEMA: {location}: {first.message}")
    reject_unknown(config, TOP_LEVEL_KEYS, "config")
    missing = sorted(TOP_LEVEL_KEYS - set(config))
    if missing:
        raise SddError(f"CONFIG_REQUIRED: missing {', '.join(missing)}")
    if config["version"] != 1:
        raise SddError("CONFIG_VERSION: version must equal 1")

    paths = require_mapping(config["paths"], "paths")
    reject_unknown(paths, PATH_KEYS, "paths")
    if set(paths) != PATH_KEYS:
        raise SddError(f"CONFIG_REQUIRED: paths must define {', '.join(sorted(PATH_KEYS))}")
    for name, raw in paths.items():
        resolved = (root / str(raw)).resolve()
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise SddError(f"PATH_OUTSIDE_REPO: paths.{name} resolves outside the repository") from exc

    openspec = require_mapping(config["openspec"], "openspec")
    allowed_open = {"executable", "version", "root", "schema", "spec_sync"}
    reject_unknown(openspec, allowed_open, "openspec")
    if openspec.get("schema") != "sdd-change" or openspec.get("spec_sync") != "forbidden":
        raise SddError("OPENSPEC_POLICY: schema must be sdd-change and spec_sync must be forbidden")
    return root, config_path, config


def parse_frontmatter(path: Path) -> Artifact:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return Artifact(path, {}, text)
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)(.*)$", text, re.DOTALL)
    if not match:
        raise SddError(f"FRONTMATTER_INVALID: {path}")
    metadata = yaml.safe_load(match.group(1)) or {}
    if not isinstance(metadata, dict):
        raise SddError(f"FRONTMATTER_TYPE: {path}")
    return Artifact(path, metadata, match.group(2))


def markdown_files(root: Path, config: dict[str, Any]) -> list[Path]:
    paths = config["paths"]
    files: set[Path] = set()
    for key in ("prds", "features", "decisions"):
        base = (root / paths[key]).resolve()
        if base.exists():
            files.update(base.rglob("*.md"))
    for contract in config["contracts"].get("kinds", []):
        for pattern in contract.get("files", []):
            files.update(path for path in root.glob(pattern) if path.is_file())
    open_root = (root / config["openspec"]["root"]).resolve()
    changes = open_root / "changes"
    if changes.exists():
        files.update(changes.rglob("*.md"))
    migration = (root / paths["migration_archive"]).resolve()
    if migration.exists():
        files.update(migration.rglob("*.md"))
    return sorted(files)


def catalog(root: Path, config: dict[str, Any]) -> tuple[list[Artifact], list[Finding]]:
    artifacts: list[Artifact] = []
    findings: list[Finding] = []
    for path in markdown_files(root, config):
        try:
            artifacts.append(parse_frontmatter(path))
        except (OSError, UnicodeError, yaml.YAMLError, SddError) as exc:
            findings.append(Finding("FRONTMATTER_INVALID", "error", str(exc), relative(path, root)))
    return artifacts, findings


def refs_from(value: Any, key: str = "") -> set[str]:
    refs: set[str] = set()
    if isinstance(value, dict):
        for child_key, child in value.items():
            if REF_KEY.search(str(child_key)):
                if isinstance(child, list):
                    refs.update(str(item) for item in child if item)
                elif child:
                    refs.add(str(child))
            refs.update(refs_from(child, str(child_key)))
    elif isinstance(value, list):
        for child in value:
            refs.update(refs_from(child, key))
    return refs


def rule_ids(artifact: Artifact) -> set[str]:
    feature = artifact.object_id or ""
    return {f"{feature}/{rule}" for rule in RULE_HEADING.findall(artifact.body)}


def prd_item_ids(artifact: Artifact) -> set[str]:
    prd_id = artifact.object_id or ""
    if artifact.kind != "prd" or not prd_id:
        return set()
    return {f"{prd_id}/{item}" for item in PRD_ITEM_HEADING.findall(artifact.body)}


def feature_rule_trace_edges(artifact: Artifact) -> set[tuple[str, str, str]]:
    if artifact.kind != "feature" or not artifact.object_id:
        return set()
    matches = list(RULE_HEADING.finditer(artifact.body))
    edges: set[tuple[str, str, str]] = set()
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(artifact.body)
        block = artifact.body[match.start():end]
        rule = f"{artifact.object_id}/{match.group(1)}"
        for reference in REFERENCE_TOKEN.findall(block):
            if reference.startswith("PRD-") and "/REQ-" in reference:
                edges.add((reference, rule, "implemented-by"))
            elif re.fullmatch(r"ADR-[0-9]{4}", reference):
                edges.add((reference, rule, "governs"))
    return edges


def approval_decision(value: Any) -> str | None:
    return str(value.get("decision")) if isinstance(value, dict) and value.get("decision") else None


def validate_archive_exceptions(artifact: Artifact, rel: str) -> list[Finding]:
    review = artifact.metadata.get("archive_review", {})
    if not isinstance(review, dict):
        return [Finding("ARCHIVE_REVIEW_INVALID", "error", "Archive review must be a mapping", rel)]
    exceptions = review.get("accepted_exceptions", [])
    if not isinstance(exceptions, list):
        return [Finding("ARCHIVE_EXCEPTION_INVALID", "error", "accepted_exceptions must be a list", rel)]
    findings: list[Finding] = []
    headings = list(re.finditer(r"^#{2,6}\s+(EV-[A-Za-z0-9._-]+)\b", artifact.body, re.MULTILINE))
    entries = {
        match.group(1): artifact.body[match.end():headings[index + 1].start() if index + 1 < len(headings) else len(artifact.body)]
        for index, match in enumerate(headings)
    }
    unresolved = set()
    for entry_id, body in entries.items():
        if re.search(r"^-\s+(?:\*\*)?result(?:\*\*)?:\s*(?:pending|failed|blocked)\b", body, re.IGNORECASE | re.MULTILINE):
            unresolved.add(entry_id)
    accepted_local = set()
    for exception in exceptions:
        if not isinstance(exception, dict) or any(
            not isinstance(exception.get(key), str) or not exception[key].strip()
            for key in ("local_evidence", "online_evidence", "reason", "owner")
        ):
            findings.append(Finding("ARCHIVE_EXCEPTION_INVALID", "error", "Each exception requires local_evidence, online_evidence, reason and owner", rel))
            continue
        local, online = exception["local_evidence"], exception["online_evidence"]
        accepted_local.add(local)
        if local not in unresolved or online == local or online not in entries or not re.search(
            r"^-\s+(?:\*\*)?result(?:\*\*)?:\s*passed\b", entries.get(online, ""), re.IGNORECASE | re.MULTILINE,
        ):
            findings.append(Finding("ARCHIVE_ONLINE_EVIDENCE_MISSING", "error", "Exception must link an unresolved local EV to a distinct passed online manual EV", rel, local))
        elif any(not re.search(
            rf"^-\s+(?:\*\*)?{label}(?:\*\*)?:\s*\S", entries[online], re.IGNORECASE | re.MULTILINE,
        ) for label in ("actor", "executed at", "environment", "procedure", "observed result", "covers")):
            findings.append(Finding("ARCHIVE_ONLINE_EVIDENCE_INCOMPLETE", "error", "Online manual evidence requires actor, executed at, environment/version, procedure, observed result and coverage", rel, online))
    if review.get("decision") == "approved":
        if unresolved - accepted_local:
            findings.append(Finding("ARCHIVE_VERIFICATION_GAP", "error", "Approved archive has unaccepted verification gaps", rel))
        if exceptions and any(not review.get(key) for key in ("actor", "at", "source")):
            findings.append(Finding("ARCHIVE_EXCEPTION_APPROVAL_MISSING", "error", "Accepted exceptions require a human actor, timestamp and approval source", rel))
    return findings


def validate_ui_design(root: Path, config: dict[str, Any], artifact: Artifact) -> list[Finding]:
    profile = config["extensions"].get("ui", {})
    if not profile.get("enabled") or artifact.kind != "change-design":
        return []
    change_root = root / config["openspec"]["root"] / "changes"
    if not artifact.path.is_relative_to(change_root) or artifact.path.is_relative_to(change_root / "archive"):
        return []
    rel = relative(artifact.path, root)
    extensions = artifact.metadata.get("extensions", {})
    plan = extensions.get("ui") if isinstance(extensions, dict) else None
    if not isinstance(plan, dict) or plan.get("impact") not in {"none", "local", "new-page", "interaction", "shared"}:
        return [Finding("UI_PLAN_MISSING", "error", "Active UI-enabled Change Design needs an explicit UI impact", rel)]
    if plan["impact"] == "none":
        if not isinstance(plan.get("reason"), str) or not plan["reason"].strip():
            return [Finding("UI_NONE_REASON_MISSING", "error", "No UI impact requires a concrete reason", rel)]
        return []
    findings: list[Finding] = []
    kinds = [kind for kind in config["contracts"]["kinds"] if kind["id"] == profile["contract_kind"]]
    refs = plan.get("contract_refs")
    if not kinds or not isinstance(refs, list) or not refs:
        findings.append(Finding("UI_CONTRACT_REFS_MISSING", "error", "UI plan needs registered current/proposed UI contract paths", rel))
    else:
        for ref in refs:
            if not isinstance(ref, str) or not any(matches_glob(ref, pattern) for kind in kinds for pattern in kind["files"]):
                findings.append(Finding("UI_CONTRACT_REF_INVALID", "error", "UI contract reference is outside its configured kind", rel, str(ref)))
                continue
            path = (root / ref).resolve()
            if Path(ref).is_absolute() or not path.is_relative_to(root.resolve()):
                findings.append(Finding("UI_CONTRACT_REF_INVALID", "error", "UI contract path escapes the repository", rel, ref))
            elif path.is_relative_to((root / config["openspec"]["root"] / "specs").resolve()):
                findings.append(Finding("UI_CONTRACT_REF_INVALID", "error", "UI contracts must remain outside OpenSpec specs", rel, ref))
    previews = plan.get("preview_refs", [])
    if not isinstance(previews, list) or (not previews and plan["impact"] in {"new-page", "interaction", "shared"}):
        findings.append(Finding("UI_PREVIEW_MISSING", "error", "New page/interaction/shared style needs a viewable source-bound preview", rel))
        return findings
    if plan["impact"] in {"new-page", "interaction", "shared"} and not any(
        isinstance(item, dict) and isinstance(item.get("path"), str)
        and Path(item["path"]).suffix.lower() in {".html", ".htm", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg", ".pdf"}
        for item in previews
    ):
        findings.append(Finding("UI_PREVIEW_NOT_VIEWABLE", "error", "UI review needs an HTML/image/PDF entry, not only supporting files", rel))
    for preview in previews:
        if not isinstance(preview, dict) or not isinstance(preview.get("path"), str) or not re.fullmatch(r"[0-9a-f]{64}", str(preview.get("sha256", ""))):
            findings.append(Finding("UI_PREVIEW_BINDING_INVALID", "error", "Preview requires a repository path and SHA-256", rel))
            continue
        path = root / preview["path"]
        if Path(preview["path"]).is_absolute() or not path.resolve().is_relative_to(root.resolve()):
            findings.append(Finding("UI_PREVIEW_PATH_INVALID", "error", "Preview path must stay inside the repository", rel, preview["path"]))
        elif not path.is_file():
            findings.append(Finding("UI_PREVIEW_MISSING", "error", "Retained preview file is missing", rel, preview["path"]))
        elif hashlib.sha256(path.read_bytes()).hexdigest() != preview["sha256"]:
            findings.append(Finding("UI_PREVIEW_CHANGED", "error", "Preview differs from its Design binding; revise and renew affected Gate B", rel, preview["path"]))
    return findings


def validate_project(root: Path, config: dict[str, Any]) -> list[Finding]:
    artifacts, findings = catalog(root, config)
    identities: dict[str, list[Artifact]] = {}

    for artifact in artifacts:
        rel = relative(artifact.path, root)
        meta = artifact.metadata
        if not meta:
            findings.append(Finding("FRONTMATTER_MISSING", "warning", "Managed Markdown has no frontmatter", rel))
            continue
        if meta.get("protocol") != PROTOCOL:
            findings.append(Finding("PROTOCOL_INVALID", "error", f"protocol must be {PROTOCOL}", rel))
        if not artifact.kind:
            findings.append(Finding("KIND_MISSING", "error", "kind is required", rel))
        findings.extend(validate_ui_design(root, config, artifact))
        if artifact.object_id:
            identities.setdefault(artifact.object_id, []).append(artifact)

        if artifact.kind == "prd":
            prd_id = artifact.object_id
            if prd_id and prd_id.lower() not in artifact.path.name.lower():
                findings.append(Finding("ID_FILENAME_MISMATCH", "error", "PRD ID is absent from filename", rel, prd_id))
            if meta.get("status") == "approved" and approval_decision(meta.get("approval")) != "approved":
                findings.append(Finding("GATE_A_MISSING", "error", "Approved PRD requires an approved Gate A record", rel, prd_id))

        if artifact.kind == "feature":
            blocks = re.split(r"(?=^###\s+RULE-)", artifact.body, flags=re.MULTILINE)
            for block in blocks:
                heading = RULE_HEADING.search(block)
                if not heading:
                    continue
                req = re.search(r"\*\*requirement-refs\*\*:\s*\[(.*?)\]", block)
                legacy = re.search(r"\*\*legacy-source\*\*:\s*true\b", block, re.IGNORECASE)
                no_prd = re.search(r"\*\*no-prd-reason\*\*:\s*(.+)", block)
                decisions = re.search(r"\*\*decision-refs\*\*:\s*\[(.*?)\]", block)
                no_prd_value = no_prd.group(1).strip().strip("`").lower() if no_prd else ""
                has_no_prd = no_prd_value not in {"", "null", "none"}
                modes = int(bool(req and req.group(1).strip())) + int(bool(legacy)) + int(bool(has_no_prd and decisions and decisions.group(1).strip()))
                if modes != 1:
                    reference = f"{artifact.object_id}/{heading.group(1)}"
                    findings.append(Finding("RULE_SOURCE_INVALID", "error", "Rule must use exactly one Requirement, Legacy, or No-PRD + Decision source", rel, reference))

        if artifact.kind == "change-tasks":
            for task in CHECKBOX.findall(artifact.body):
                if "Verify:" not in task and "验证：" not in task:
                    findings.append(Finding("TASK_VERIFY_MISSING", "error", "Every task checkbox requires an inline Verify condition", rel, task[:80]))
            findings.extend(validate_parallel_groups(artifact.body, rel))

        if artifact.kind == "contract-impact":
            for contract in config["contracts"].get("kinds", []):
                kind_id = str(contract["id"])
                if not re.search(rf"\b{re.escape(kind_id)}\b", artifact.body, re.IGNORECASE):
                    findings.append(Finding("CONTRACT_KIND_UNACCOUNTED", "error", f"Contract impact does not account for configured kind {kind_id}", rel, kind_id))

        if artifact.kind == "change-evidence":
            findings.extend(validate_archive_exceptions(artifact, rel))

    for object_id, matches in identities.items():
        unique_paths = {item.path for item in matches}
        kinds = {item.kind for item in matches}
        allowed_change_bundle = object_id.startswith("CHG-") and kinds.issubset(set(CHANGE_ARTIFACTS))
        if len(unique_paths) > 1 and not allowed_change_bundle:
            findings.append(Finding("ID_DUPLICATE", "error", f"ID appears in {len(unique_paths)} artifacts", reference=object_id))

    all_rules = set().union(*(rule_ids(a) for a in artifacts if a.kind == "feature"))
    for artifact in artifacts:
        rel = relative(artifact.path, root)
        owner_values: set[str] = set()
        for contract in config["contracts"].get("kinds", []):
            if any(matches_glob(rel, pattern) for pattern in contract.get("files", [])):
                raw = artifact.metadata.get(contract.get("owner_rule_key", "owner-rules"), [])
                owner_values.update(str(item) for item in raw) if isinstance(raw, list) else owner_values.add(str(raw))
        raw_generic = artifact.metadata.get("owner_rules", [])
        owner_values.update(str(item) for item in raw_generic) if isinstance(raw_generic, list) else None
        if artifact.kind == "specialized-contract" and not owner_values:
            findings.append(Finding("CONTRACT_OWNER_MISSING", "error", "Specialized contract requires at least one owner Rule", rel))
        for owner in owner_values:
            if owner and owner not in all_rules:
                findings.append(Finding("TRACE_MISSING_RULE", "error", "Specialized contract references an unknown Rule", rel, owner))

    findings.extend(validate_change_gates(root, config, artifacts))

    open_root = root / config["openspec"]["root"]
    executable = str(config["openspec"]["executable"])
    expected_version = str(config["openspec"]["version"])
    resolved_executable = shutil.which(executable)
    if not resolved_executable:
        findings.append(Finding("OPENSPEC_EXECUTABLE_MISSING", "error", f"OpenSpec executable was not found: {executable}"))
    else:
        try:
            version_result = subprocess.run(
                [resolved_executable, "--version"],
                cwd=open_root.parent,
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
        except subprocess.TimeoutExpired:
            findings.append(Finding("OPENSPEC_VERSION_TIMEOUT", "error", "OpenSpec version check timed out"))
        else:
            installed_version = version_result.stdout.strip().splitlines()[0] if version_result.stdout.strip() else ""
            if version_result.returncode != 0 or not installed_version:
                findings.append(Finding("OPENSPEC_VERSION_UNAVAILABLE", "error", "OpenSpec did not return a usable version"))
            elif installed_version != expected_version:
                findings.append(Finding(
                    "OPENSPEC_VERSION_MISMATCH",
                    "error",
                    f"OpenSpec version {installed_version} does not match configured {expected_version}",
                    remediation=f"Install {executable} {expected_version} or update the reviewed project configuration",
                ))
    schema_file = open_root / "schemas" / "sdd-change" / "schema.yaml"
    if not schema_file.is_file():
        findings.append(Finding("OPENSPEC_SCHEMA_MISSING", "error", "sdd-change schema is missing", relative(schema_file, root)))
    else:
        schema_text = schema_file.read_text(encoding="utf-8")
        if "spec sync" not in schema_text.lower() and "spec_sync" not in schema_text.lower():
            findings.append(Finding("OPENSPEC_SYNC_GUARD_MISSING", "error", "Schema does not explicitly forbid spec sync", relative(schema_file, root)))
    specs_dir = open_root / "specs"
    if specs_dir.exists() and any(path.is_file() for path in specs_dir.rglob("*")):
        findings.append(Finding("OPENSPEC_SECOND_SOURCE", "error", "openspec/specs contains files and risks a second current-contract source", relative(specs_dir, root)))
    return findings


def validate_change_gates(root: Path, config: dict[str, Any], artifacts: list[Artifact]) -> list[Finding]:
    """Check persisted Gate state behind Change progress: Gate B before ticked Tasks, Gate A behind active sources."""
    findings: list[Finding] = []
    changes = (root / config["openspec"]["root"] / "changes").resolve()
    archive = changes / "archive"
    approved_prds = {
        artifact.object_id for artifact in artifacts
        if artifact.kind == "prd" and approval_decision(artifact.metadata.get("approval")) == "approved"
    }
    known_prds = {artifact.object_id for artifact in artifacts if artifact.kind == "prd"}
    bundles: dict[Path, dict[str, Artifact]] = {}
    for artifact in artifacts:
        path = artifact.path.resolve()
        if artifact.kind in CHANGE_ARTIFACTS and path.is_relative_to(changes):
            bundles.setdefault(path.parent, {})[CHANGE_ARTIFACTS[artifact.kind]] = artifact
    for folder, bundle in sorted(bundles.items()):
        tasks = bundle.get("tasks.md")
        checked = re.search(r"^\s*-\s*\[[xX]\]", re.sub(r"<!--.*?-->", "", tasks.body, flags=re.DOTALL), re.MULTILINE) if tasks else None
        if tasks and checked:
            impact = bundle.get("contract-impact.md")
            if impact is None or approval_decision(impact.metadata.get("review")) != "approved":
                findings.append(Finding(
                    "GATE_B_MISSING", "error", "Tasks are checked before Gate B delivery-planning approval",
                    relative(tasks.path, root), tasks.object_id,
                    "Restore unchecked Tasks or record the explicit human Gate B decision in contract-impact.md review",
                ))
        proposal = bundle.get("proposal.md")
        if proposal is None or folder.is_relative_to(archive):
            continue
        sources = [
            *(proposal.metadata.get("prd_refs") or []),
            *(proposal.metadata.get("ac_refs") or []),
        ]
        for prd_id in sorted({str(ref).split("/", 1)[0] for ref in sources if ref}):
            if prd_id in known_prds and prd_id not in approved_prds:
                findings.append(Finding(
                    "CHANGE_SOURCE_UNAPPROVED", "error", "Active Change references a PRD without an approved Gate A record",
                    relative(proposal.path, root), prd_id,
                    "Obtain explicit Gate A approval for the PRD or remove it from the Change sources",
                ))
    return findings


def trace_graph(root: Path, config: dict[str, Any]) -> dict[str, Any]:
    artifacts, parse_findings = catalog(root, config)
    nodes: dict[str, dict[str, str]] = {}
    edges: set[tuple[str, str, str]] = set()
    for artifact in artifacts:
        source = artifact.object_id or relative(artifact.path, root)
        if source.startswith("CHG-"):
            nodes[source] = {"kind": "change", "artifact": relative(artifact.path.parent, root)}
        else:
            nodes[source] = {"kind": artifact.kind or "markdown", "artifact": relative(artifact.path, root)}
        contained = rule_ids(artifact) | prd_item_ids(artifact)
        for rule in rule_ids(artifact):
            nodes[rule] = {"kind": "feature-rule", "artifact": relative(artifact.path, root)}
            edges.add((source, rule, "contains"))
        for item in prd_item_ids(artifact):
            item_kind = item.rsplit("/", 1)[-1].split("-", 1)[0].lower()
            nodes[item] = {"kind": item_kind, "artifact": relative(artifact.path, root)}
            edges.add((source, item, "contains"))
        edges.update(feature_rule_trace_edges(artifact))
        refs = refs_from(artifact.metadata)
        if artifact.kind.startswith("change-") or artifact.kind == "contract-impact":
            refs.update(REFERENCE_TOKEN.findall(artifact.body))
        refs.discard(source)
        refs.difference_update(contained)
        refs.difference_update(item.rsplit("/", 1)[-1] for item in contained)
        for target in refs:
            edges.add((source, target, "references"))
    return {
        "nodes": [{"id": key, **value} for key, value in sorted(nodes.items())],
        "edges": [{"source": s, "target": t, "relation": r} for s, t, r in sorted(edges)],
        "findings": [asdict(item) for item in parse_findings],
    }


def write_json(data: Any, output: str | None) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if output:
        Path(output).resolve().write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


def init_project(args: argparse.Namespace) -> int:
    root = repo_root(args.root)
    config_path = root / ".sdd" / "config.yaml"
    if config_path.exists():
        raise SddError(f"INIT_EXISTS: {relative(config_path, root)} already exists")
    assets = skill_root() / "assets"
    config = yaml.safe_load((assets / "default-config.yaml").read_text(encoding="utf-8"))
    artifact_root = Path(args.artifact_root).as_posix().rstrip("/")
    openspec_root = Path(args.openspec_root).as_posix().rstrip("/")
    if not artifact_root or not openspec_root:
        raise SddError("INIT_ROOT: artifact and OpenSpec roots must not be empty")
    artifact_path = (root / artifact_root).resolve()
    open_root = (root / openspec_root).resolve()
    legacy_open_root = root / "openspec"
    if openspec_root == ".sdd/openspec" and legacy_open_root.exists() and any(legacy_open_root.iterdir()):
        raise SddError("INIT_TARGET_NOT_EMPTY: openspec already contains files; explicitly map or migrate the existing root")
    for label, target in (("OpenSpec", open_root), ("artifact", artifact_path)):
        try:
            target.relative_to(root)
        except ValueError as exc:
            raise SddError(f"INIT_ROOT_OUTSIDE_REPO: {label} root resolves outside the repository") from exc
        reuse_artifacts = label == "artifact" and args.reuse_artifact_root
        if target.exists() and any(target.iterdir()) and not reuse_artifacts:
            raise SddError(f"INIT_TARGET_NOT_EMPTY: {relative(target, root)} already contains files")

    config["project"]["language"] = args.language
    config["project"]["timezone"] = args.timezone
    config["openspec"]["version"] = args.openspec_version
    config["openspec"]["root"] = openspec_root
    config["paths"] = {
        "prds": f"{artifact_root}/requirements/prds",
        "features": f"{artifact_root}/contracts/features",
        "decisions": f"{artifact_root}/decisions",
        "migration_archive": f"{artifact_root}/migrations/archive",
        "template_overrides": f"{artifact_root}/templates",
        "cache": f"{artifact_root}/.cache",
    }
    for entry in args.contract_kind:
        if "=" not in entry:
            raise SddError("INIT_CONTRACT_KIND: use ID=GLOB")
        kind_id, pattern = entry.split("=", 1)
        config["contracts"]["kinds"].append({
            "id": kind_id,
            "format": "markdown",
            "files": [pattern],
            "owner_rule_key": "owner_rules",
            "validators": [],
            "allow_multiple_owner_rules": True,
        })

    try:
        ui_stack = detect_stack(root) if args.ui_stack == "auto" else args.ui_stack
    except (ValueError, OSError) as exc:
        raise SddError(str(exc)) from exc
    config["extensions"]["ui"] = make_profile(ui_stack)
    if ui_stack != "none" and not any(kind["id"] == "ui" for kind in config["contracts"]["kinds"]):
        config["contracts"]["kinds"].append({
            "id": "ui", "format": "markdown", "files": [f"{artifact_root}/contracts/ui/**/*.md"],
            "owner_rule_key": "owner_rules", "validators": [], "allow_multiple_owner_rules": True,
        })

    for key in ("prds", "features", "decisions", "migration_archive", "template_overrides", "cache"):
        (root / config["paths"][key]).mkdir(parents=True, exist_ok=True)
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")

    schema_root = open_root / "schemas" / "sdd-change"
    template_root = schema_root / "templates"
    template_root.mkdir(parents=True, exist_ok=True)
    (open_root / "changes" / "archive").mkdir(parents=True, exist_ok=True)
    shutil.copy2(assets / "openspec" / "config.yaml", open_root / "config.yaml")
    shutil.copy2(assets / "openspec" / "schemas" / "sdd-change" / "schema.yaml", schema_root / "schema.yaml")
    for name in ("proposal.md", "contract-impact.md", "design.md", "tasks.md", "evidence.md"):
        shutil.copy2(assets / "templates" / name, template_root / name)
    print(f"Initialized SDD project at {root}")
    return 0


def status_project(args: argparse.Namespace) -> int:
    start = repo_root(args.root)
    root, config_path, config = load_project(start, args.config)
    artifacts, parse_findings = catalog(root, config)
    counts: dict[str, int] = {}
    active: list[dict[str, str]] = []
    for artifact in artifacts:
        counts[artifact.kind or "unmanaged"] = counts.get(artifact.kind or "unmanaged", 0) + 1
        state = str(artifact.metadata.get("status", ""))
        if artifact.kind == "prd" and state in ACTIVE_PRD:
            active.append({"id": artifact.object_id or "unknown", "kind": artifact.kind, "status": state, "artifact": relative(artifact.path, root)})
        if artifact.kind == "change-proposal" and "/archive/" not in f"/{relative(artifact.path, root)}":
            active.append({"id": artifact.object_id or "unknown", "kind": "change", "status": state or "derived-by-openspec", "artifact": relative(artifact.path.parent, root)})
    result = {
        "project_root": str(root),
        "config": relative(config_path, root),
        "protocol": PROTOCOL,
        "counts": dict(sorted(counts.items())),
        "active": active,
        "parse_findings": [asdict(item) for item in parse_findings],
    }
    if args.subject:
        graph = trace_graph(root, config)
        result["subject"] = args.subject
        result["related_edges"] = [edge for edge in graph["edges"] if args.subject in (edge["source"], edge["target"])]
    write_json(result, None)
    return 1 if parse_findings else 0


def validate_command(args: argparse.Namespace) -> int:
    root, _, config = load_project(repo_root(args.root), args.config)
    findings = validate_project(root, config)
    if args.trace:
        graph = trace_graph(root, config)
        known = {node["id"] for node in graph["nodes"]}
        for edge in graph["edges"]:
            target = edge["target"]
            if target not in known and target.startswith(("PRD-", "CHG-", "ADR-")):
                findings.append(Finding("TRACE_TARGET_UNKNOWN", "error", "Reference target was not found", reference=target))
    findings.sort(key=lambda item: (item.severity, item.code, item.artifact or "", item.reference or ""))
    write_json({"valid": not any(item.severity == "error" for item in findings), "findings": [asdict(item) for item in findings]}, None)
    return 1 if any(item.severity == "error" for item in findings) else 0


def trace_command(args: argparse.Namespace) -> int:
    root, _, config = load_project(repo_root(args.root), args.config)
    graph = trace_graph(root, config)
    if args.reference:
        selected = {
            node["id"]
            for node in graph["nodes"]
            if node["id"] == args.reference or node["id"].startswith(f"{args.reference}/")
        }
        selected.add(args.reference)
        selected_edges: list[dict[str, str]] = []
        for _ in range(2):
            next_edges = [
                edge
                for edge in graph["edges"]
                if edge["source"] in selected or edge["target"] in selected
            ]
            selected_edges = next_edges
            for edge in next_edges:
                selected.update((edge["source"], edge["target"]))
        graph["edges"] = selected_edges
        graph["nodes"] = [node for node in graph["nodes"] if node["id"] in selected]
    write_json(graph, args.output)
    return 0


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify_source(path: Path, text: str) -> str:
    lower = f"{path.as_posix()}\n{text[:4000]}".lower()
    if any(token in lower for token in ("acceptance criterion", "验收标准", "prd-")):
        return "prd-candidate"
    if any(token in lower for token in ("rule-", "业务规则", "feature rule")):
        return "feature-rule-candidate"
    if any(token in lower for token in ("decision", "adr-", "架构决策")):
        return "decision-candidate"
    if any(token in lower for token in ("openapi", "endpoint", "data model", "接口契约", "数据模型")):
        return "specialized-contract-candidate"
    return "unknown"


def migration_inventory(args: argparse.Namespace) -> int:
    root = repo_root(args.root)
    records = []
    for raw in args.source:
        source = (root / raw).resolve()
        try:
            source.relative_to(root)
        except ValueError as exc:
            raise SddError(f"MIGRATION_SOURCE_OUTSIDE_REPO: {source}") from exc
        candidates = [source] if source.is_file() else sorted(path for path in source.rglob("*") if path.is_file())
        for path in candidates:
            try:
                text = path.read_text(encoding="utf-8") if path.suffix.lower() in {".md", ".yaml", ".yml", ".json", ".txt"} else ""
            except UnicodeError:
                text = ""
            records.append({
                "source": relative(path, root),
                "sha256": hash_file(path),
                "size": path.stat().st_size,
                "classification": classify_source(path, text),
            })
    result = {"protocol": PROTOCOL, "kind": "migration-inventory", "sources": records}
    write_json(result, args.output)
    return 0


def migration_plan(args: argparse.Namespace) -> int:
    inventory_path = Path(args.inventory).resolve()
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    inventory_ref = relative(inventory_path, repo_root(args.root))
    rows = []
    unknown = 0
    for item in inventory.get("sources", []):
        classification = item["classification"]
        if classification == "unknown":
            unknown += 1
        rows.append(f"| `{item['source']}` | `{item['sha256']}` | {classification} | pending | pending-review |")
    output = Path(args.output).resolve()
    body = f"""---
protocol: {PROTOCOL}
kind: migration-plan
id: {args.migration_id}
title: Legacy Spec migration
status: draft
source_inventory: {inventory_ref}
source_revision: null
review:
  gate: migration-cutover
  decision: pending
  actor: null
  at: null
  source: null
  note: null
extensions: {{}}
---

# {args.migration_id}: Legacy Spec migration

## Source Snapshot

Inventory contains {len(rows)} files. Unknown classifications: {unknown}.

## Source to Target Mapping

| Source | SHA-256 | Classification | Target | Decision |
|---|---|---|---|---|
{chr(10).join(rows)}

## Blockers

- Every `unknown` classification requires human resolution.
- Every target and decision must be completed before staging.
- Re-run `migrate verify-source` before cutover.

## Validation

- [ ] Candidate tree passes `validate --trace`.
- [ ] No product intent was inferred from implementation alone.
- [ ] No second current-contract source remains after cutover.

## Rollback

Record the reversible file operation list before cutover. This tool does not perform cutover.
"""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(body, encoding="utf-8")
    print(output)
    return 0


def migration_verify_source(args: argparse.Namespace) -> int:
    inventory = json.loads(Path(args.inventory).resolve().read_text(encoding="utf-8"))
    root = repo_root(args.root)
    changed = []
    for item in inventory.get("sources", []):
        path = root / item["source"]
        actual = hash_file(path) if path.is_file() else None
        if actual != item["sha256"]:
            changed.append({"source": item["source"], "expected": item["sha256"], "actual": actual})
    write_json({"valid": not changed, "changed": changed}, None)
    return 1 if changed else 0


def validate_parallel_groups(body: str, artifact: str) -> list[Finding]:
    """Reject independent task groups that are unmarked, misplaced, or able to write the same path."""
    cleaned = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    section: str | None = None
    group: dict[str, Any] | None = None
    groups: list[dict[str, Any]] = []
    findings: list[Finding] = []

    def close_group() -> None:
        nonlocal group
        if group is not None and (group["parallel"] or group["files"] is not None):
            groups.append(group)
        group = None

    for line in cleaned.splitlines():
        heading = re.match(r"^##\s+(\d+)\b", line)
        if heading:
            close_group()
            section = heading.group(1)
            continue
        subheading = re.match(r"^###\s+(.+?)\s*$", line)
        if subheading:
            close_group()
            group = {"heading": subheading.group(1).strip(), "section": section, "parallel": False, "files": None}
            continue
        if re.match(r"^[ \t]*-[ \t]+Parallel:[ \t]*independent[ \t]*$", line):
            if group is None or group["parallel"]:
                findings.append(Finding(
                    "TASK_PARALLEL_MALFORMED", "error",
                    "Parallel: independent belongs once under a level-3 task group", artifact, line.strip()[:80],
                ))
            else:
                group["parallel"] = True
            continue
        files_line = re.match(r"^[ \t]*-[ \t]+Files:[ \t]*(.*)$", line)
        if files_line:
            if group is None or group["files"] is not None:
                findings.append(Finding(
                    "TASK_PARALLEL_MALFORMED", "error",
                    "Files belongs once under the parallel task group it authorizes", artifact, line.strip()[:80],
                ))
            else:
                group["files"] = _task_file_patterns(files_line.group(1))
    close_group()

    valid: list[dict[str, Any]] = []
    for item in groups:
        heading = str(item["heading"])
        if item["files"] is not None and not item["parallel"]:
            findings.append(Finding("TASK_PARALLEL_MALFORMED", "error", "A Files list requires Parallel: independent", artifact, heading))
            continue
        if not item["parallel"]:
            continue
        if item["section"] != "2":
            findings.append(Finding(
                "TASK_PARALLEL_FORBIDDEN", "error",
                "Parallel groups are allowed only under the section 2 implementation heading", artifact, heading,
            ))
            continue
        patterns = item["files"] if isinstance(item["files"], list) else []
        normalized: list[str] = []
        invalid = False
        for pattern in patterns:
            try:
                normalized.append(normalize_task_glob(pattern))
            except ValueError:
                findings.append(Finding(
                    "TASK_PARALLEL_MALFORMED", "error",
                    "Parallel Files entries must be repository-relative globs without '..'", artifact, pattern,
                ))
                invalid = True
        if invalid or not normalized:
            if not patterns:
                findings.append(Finding("TASK_PARALLEL_MALFORMED", "error", "A parallel group requires a Files list", artifact, heading))
            continue
        item["normalized"] = normalized
        valid.append(item)

    for left, right in itertools_pairs(valid):
        for left_pattern in left["normalized"]:
            for right_pattern in right["normalized"]:
                if task_globs_overlap(left_pattern, right_pattern):
                    findings.append(Finding(
                        "TASK_PARALLEL_OVERLAP", "error",
                        "Parallel groups must have disjoint Files", artifact,
                        f"{left['heading']} [{left_pattern}] / {right['heading']} [{right_pattern}]",
                    ))
    return findings


def _task_file_patterns(text: str) -> list[str]:
    quoted = re.findall(r"`([^`]+)`", text)
    parts = quoted if quoted else text.split(",")
    return [part.strip().strip("'\"") for part in parts if part.strip().strip("'\"")]


def normalize_task_glob(pattern: str) -> str:
    text = pattern.strip().replace("\\", "/")
    if text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        raise ValueError(pattern)
    while text.startswith("./"):
        text = text[2:]
    text = text.strip("/")
    parts = [part for part in text.split("/") if part]
    if not parts or any(part in {".", ".."} for part in parts) or any(token in text for token in "{}!\n"):
        raise ValueError(pattern)
    return "/".join(parts)


def task_globs_overlap(left: str, right: str) -> bool:
    left_parts = left.split("/")
    right_parts = right.split("/")

    def rec(i: int, j: int) -> bool:
        if i == len(left_parts) and j == len(right_parts):
            return True
        if i < len(left_parts) and left_parts[i] == "**" and rec(i + 1, j):
            return True
        if j < len(right_parts) and right_parts[j] == "**" and rec(i, j + 1):
            return True
        if i < len(left_parts) and j < len(right_parts):
            if left_parts[i] == "**" and right_parts[j] != "**":
                return rec(i, j + 1)
            if right_parts[j] == "**" and left_parts[i] != "**":
                return rec(i + 1, j)
            if left_parts[i] != "**" and _segment_globs_overlap(left_parts[i], right_parts[j]) and rec(i + 1, j + 1):
                return True
        return False

    return rec(0, 0)


def _segment_globs_overlap(left: str, right: str) -> bool:
    if "[" in left + right or "]" in left + right:
        return True
    memo: dict[tuple[int, int], bool] = {}
    visiting: set[tuple[int, int]] = set()

    def rec(i: int, j: int) -> bool:
        key = (i, j)
        if key in memo:
            return memo[key]
        if key in visiting:
            return False
        visiting.add(key)
        if i == len(left) and j == len(right):
            memo[key] = True
            visiting.remove(key)
            return True
        result = False
        if i < len(left) and left[i] == "*" and rec(i + 1, j):
            result = True
        elif j < len(right) and right[j] == "*" and rec(i, j + 1):
            result = True
        elif i < len(left) and j < len(right):
            left_step = _glob_step(left, i)
            right_step = _glob_step(right, j)
            if left_step[0] == "star" and right_step[0] == "any":
                result = rec(i, right_step[1])
            elif left_step[0] == "star" and right_step[0] == "lit":
                result = rec(i, right_step[2])
            elif right_step[0] == "star" and left_step[0] == "any":
                result = rec(left_step[1], j)
            elif right_step[0] == "star" and left_step[0] == "lit":
                result = rec(left_step[2], j)
            elif left_step[0] == "any" and right_step[0] == "any":
                result = rec(left_step[1], right_step[1])
            elif left_step[0] == "any" and right_step[0] == "lit":
                result = rec(left_step[1], right_step[2])
            elif right_step[0] == "any" and left_step[0] == "lit":
                result = rec(left_step[2], right_step[1])
            elif left_step[0] == "lit" and right_step[0] == "lit" and left_step[1] == right_step[1]:
                result = rec(left_step[2], right_step[2])
        memo[key] = result
        visiting.remove(key)
        return result

    return rec(0, 0)


def _glob_step(pattern: str, index: int) -> tuple[Any, ...]:
    if pattern[index] == "*":
        return ("star", index)
    if pattern[index] == "?":
        return ("any", index + 1)
    return ("lit", pattern[index], index + 1)


def itertools_pairs(items: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    return [(items[index], items[later]) for index in range(len(items)) for later in range(index + 1, len(items))]


def matches_glob(path: str, pattern: str) -> bool:
    """Match repository segments; ** includes zero or more complete segments."""
    parts = os.path.normcase(path).replace("\\", "/").split("/")
    tokens = os.path.normcase(pattern).replace("\\", "/").split("/")

    def match(i: int, j: int) -> bool:
        if j == len(tokens):
            return i == len(parts)
        if tokens[j] == "**":
            return match(i, j + 1) or (i < len(parts) and match(i + 1, j))
        return i < len(parts) and fnmatch.fnmatchcase(parts[i], tokens[j]) and match(i + 1, j + 1)

    return match(0, 0)


def maintenance_check(args: argparse.Namespace) -> int:
    root = repo_root(args.root)
    config = None
    try:
        root, _, config = load_project(root, args.config)
    except SddError as exc:
        if args.config or os.environ.get("SDD_CONFIG") or not str(exc).startswith("SDD_CONFIG_NOT_FOUND:"):
            raise
    reasons = []
    if args.impact != "routine":
        reasons.append(f"declared-{args.impact}-impact")
    policy = config["workflow"]["maintenance_exemption"] if config else {"enabled": True, "include": [], "exclude": []}
    if not policy["enabled"]:
        reasons.append("project-policy-disabled")
    protected = [".sdd/config.yaml"]
    if config:
        for key in ("prds", "features", "decisions", "migration_archive"):
            protected.append(config["paths"][key].replace("\\", "/").rstrip("/") + "/**")
        protected.append(f"{config['openspec']['root'].rstrip('/')}/**")
        for kind in config["contracts"]["kinds"]:
            protected.extend(kind["files"])
    for raw in args.path:
        path = (root / raw).resolve()
        try:
            name = path.relative_to(root).as_posix()
        except ValueError:
            reasons.append(f"outside-repository:{raw}")
            continue
        if path == root or path.is_dir():
            reasons.append(f"file-path-required:{raw}")
        elif any(matches_glob(name, pattern) for pattern in protected):
            reasons.append(f"protected-artifact:{name}")
        elif any(matches_glob(name, pattern) for pattern in policy["exclude"]):
            reasons.append(f"excluded:{name}")
        elif policy["include"] and not any(matches_glob(name, pattern) for pattern in policy["include"]):
            reasons.append(f"not-included:{name}")
    print(json.dumps({"eligible": not reasons, "reasons": reasons, "semantic_check_required": True}, ensure_ascii=True))
    return 0 if not reasons else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sdd", description="Deterministic operations for the sdd-workflow protocol")
    parser.add_argument("--root", help="Repository root or a directory below it")
    parser.add_argument("--config", help="Explicit .sdd/config.yaml path")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Initialize a Greenfield SDD project")
    init.add_argument("--language", default="zh-CN")
    init.add_argument("--timezone", default="Asia/Shanghai")
    init.add_argument("--openspec-version", required=True)
    init.add_argument("--artifact-root", default=".sdd", help="Candidate artifact root; config remains at .sdd/config.yaml")
    init.add_argument("--openspec-root", default=".sdd/openspec", help="OpenSpec root relative to the repository")
    init.add_argument("--reuse-artifact-root", action="store_true", help="Reuse an existing migration artifact root; never reuses OpenSpec or config targets")
    init.add_argument("--contract-kind", action="append", default=[], metavar="ID=GLOB")
    init.add_argument("--ui-stack", choices=["auto", "none", "design", "vue", "react"], default="auto",
                      help="Detect UI dependencies or select the confirmed project UI profile")
    init.set_defaults(handler=init_project)

    maintenance = sub.add_parser("maintenance-check", help="Check path policy; semantic impact is declared by the agent")
    maintenance.add_argument("--path", action="append", required=True)
    maintenance.add_argument("--impact", choices=["routine", "business", "contract", "major"], default="routine")
    maintenance.set_defaults(handler=maintenance_check)

    status = sub.add_parser("status", help="Derive project workflow status")
    status.add_argument("--subject")
    status.set_defaults(handler=status_project)

    validate = sub.add_parser("validate", help="Validate protocol artifacts and gates")
    validate.add_argument("--trace", action="store_true")
    validate.set_defaults(handler=validate_command)

    trace = sub.add_parser("trace", help="Build the derived traceability graph")
    trace.add_argument("reference", nargs="?")
    trace.add_argument("--output")
    trace.set_defaults(handler=trace_command)

    migrate = sub.add_parser("migrate", help="Prepare a controlled Brownfield migration")
    migrate_sub = migrate.add_subparsers(dest="migration_command", required=True)
    inventory = migrate_sub.add_parser("inventory", help="Hash and classify source files without modifying them")
    inventory.add_argument("--source", action="append", required=True)
    inventory.add_argument("--output", required=True)
    inventory.set_defaults(handler=migration_inventory)
    plan = migrate_sub.add_parser("plan", help="Generate a human-reviewed migration plan")
    plan.add_argument("--inventory", required=True)
    plan.add_argument("--migration-id", required=True)
    plan.add_argument("--output", required=True)
    plan.set_defaults(handler=migration_plan)
    verify = migrate_sub.add_parser("verify-source", help="Block cutover when source hashes changed")
    verify.add_argument("--inventory", required=True)
    verify.set_defaults(handler=migration_verify_source)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.handler(args))
    except (SddError, OSError, yaml.YAMLError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
