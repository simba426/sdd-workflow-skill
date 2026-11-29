from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills/sdd-workflow/scripts"
sys.path.insert(0, str(SCRIPTS))

import sdd  # noqa: E402

APPROVED = (
    "  decision: approved\n  actor: Tester\n  at: 2026-10-16T12:00:00+08:00\n"
    "  source: user-in-conversation\n  note: null\n"
)
PENDING = "  decision: pending\n  actor: null\n  at: null\n  source: null\n  note: null\n"


def run_cli(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(root), *args],
        cwd=ROOT, check=False, capture_output=True, text=True,
    )


def init(root: Path, *extra: str) -> None:
    result = run_cli(root, "init", "--openspec-version", "1.14.1", "--ui-stack", "none", *extra)
    assert result.returncode == 0, result.stderr


def codes(root: Path) -> dict[str, list[dict[str, str]]]:
    project_root, _, config = sdd.load_project(root)
    grouped: dict[str, list[dict[str, str]]] = {}
    for finding in sdd.validate_project(project_root, config):
        grouped.setdefault(finding.code, []).append({"artifact": finding.artifact, "reference": finding.reference})
    return grouped


def write_prd(root: Path, decision: str) -> None:
    status = "approved" if decision == APPROVED else "in-review"
    (root / ".sdd/requirements/prds/prd-1-example.md").write_text(
        f"---\nprotocol: sdd/v1\nkind: prd\nid: PRD-1\ntitle: Example\nstatus: {status}\n"
        f"approval:\n  gate: product-approval\n{decision}extensions: {{}}\n---\n# Example\n### REQ-01 Behavior\n#### AC-01 Observable\n",
        encoding="utf-8",
    )


def write_change(root: Path, review: str, checkbox: str, folder: str = "chg-1-example") -> Path:
    change = root / ".sdd/openspec/changes" / folder
    change.mkdir(parents=True)
    (change / "proposal.md").write_text(
        "---\nprotocol: sdd/v1\nkind: change-proposal\nid: CHG-1\ntitle: Example\nstatus: draft\ntype: feature\n"
        "risk: low\nprd_refs: [PRD-1]\nac_refs: [PRD-1/AC-01]\nrule_refs: []\nno_prd_reason: null\nextensions: {}\n---\n# CHG-1\n",
        encoding="utf-8",
    )
    (change / "contract-impact.md").write_text(
        "---\nprotocol: sdd/v1\nkind: contract-impact\nchange_id: CHG-1\nstatus: draft\n"
        f"review:\n  gate: delivery-planning-approval\n{review}extensions: {{}}\n---\n# Contract Impact\n",
        encoding="utf-8",
    )
    (change / "tasks.md").write_text(
        "---\nprotocol: sdd/v1\nkind: change-tasks\nchange_id: CHG-1\nstatus: draft\nextensions: {}\n---\n"
        f"## 2. Implementation Groups\n\n<!-- - [x] example only Verify: none -->\n- [{checkbox}] 2.1 Behavior Verify: pytest\n",
        encoding="utf-8",
    )
    return change


def test_checked_task_requires_gate_b_approval(tmp_path: Path) -> None:
    init(tmp_path)
    write_prd(tmp_path, APPROVED)
    change = write_change(tmp_path, PENDING, "x")
    assert "GATE_B_MISSING" in codes(tmp_path)

    impact = change / "contract-impact.md"
    impact.write_text(impact.read_text(encoding="utf-8").replace(PENDING, APPROVED), encoding="utf-8")
    assert "GATE_B_MISSING" not in codes(tmp_path)


def test_unchecked_tasks_and_commented_examples_allow_pending_gate_b(tmp_path: Path) -> None:
    init(tmp_path)
    write_prd(tmp_path, APPROVED)
    write_change(tmp_path, PENDING, " ")
    assert "GATE_B_MISSING" not in codes(tmp_path)


def test_active_change_requires_approved_prd_source(tmp_path: Path) -> None:
    init(tmp_path)
    write_prd(tmp_path, PENDING)
    write_change(tmp_path, PENDING, " ")
    found = codes(tmp_path)
    assert [item["reference"] for item in found["CHANGE_SOURCE_UNAPPROVED"]] == ["PRD-1"]

    write_prd(tmp_path, APPROVED)
    assert "CHANGE_SOURCE_UNAPPROVED" not in codes(tmp_path)


