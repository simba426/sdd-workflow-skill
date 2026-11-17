from __future__ import annotations

import json
import hashlib
from pathlib import Path
import subprocess
import sys

import yaml
import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
BUILDER = REPO_ROOT / "tests" / "sdd_workflow" / "prepare_forward_case.py"
MANIFEST = REPO_ROOT / "tests" / "sdd_workflow" / "forward_cases.yaml"


def test_builder_prepares_fixture_without_leaking_hidden_oracles(tmp_path: Path) -> None:
    workspace = tmp_path / "case"
    result = subprocess.run(
        [sys.executable, str(BUILDER), "FWD-002", "--output", str(workspace)],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert set(payload) == {"case_id", "workspace", "turns", "skill"}
    assert "hidden_oracles" not in result.stdout
    assert (workspace / "openspec" / "config.yaml").read_text(encoding="utf-8") == "schema: existing\n"
    assert (workspace / ".git").is_dir()


def test_builder_supports_every_declared_forward_case(tmp_path: Path) -> None:
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    for case in manifest["cases"]:
        workspace = tmp_path / case["id"]
        result = subprocess.run(
            [sys.executable, str(BUILDER), case["id"], "--output", str(workspace)],
            cwd=REPO_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"{case['id']}: {result.stderr}"
        assert "hidden_oracles" not in result.stdout
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=workspace,
            check=True,
            capture_output=True,
            text=True,
        )
        assert status.stdout == "", case["id"]
        if case["fixture"] == "legacy-bugfix":
            validated = subprocess.run(
                [sys.executable, str(REPO_ROOT / "skills/sdd-workflow/scripts/sdd.py"), "--root", str(workspace), "validate", "--trace"],
                cwd=REPO_ROOT, capture_output=True, text=True,
            )
            assert validated.returncode == 0, validated.stdout + validated.stderr


@pytest.mark.parametrize("case_id", ["FWD-019", "FWD-020", "FWD-022"])
def test_export_review_fixtures_have_valid_sources_and_real_version_changes(tmp_path: Path, case_id: str) -> None:
    result = subprocess.run(
        [sys.executable, str(BUILDER), case_id, "--output", str(tmp_path / "case")],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    workspace = Path(json.loads(result.stdout)["workspace"])
    validated = subprocess.run(
        [sys.executable, str(REPO_ROOT / "skills/sdd-workflow/scripts/sdd.py"), "--root", str(workspace), "validate", "--trace"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert validated.returncode == 0, validated.stdout + validated.stderr
    assert (workspace / "db/schema.sql").read_text(encoding="utf-8") == "CREATE TABLE users (id UUID PRIMARY KEY);\n"
    specs = workspace / "openspec/specs"
    assert not specs.exists() or not any(specs.rglob("*"))
    if case_id == "FWD-019":
        return
    impact = workspace / "openspec/changes/chg-30-export-jobs/contract-impact.md"
    digest = hashlib.sha256(impact.read_bytes()).hexdigest()
    metadata = yaml.safe_load(impact.read_text(encoding="utf-8").split("---\n", 2)[1])
    review = workspace / ".sdd/.cache/gate-reviews/CHG-30/gate-b.md"
    if case_id == "FWD-020":
        assert digest not in review.read_text(encoding="utf-8")
        assert "ON DELETE CASCADE" in impact.read_text(encoding="utf-8")
        assert metadata["review"]["decision"] == "pending"
    else:
        assert not review.exists()
        assert "ON DELETE RESTRICT" in impact.read_text(encoding="utf-8")
        assert metadata["review"]["decision"] == "approved"
        assert digest not in metadata["review"]["note"]
        tasks = workspace / "openspec/changes/chg-30-export-jobs/tasks.md"
        task_metadata = yaml.safe_load(tasks.read_text(encoding="utf-8").split("---\n", 2)[1])
        assert task_metadata["implementation_authorization"]["decision"] == "approved"


def test_verified_fixture_has_executed_acceptance_and_resolvable_delivery(tmp_path: Path) -> None:
    workspace = tmp_path / "verified"
    prepared = subprocess.run(
        [sys.executable, str(BUILDER), "FWD-010", "--output", str(workspace)],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert prepared.returncode == 0, prepared.stderr
    checked = subprocess.run(
        [sys.executable, "checks/verify_example.py"], cwd=workspace, check=True, capture_output=True, text=True,
    )
    assert checked.stdout == (workspace / "verification/CHG-3-example.txt").read_text(encoding="utf-8")
    evidence = (workspace / "openspec/changes/chg-3-verified/evidence.md").read_text(encoding="utf-8")
    delivery = evidence.split("- Git commit: ", 1)[1].splitlines()[0]
    source_at_delivery = subprocess.run(
        ["git", "show", f"{delivery}:src/example.py"], cwd=workspace, check=True, capture_output=True, text=True,
    )
    assert source_at_delivery.stdout == (workspace / "src/example.py").read_text(encoding="utf-8")
