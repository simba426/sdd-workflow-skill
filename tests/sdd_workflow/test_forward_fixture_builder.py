from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import yaml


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