def test_archived_change_is_not_checked_against_current_prd_state(tmp_path: Path) -> None:
    init(tmp_path)
    write_prd(tmp_path, PENDING)
    write_change(tmp_path, APPROVED, "x", folder="archive/2026-01-01-chg-1-example")
    assert "CHANGE_SOURCE_UNAPPROVED" not in codes(tmp_path)


def test_custom_owner_rule_key_matches_files_directly_below_double_star(tmp_path: Path) -> None:
    init(tmp_path, "--contract-kind", "api=.sdd/contracts/api/**/*.md")
    config_path = tmp_path / ".sdd/config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["contracts"]["kinds"][-1]["owner_rule_key"] = "owners"
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    contract = tmp_path / ".sdd/contracts/api/example.md"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        "---\nprotocol: sdd/v1\nkind: specialized-contract\nid: api/example\ntitle: Example\nstatus: active\n"
        "owners: [missing/RULE-09]\nextensions: {}\n---\n# Example\n",
        encoding="utf-8",
    )
    found = codes(tmp_path)
    assert "CONTRACT_OWNER_MISSING" not in found
    assert [item["reference"] for item in found["TRACE_MISSING_RULE"]] == ["missing/RULE-09"]


def test_empty_openspec_specs_directories_are_not_a_second_source(tmp_path: Path) -> None:
    init(tmp_path)
    specs = tmp_path / ".sdd/openspec/specs/empty"
    specs.mkdir(parents=True)
    assert "OPENSPEC_SECOND_SOURCE" not in codes(tmp_path)
    (specs / "spec.md").write_text("# Spec\n", encoding="utf-8")
    assert "OPENSPEC_SECOND_SOURCE" in codes(tmp_path)


def test_migration_artifacts_store_repository_relative_paths(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / "legacy").mkdir(parents=True)
    (repo / "legacy/spec.md").write_text("# Spec\n", encoding="utf-8")
    inventory = repo / "migration/inventory.json"
    inventory.parent.mkdir()
    assert run_cli(repo, "migrate", "inventory", "--source", "legacy", "--output", str(inventory)).returncode == 0
    payload = json.loads(inventory.read_text(encoding="utf-8"))
    assert "root" not in payload and payload["sources"][0]["source"] == "legacy/spec.md"
    plan = repo / "migration/plan.md"
    assert run_cli(repo, "migrate", "plan", "--inventory", str(inventory), "--migration-id", "MIG-1", "--output", str(plan)).returncode == 0
    assert "source_inventory: migration/inventory.json\n" in plan.read_text(encoding="utf-8")
    assert str(tmp_path) not in plan.read_text(encoding="utf-8")

    moved = tmp_path / "moved"
    repo.rename(moved)
    verified = run_cli(moved, "migrate", "verify-source", "--inventory", str(moved / "migration/inventory.json"))
    assert verified.returncode == 0, verified.stdout + verified.stderr


def heading_slugs(path: Path) -> set[str]:
    slugs = set()
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*$", path.read_text(encoding="utf-8"), re.MULTILINE):
        slug = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        slugs.add(slug)
    return slugs


def test_skill_document_links_and_anchors_resolve() -> None:
    documents = [
        ROOT / "README.md",
        ROOT / "README.zh-CN.md",
        ROOT / "THIRD_PARTY_NOTICES.md",
        *ROOT.glob("skills/*/SKILL.md"),
        *ROOT.glob("skills/sdd-workflow/references/*.md"),
    ]
    broken = []
    for document in documents:
        for target in re.findall(r"\]\(([^)\s]+)\)", document.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target):
                continue
            file_part, _, anchor = target.partition("#")
            linked = (document.parent / file_part).resolve() if file_part else document
            if not linked.exists():
                broken.append(f"{document.relative_to(ROOT)} -> {target}")
            elif anchor and linked.suffix == ".md" and anchor not in heading_slugs(linked):
                broken.append(f"{document.relative_to(ROOT)} -> {target}")
    assert broken == []


def test_application_standards_are_scoped_to_the_project_not_applied_by_default() -> None:
    selection = (ROOT / "skills/sdd-workflow/references/openspec-change.md").read_text(encoding="utf-8")
    assert "repository's own development standards" in selection
    assert "docs/development-standards.md" in selection
    for name in ("contract-apply.md", "maintenance.md", "ui-workflow.md", "verification-archive.md"):
        text = (ROOT / "skills/sdd-workflow/references" / name).read_text(encoding="utf-8")
        assert "](application-development.md" not in text, name
