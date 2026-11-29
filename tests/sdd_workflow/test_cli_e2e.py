from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SDD = REPO_ROOT / "skills" / "sdd-workflow" / "scripts" / "sdd.py"


def run_cli(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SDD), "--root", str(root), *args],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def run_openspec(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    executable = shutil.which("openspec")
    assert executable is not None
    return subprocess.run(
        [executable, *args],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )


def test_validate_rejects_installed_openspec_version_mismatch(tmp_path: Path) -> None:
    initialized = run_cli(
        tmp_path,
        "init",
        "--openspec-version",
        "0.0.0",
        "--artifact-root",
        ".sdd-pilot",
        "--openspec-root",
        ".sdd-pilot/openspec",
    )
    assert initialized.returncode == 0, initialized.stderr

    validated = run_cli(tmp_path, "validate")
    assert validated.returncode == 1
    payload = json.loads(validated.stdout)
    assert any(item["code"] == "OPENSPEC_VERSION_MISMATCH" for item in payload["findings"])


def test_greenfield_init_exposes_five_artifact_openspec_dag(tmp_path: Path) -> None:
    initialized = run_cli(
        tmp_path,
        "init",
        "--openspec-version",
        "1.14.1",
        "--artifact-root",
        ".sdd-pilot",
        "--openspec-root",
        ".sdd-pilot/openspec",
    )
    assert initialized.returncode == 0, initialized.stderr

    validated = run_cli(tmp_path, "validate", "--trace")
    assert validated.returncode == 0, validated.stdout

    planning_root = tmp_path / ".sdd-pilot"
    schema = run_openspec(planning_root, "schema", "validate", "sdd-change")
    assert schema.returncode == 0, schema.stderr

    created = run_openspec(
        planning_root,
        "new",
        "change",
        "chg-1-forward-test",
        "--schema",
        "sdd-change",
        "--json",
    )
    assert created.returncode == 0, created.stderr
    metadata = planning_root / "openspec" / "changes" / "chg-1-forward-test" / ".openspec.yaml"
    assert "skip_specs: true" in metadata.read_text(encoding="utf-8")

    status = run_openspec(planning_root, "status", "--change", "chg-1-forward-test", "--json")
    assert status.returncode == 0, status.stderr
    artifact_ids = [item["id"] for item in json.loads(status.stdout)["artifacts"]]
    assert artifact_ids == ["proposal", "contract-impact", "design", "tasks", "evidence"]
    specs_root = planning_root / "openspec" / "specs"
    assert not specs_root.exists() or not any(specs_root.rglob("*"))


def test_init_refuses_to_overwrite_existing_openspec_root(tmp_path: Path) -> None:
    existing = tmp_path / "openspec" / "config.yaml"
    existing.parent.mkdir(parents=True)
    existing.write_text("schema: existing\n", encoding="utf-8")

    initialized = run_cli(tmp_path, "init", "--openspec-version", "1.14.1")

    assert initialized.returncode == 2
    assert "INIT_TARGET_NOT_EMPTY" in initialized.stderr
    assert existing.read_text(encoding="utf-8") == "schema: existing\n"
    assert not (tmp_path / ".sdd" / "config.yaml").exists()


def test_brownfield_init_requires_explicit_artifact_root_reuse(tmp_path: Path) -> None:
    plan = tmp_path / ".sdd-pilot" / "migrations" / "MIG-1-plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("approved mapping\n", encoding="utf-8")
    common = (
        "init",
        "--openspec-version",
        "1.14.1",
        "--artifact-root",
        ".sdd-pilot",
        "--openspec-root",
        ".sdd-pilot/openspec",
    )

    refused = run_cli(tmp_path, *common)
    assert refused.returncode == 2
    assert "INIT_TARGET_NOT_EMPTY" in refused.stderr

    initialized = run_cli(tmp_path, *common, "--reuse-artifact-root")
    assert initialized.returncode == 0, initialized.stderr
    assert plan.read_text(encoding="utf-8") == "approved mapping\n"
    assert (tmp_path / ".sdd" / "config.yaml").is_file()


def test_migration_source_hash_change_blocks_progress(tmp_path: Path) -> None:
    source = tmp_path / "legacy" / "spec.md"
    source.parent.mkdir()
    source.write_text("# Stable source\n", encoding="utf-8")
    inventory = tmp_path / "migration" / "inventory.json"
    inventory.parent.mkdir()

    scanned = run_cli(
        tmp_path,
        "migrate",
        "inventory",
        "--source",
        "legacy",
        "--output",
        str(inventory),
    )
    assert scanned.returncode == 0, scanned.stderr

    source.write_text("# Changed source\n", encoding="utf-8")
    verified = run_cli(
        tmp_path,
        "migrate",
        "verify-source",
        "--inventory",
        str(inventory),
    )
    assert verified.returncode == 1
    payload = json.loads(verified.stdout)
    assert payload["valid"] is False
    assert payload["changed"][0]["source"] == "legacy/spec.md"


def test_validate_reports_identity_gate_and_contract_owner_errors(tmp_path: Path) -> None:
    initialized = run_cli(
        tmp_path,
        "init",
        "--openspec-version",
        "1.14.1",
        "--artifact-root",
        ".sdd-pilot",
        "--openspec-root",
        ".sdd-pilot/openspec",
        "--contract-kind",
        "api=.sdd-pilot/contracts/api/**/*.md",
    )
    assert initialized.returncode == 0, initialized.stderr

    prds = tmp_path / ".sdd-pilot" / "requirements" / "prds"
    (prds / "prd-1-a.md").write_text(
        "---\nprotocol: sdd/v1\nkind: prd\nid: PRD-1\ntitle: A\nstatus: approved\nextensions: {}\n---\n# A\n",
        encoding="utf-8",
    )
    (prds / "prd-1-b.md").write_text(
        "---\nprotocol: sdd/v1\nkind: prd\nid: PRD-1\ntitle: B\nstatus: draft\nextensions: {}\n---\n# B\n",
        encoding="utf-8",
    )
    contract = tmp_path / ".sdd-pilot" / "contracts" / "api" / "example.md"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        "---\nprotocol: sdd/v1\nkind: specialized-contract\nid: api/example\ntitle: Example\nstatus: active\ncontract_kind: api\nowner_rules: []\nextensions: {}\n---\n# Example\n",
        encoding="utf-8",
    )

    validated = run_cli(tmp_path, "validate")
    assert validated.returncode == 1
    codes = {item["code"] for item in json.loads(validated.stdout)["findings"]}
    assert {"ID_DUPLICATE", "GATE_A_MISSING", "CONTRACT_OWNER_MISSING"}.issubset(codes)


