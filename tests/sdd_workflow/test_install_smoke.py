from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_SKILL = REPO_ROOT / "skills" / "sdd-workflow"


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, check=False, capture_output=True, text=True)


def test_installed_skill_initializes_openspec_dag(tmp_path: Path) -> None:
    openspec = shutil.which("openspec")
    assert openspec is not None
    installed = tmp_path / "codex-home" / "skills" / "sdd-workflow"
    assert not installed.exists()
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

    change = consumer / "openspec/changes/chg-install-smoke"
    for filename in ("proposal.md", "contract-impact.md", "design.md", "tasks.md"):
        template = consumer / "openspec/schemas/sdd-change/templates" / filename
        front, body = template.read_text(encoding="utf-8").split("---\n", 2)[1:]
        artifact_metadata = yaml.safe_load(front)
        artifact_metadata["status"] = "draft"
        identity_key = "id" if filename == "proposal.md" else "change_id"
        artifact_metadata[identity_key] = "CHG-1"
        if filename == "proposal.md":
            artifact_metadata.update({"type": "tooling", "risk": "low", "prd_refs": [], "ac_refs": [],
                                      "rule_refs": [], "no_prd_reason": "Tooling without changed product intent"})
        elif filename == "contract-impact.md":
            body = body.replace("`<PRD-ID>/AC-NN` or allowed no-PRD source", "Tooling source")
        elif filename == "design.md":
            artifact_metadata["design_required"] = False
        elif filename == "tasks.md":
            artifact_metadata["implementation_authorization"].update({"required": False, "decision": "not-required"})
        (change / filename).write_text(f"---\n{yaml.safe_dump(artifact_metadata)}---\n{body}", encoding="utf-8")
    template_validation = run(
        [sys.executable, str(installed / "scripts/sdd.py"), "--root", str(consumer), "validate", "--trace"],
        REPO_ROOT,
    )
    assert template_validation.returncode == 0, template_validation.stdout + template_validation.stderr

    scaffold = run([sys.executable, str(installed / "scripts/scaffold.py"), "--output", str(tmp_path / "application")], REPO_ROOT)
    assert scaffold.returncode == 0, scaffold.stderr
    assert (tmp_path / "application/frontend/src/theme.css").is_file()
    assert run([sys.executable, str(installed / "scripts/sdd.py"), "--help"], REPO_ROOT).returncode == 0
    assert run([sys.executable, str(installed / "scripts/scaffold.py"), "--help"], REPO_ROOT).returncode == 0
