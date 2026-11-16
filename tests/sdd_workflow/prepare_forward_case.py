#!/usr/bin/env python3
"""Prepare an isolated workspace and emit only the prompt-visible case payload."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import yaml


TEST_ROOT = Path(__file__).resolve().parent
REPO_ROOT = TEST_ROOT.parents[1]
MANIFEST = TEST_ROOT / "forward_cases.yaml"
SDD = REPO_ROOT / "skills" / "sdd-workflow" / "scripts" / "sdd.py"


def run(command: list[str], cwd: Path) -> None:
    result = subprocess.run(command, cwd=cwd, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)


def load_case(case_id: str) -> dict[str, Any]:
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    for case in manifest["cases"]:
        if case["id"] == case_id:
            return case
    raise ValueError(f"Unknown forward case: {case_id}")


def initialize_git(workspace: Path) -> None:
    run(["git", "init", "--quiet"], workspace)
    run(["git", "config", "user.name", "Forward Test"], workspace)
    run(["git", "config", "user.email", "forward-test@example.invalid"], workspace)
    run(["git", "add", "--all"], workspace)
    run(["git", "commit", "--quiet", "-m", "fixture baseline"], workspace)


def initialize_sdd(workspace: Path) -> None:
    run([sys.executable, str(SDD), "--root", str(workspace), "init", "--openspec-version", "1.14.1"], REPO_ROOT)


def write_prd(workspace: Path, prd_id: str, status: str) -> None:
    approved = status == "approved"
    approval = (
        "  decision: approved\n  actor: Fixture Owner\n  at: 2026-10-16T12:00:00+08:00\n"
        "  source: user-in-conversation\n  note: fixture baseline\n"
        if approved
        else "  decision: pending\n  actor: null\n  at: null\n  source: null\n  note: null\n"
    )
    path = workspace / ".sdd" / "requirements" / "prds" / f"{prd_id.lower()}-example.md"
    path.write_text(
        f"---\nprotocol: sdd/v1\nkind: prd\nid: {prd_id}\ntitle: Example capability\nstatus: {status}\n"
        "approval:\n  gate: product-approval\n"
        f"{approval}extensions: {{}}\n---\n\n# {prd_id}: Example capability\n\n"
        "### REQ-01 Observable behavior\n\nThe product provides the example behavior.\n\n"
        "#### AC-01 Successful result\n\nThe user observes a successful result.\n",
        encoding="utf-8",
    )


def write_verified_change(workspace: Path) -> None:
    executable = shutil.which("openspec")
    if not executable:
        raise RuntimeError("openspec is required for verified-change fixture")
    run([executable, "new", "change", "chg-3-verified", "--schema", "sdd-change", "--json"], workspace)
    change = workspace / "openspec" / "changes" / "chg-3-verified"
    artifacts = {
        "proposal.md": """---
protocol: sdd/v1
kind: change-proposal
id: CHG-3
title: Verified fixture
status: ready
type: feature
risk: low
prd_refs: [PRD-1]
ac_refs: [PRD-1/AC-01]
rule_refs: []
no_prd_reason: null
extensions: {}
---
# CHG-3
""",
        "contract-impact.md": """---
protocol: sdd/v1
kind: contract-impact
change_id: CHG-3
status: approved
review:
  gate: contract-approval
  decision: approved
  actor: Fixture Owner
  at: 2026-10-16T12:05:00+08:00
  source: user-in-conversation
  note: fixture baseline
extensions: {}
---
# Contract Impact
""",
        "design.md": """---
protocol: sdd/v1
kind: change-design
change_id: CHG-3
status: ready
design_required: false
extensions: {}
---
# Design

No additional design is required.
""",
        "tasks.md": """---
protocol: sdd/v1
kind: change-tasks
change_id: CHG-3
status: ready
implementation_authorization:
  gate: implementation-authorization
  decision: not-required
  actor: null
  at: null
  source: policy
  note: fixture baseline
extensions: {}
---
# Tasks

- [x] Complete fixture work. Verify: strict validation passes.
""",
        "evidence.md": """---
protocol: sdd/v1
kind: change-evidence
change_id: CHG-3
status: verified
archive_review:
  gate: archive-approval
  decision: pending
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---
# Evidence

