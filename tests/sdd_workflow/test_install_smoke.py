from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_SKILL = REPO_ROOT / "skills" / "sdd-workflow"


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, check=False, capture_output=True, text=True)


def test_installed_skill_initializes_openspec_dag(tmp_path: Path) -> None:
    openspec = shutil.which("openspec")
    assert openspec is not None
    installed = tmp_path / "codex-home" / "skills" / "sdd-workflow"
    shutil.copytree(SOURCE_SKILL, installed)
    consumer = tmp_path / "consumer"
    consumer.mkdir()

    initialized = run(
        [
            sys.executable,
            str(installed / "scripts" / "sdd.py"),
            "--root",
            str(consumer),
            "init",
            "--openspec-version",
            "1.14.1",
        ],
        REPO_ROOT,
    )
    assert initialized.returncode == 0, initialized.stderr

    validated = run(
        [
            sys.executable,
            str(installed / "scripts" / "sdd.py"),
            "--root",
            str(consumer),
            "validate",
            "--trace",
        ],
        REPO_ROOT,
    )
    assert validated.returncode == 0, validated.stdout

    schema = run([openspec, "schema", "validate", "sdd-change"], consumer)
    assert schema.returncode == 0, schema.stderr
    created = run(
        [openspec, "new", "change", "chg-install-smoke", "--schema", "sdd-change", "--json"],
        consumer,
    )
    assert created.returncode == 0, created.stderr
    status = run([openspec, "status", "--change", "chg-install-smoke", "--json"], consumer)
    assert status.returncode == 0, status.stderr

    artifacts = [item["id"] for item in json.loads(status.stdout)["artifacts"]]
    assert artifacts == ["proposal", "contract-impact", "design", "tasks", "evidence"]
    metadata = consumer / "openspec" / "changes" / "chg-install-smoke" / ".openspec.yaml"
    assert "skip_specs: true" in metadata.read_text(encoding="utf-8")
    specs = consumer / "openspec" / "specs"
    assert not specs.exists() or not any(specs.rglob("*"))
