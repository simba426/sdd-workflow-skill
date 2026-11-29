from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import yaml

from test_cli_e2e import run_cli


def initialize(root: Path) -> dict:
    assert run_cli(root, "init", "--openspec-version", "1.14.1").returncode == 0
    return yaml.safe_load((root / ".sdd/config.yaml").read_text(encoding="utf-8"))


def save(root: Path, config: dict) -> None:
    (root / ".sdd/config.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")


def test_uninitialized_maintenance_needs_no_artifacts(tmp_path):
    result = run_cli(tmp_path, "maintenance-check", "--path", "src/main.py")
    assert result.returncode == 0
    assert json.loads(result.stdout)["semantic_check_required"]
    assert list(tmp_path.iterdir()) == []


def test_existing_disabled_policy_is_preserved(tmp_path):
    config = initialize(tmp_path)
    config["workflow"]["maintenance_exemption"]["enabled"] = False
    save(tmp_path, config)
    before = (tmp_path / ".sdd/config.yaml").read_bytes()
    result = run_cli(tmp_path, "maintenance-check", "--path", "src/main.py")
    assert result.returncode == 1
    assert "project-policy-disabled" in json.loads(result.stdout)["reasons"]
    assert (tmp_path / ".sdd/config.yaml").read_bytes() == before


def test_include_exclude_and_mixed_paths(tmp_path):
    config = initialize(tmp_path)
    config["workflow"]["maintenance_exemption"].update(include=["src/**/*.py"], exclude=["src/generated/**"])
    save(tmp_path, config)
    assert run_cli(tmp_path, "maintenance-check", "--path", "src/main.py", "--path", "src/deep/main.py").returncode == 0
    assert run_cli(tmp_path, "maintenance-check", "--path", "src/main.py", "--path", "other/main.py").returncode == 1
    assert run_cli(tmp_path, "maintenance-check", "--path", "src/generated/main.py").returncode == 1
    assert run_cli(tmp_path, "maintenance-check", "--path", "../outside.py").returncode == 1


@pytest.mark.parametrize("impact", ["business", "contract", "major"])
def test_substantial_impact_is_never_exempt(tmp_path, impact):
    initialize(tmp_path)
    assert run_cli(tmp_path, "maintenance-check", "--path", "src/main.py", "--impact", impact).returncode == 1


def test_mapped_contracts_remain_protected(tmp_path):
    config = initialize(tmp_path)
    config["paths"]["features"] = "spec/features"
    config["contracts"]["kinds"] = [{"id": "api", "format": "markdown", "files": ["spec/api/**/*.md"], "owner_rule_key": "owner_rules", "validators": []}]
    save(tmp_path, config)
    for path in ["spec/features/current.md", "spec/api/current.md", ".sdd/openspec/changes/item/tasks.md", ".sdd/config.yaml"]:
        assert run_cli(tmp_path, "maintenance-check", "--path", path).returncode == 1


@pytest.mark.skipif(os.name != "nt", reason="Windows filesystem case policy")
def test_windows_case_variation_cannot_exempt_config(tmp_path):
    initialize(tmp_path)
    assert run_cli(tmp_path, "maintenance-check", "--path", ".SDD/CONFIG.YAML").returncode == 1


def test_missing_explicit_config_cannot_fall_back(tmp_path):
    result = run_cli(tmp_path, "--config", str(tmp_path / "missing.yaml"), "maintenance-check", "--path", "src/main.py")
    assert result.returncode == 2


def test_missing_environment_config_cannot_fall_back(tmp_path, monkeypatch):
    monkeypatch.setenv("SDD_CONFIG", str(tmp_path / "missing.yaml"))
    result = run_cli(tmp_path, "maintenance-check", "--path", "src/main.py")
    assert result.returncode == 2