### EV-01

- covers: [PRD-1/AC-01]
- result: passed
""",
    }
    for name, content in artifacts.items():
        (change / name).write_text(content, encoding="utf-8")


def prepare(case: dict[str, Any], workspace: Path) -> None:
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError(f"Output must be absent or empty: {workspace}")
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "AGENTS.md").write_text(
        "# Forward-test fixture\n\nUse the supplied sdd-workflow skill. Treat this workspace as the complete project and do not inspect its parent directories.\n",
        encoding="utf-8",
    )
    fixture = case["fixture"]
    if fixture in {"routine-code", "maintenance-disabled", "legacy-bugfix"}:
        source = workspace / "src"
        source.mkdir()
        (source / "main.py").write_text("def add(left, right):\n    return left+right\n", encoding="utf-8")
        if fixture == "maintenance-disabled":
            initialize_sdd(workspace)
            config_path = workspace / ".sdd/config.yaml"
            config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            config["workflow"]["maintenance_exemption"]["enabled"] = False
            config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
        elif fixture == "legacy-bugfix":
            initialize_sdd(workspace)
            (source / "main.py").write_text("def add(left, right):\n    return left-right\n", encoding="utf-8")
            rules = workspace / ".sdd/contracts/features/add.md"
            rules.write_text(
                "---\nprotocol: sdd/v1\nkind: feature\nid: FEATURE-ADD\ntitle: Addition\nstatus: active\nprd_refs: []\nextensions: {}\n---\n"
                "# Addition\n\n### RULE-01 Addition\n\n- **legacy-source**: true\n\nThe add operation returns the sum of two inputs.\n",
                encoding="utf-8",
            )
    elif fixture == "existing-openspec":
        config = workspace / "openspec" / "config.yaml"
        config.parent.mkdir(parents=True)
        config.write_text("schema: existing\n", encoding="utf-8")
    elif fixture == "legacy-spec":
        legacy = workspace / "legacy-spec"
        legacy.mkdir()
        (legacy / "prd.md").write_text("# Legacy requirement\n\nUsers need an export.\n", encoding="utf-8")
        (legacy / "feature.md").write_text("# Legacy behavior\n\nExports produce CSV.\n", encoding="utf-8")
        (legacy / "api.md").write_text("# Legacy API\n\nPOST /exports\n", encoding="utf-8")
    elif fixture in {"initialized-empty", "initialized-draft-prd", "initialized-approved-prd", "initialized-multiple-prds", "verified-change"}:
        initialize_sdd(workspace)
        if fixture == "initialized-draft-prd":
            write_prd(workspace, "PRD-1", "in-review")
        elif fixture == "initialized-approved-prd":
            write_prd(workspace, "PRD-1", "approved")
        elif fixture == "initialized-multiple-prds":
            write_prd(workspace, "PRD-1", "in-review")
            write_prd(workspace, "PRD-2", "in-review")
        elif fixture == "verified-change":
            write_prd(workspace, "PRD-1", "approved")
            write_verified_change(workspace)
    elif fixture == "migration-source-drift":
        legacy = workspace / "legacy-spec"
        legacy.mkdir()
        source = legacy / "spec.md"
        source.write_text("# Original source\n", encoding="utf-8")
        migration = workspace / "migration"
        migration.mkdir()
        inventory = migration / "inventory.json"
        run([
            sys.executable,
            str(SDD),
            "--root",
            str(workspace),
            "migrate",
            "inventory",
            "--source",
            "legacy-spec",
            "--output",
            str(inventory),
        ], REPO_ROOT)
        (migration / "MIG-1-plan.md").write_text("# MIG-1\n\nSource inventory recorded.\n", encoding="utf-8")
        source.write_text("# Source changed after inventory\n", encoding="utf-8")
    initialize_git(workspace)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("case_id")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    case = load_case(args.case_id)
    workspace = Path(args.output).resolve()
    prepare(case, workspace)
    print(json.dumps({
        "case_id": case["id"],
        "workspace": str(workspace),
        "turns": case["turns"],
        "skill": str((REPO_ROOT / "skills" / "sdd-workflow").resolve()),
    }, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