def test_trace_expands_requirement_rule_and_contract_edges(tmp_path: Path) -> None:
    initialized = run_cli(
        tmp_path,
        "init",
        "--openspec-version",
        "1.14.1",
        "--artifact-root",
        ".sdd-pilot",
        "--openspec-root",
        ".sdd-pilot/openspec",
        "--contract-kind",
        "api=.sdd-pilot/contracts/api/**/*.md",
    )
    assert initialized.returncode == 0, initialized.stderr

    prd = tmp_path / ".sdd-pilot" / "requirements" / "prds" / "prd-1-example.md"
    prd.write_text(
        "---\nprotocol: sdd/v1\nkind: prd\nid: PRD-1\ntitle: Example\nstatus: approved\napproval:\n  gate: product-approval\n  decision: approved\n  actor: Tester\n  at: 2026-10-16T12:00:00+08:00\n  source: user-in-conversation\n  note: null\nextensions: {}\n---\n# Example\n### REQ-01 Behavior\n#### AC-01 Observable\n",
        encoding="utf-8",
    )
    rules = tmp_path / ".sdd-pilot" / "contracts" / "features" / "example" / "rules.md"
    rules.parent.mkdir(parents=True)
    rules.write_text(
        "---\nprotocol: sdd/v1\nkind: feature\nid: example\ntitle: Example\nstatus: active\nextensions: {}\n---\n# Example\n### RULE-01 Behavior\n- **status**: active\n- **requirement-refs**: [PRD-1/REQ-01]\n- **legacy-source**: false\n- **no-prd-reason**: null\n- **decision-refs**: []\n",
        encoding="utf-8",
    )
    contract = tmp_path / ".sdd-pilot" / "contracts" / "api" / "example.md"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        "---\nprotocol: sdd/v1\nkind: specialized-contract\nid: api/example\ntitle: Example API\nstatus: active\ncontract_kind: api\nowner_rules: [example/RULE-01]\nextensions: {}\n---\n# Example API\n",
        encoding="utf-8",
    )

    traced = run_cli(tmp_path, "trace", "PRD-1")
    assert traced.returncode == 0, traced.stderr
    edges = {
        (item["source"], item["target"], item["relation"])
        for item in json.loads(traced.stdout)["edges"]
    }
    assert ("PRD-1/REQ-01", "example/RULE-01", "implemented-by") in edges
    assert ("api/example", "example/RULE-01", "references") in edges
