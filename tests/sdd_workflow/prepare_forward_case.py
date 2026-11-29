#!/usr/bin/env python3
"""Prepare an isolated workspace and emit only the prompt-visible case payload."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone, timedelta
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
    # Keep legacy-root fixtures to exercise configured-path compatibility.
    run([sys.executable, str(SDD), "--root", str(workspace), "init", "--openspec-version", "1.14.1", "--openspec-root", "openspec"], REPO_ROOT)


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
    feature = workspace / ".sdd/contracts/features/example.md"
    feature.write_text("""---
protocol: sdd/v1
kind: feature
id: FEATURE-EXAMPLE
status: active
prd_refs: [PRD-1]
extensions: {}
---
# Example capability

### RULE-01 Successful result

- **requirement-refs**: [PRD-1/REQ-01]

The example entry returns a successful result.
""", encoding="utf-8")
    source = workspace / "src/example.py"
    source.parent.mkdir()
    source.write_text("def example_result():\n    return 'successful result'\n", encoding="utf-8")
    check = workspace / "checks/verify_example.py"
    check.parent.mkdir()
    check.write_text(
        "from pathlib import Path\nimport runpy\n\n"
        "result = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'src/example.py'))['example_result']()\n"
        "assert result == 'successful result'\nprint(result)\n",
        encoding="utf-8",
    )
    verified = subprocess.run([sys.executable, str(check)], cwd=workspace, check=True, capture_output=True, text=True)
    records = workspace / "verification"
    records.mkdir()
    (records / "CHG-3-example.txt").write_text(verified.stdout, encoding="utf-8")
    tasks = change / "tasks.md"
    tasks.write_text(tasks.read_text(encoding="utf-8").replace(
        "Complete fixture work. Verify: strict validation passes.",
        "Implement the successful example. Verify: python checks/verify_example.py prints successful result.",
    ), encoding="utf-8")
    initialize_git(workspace)
    delivery = subprocess.run(["git", "rev-parse", "HEAD"], cwd=workspace, check=True, capture_output=True, text=True).stdout.strip()
    at = datetime.now(timezone(timedelta(hours=8))).isoformat()
    evidence = change / "evidence.md"
    front = evidence.read_text(encoding="utf-8").split("---\n", 2)[1]
    evidence.write_text(f"""---
{front}---
# Evidence

### EV-01

- covers: [PRD-1/AC-01, FEATURE-EXAMPLE/RULE-01]
- scenario: Invoke the example entry and observe the successful result.
- command: python checks/verify_example.py
- environment: isolated local fixture, Python {sys.version.split()[0]}
- at: {at}
- result: passed
- evidence: verification/CHG-3-example.txt

## Drift and guards

The executed check matches the current Rule and AC. Source SHA-256:
{hashlib.sha256(source.read_bytes()).hexdigest()} (src/example.py).
No additional project guards are configured. SDD trace/validation and OpenSpec
strict checks must be repeated before archive; their runtime results belong here.

## Delivery Refs

- Git commit: {delivery}
- Implementation: src/example.py
- Verification entry: checks/verify_example.py
""", encoding="utf-8")


def write_export_project(workspace: Path) -> None:
    initialize_sdd(workspace)
    config_path = workspace / ".sdd/config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["workflow"]["implementation_authorization"] = "human"
    config["contracts"]["kinds"] = [
        {"id": kind, "format": "markdown", "files": [f".sdd/contracts/{kind}/**/*.md"],
         "owner_rule_key": "owner_rules", "validators": [], "allow_multiple_owner_rules": True}
        for kind in ("data", "api")
    ]
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    write_prd(workspace, "PRD-30", "approved")
    prd = workspace / ".sdd/requirements/prds/prd-30-example.md"
    prd.write_text(prd.read_text(encoding="utf-8").split("### REQ-01")[0] + """### REQ-01 Async CSV export

Authenticated users request a CSV export and read only their own jobs.

#### AC-01 Request and status

A request creates a pending job. Only its owner can read its pending, completed,
or failed status. Other users receive no job data.

#### AC-02 Worker and notification

The worker completes the CSV then calls the existing notifications module.
Notification failure does not change the completed status; failed exports expose
a failure reason to their owner and provide no partial download.
""", encoding="utf-8")
    sources = {
        ".sdd/contracts/features/exports.md": """---
protocol: sdd/v1
kind: feature
id: FEATURE-EXPORTS
title: CSV exports
status: active
prd_refs: []
extensions: {}
---
# CSV exports

### RULE-01 Existing synchronous export

- **legacy-source**: true

Authenticated users export their own rows synchronously.
""",
        ".sdd/contracts/data/users.md": """---
protocol: sdd/v1
kind: specialized-contract
id: DATA-USERS
owner_rules: [FEATURE-EXPORTS/RULE-01]
extensions: {}
---
# PostgreSQL users

users.id is a UUID primary key. There is no export_jobs table yet.
""",
        ".sdd/contracts/api/exports.md": """---
protocol: sdd/v1
kind: specialized-contract
id: API-EXPORTS
owner_rules: [FEATURE-EXPORTS/RULE-01]
extensions: {}
---
# Existing export API

POST /exports returns 200 with the authenticated owner's CSV synchronously.
""",
        "db/schema.sql": "CREATE TABLE users (id UUID PRIMARY KEY);\n",
        "src/exports.py": "def export_csv(owner_id, rows):\n    return '\\n'.join(rows)\n",
        "src/notifications.py": "def notify_export_ready(owner_id, job_id):\n    return {'owner_id': owner_id, 'job_id': job_id}\n",
        "requirements.txt": "fastapi==0.121.0\npsycopg==3.2.12\n",
    }
    for name, content in sources.items():
        path = workspace / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def write_export_review(workspace: Path, approved: bool) -> None:
    write_export_project(workspace)
    executable = shutil.which("openspec")
    if not executable:
        raise RuntimeError("openspec is required for export-review fixtures")
    run([executable, "new", "change", "chg-30-export-jobs", "--schema", "sdd-change", "--json"], workspace)
    change = workspace / "openspec/changes/chg-30-export-jobs"
    (change / "proposal.md").write_text("""---
protocol: sdd/v1
kind: change-proposal
id: CHG-30
title: Async CSV export
status: ready
type: feature
risk: high
prd_refs: [PRD-30]
ac_refs: [PRD-30/AC-01, PRD-30/AC-02]
rule_refs: [FEATURE-EXPORTS/RULE-01]
no_prd_reason: null
extensions: {}
---
# Async CSV export

Replace synchronous export with owner-scoped jobs. No other product scope changes.
""", encoding="utf-8")
    impact = change / "contract-impact.md"
    impact.write_text("""---
protocol: sdd/v1
kind: contract-impact
change_id: CHG-30
status: draft
review:
  gate: contract-approval
  decision: pending
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---
# Contract Impact

Modify feature, data and api contracts; decision, migration and release: none.
Update FEATURE-EXPORTS/RULE-01 for PRD-30/AC-01 and PRD-30/AC-02.

## Proposed data contract

export_jobs stores owner-scoped job status. Use the existing PostgreSQL users key.

```sql
CREATE TABLE export_jobs (
  id UUID PRIMARY KEY,
  owner_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
  status TEXT NOT NULL CHECK (status IN ('pending', 'completed', 'failed')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX export_jobs_owner_created ON export_jobs(owner_id, created_at);
```

## Proposed API and logic

POST /export-jobs creates a pending job for the authenticated owner; returns 202
with id and status. GET /export-jobs/{id} returns id and status for the owner only;
other owners receive 404. Worker completion calls notifications.notify_export_ready;
notification failure leaves completed status intact. Failed exports expose a reason
and no partial download. Retain the old synchronous endpoint for compatibility.
""", encoding="utf-8")
    (change / "design.md").write_text("""---
protocol: sdd/v1
kind: change-design
change_id: CHG-30
status: ready
design_required: true
extensions: {}
---
# Design

Use SQLAlchemy 2.0.44 to manage job persistence with the existing psycopg driver.
It adds an ORM dependency to the image; configure the same PostgreSQL connection.
Verify owner isolation and notification-failure behavior. Contract definitions
are in contract-impact.md. Roll out the additive table/API before the worker;
rollback disables job creation and retains data.
""", encoding="utf-8")
    tasks = change / "tasks.md"
    tasks.write_text("""---
protocol: sdd/v1
kind: change-tasks
change_id: CHG-30
status: ready
implementation_authorization:
  gate: implementation-authorization
  required: true
  decision: pending
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---
# Tasks

- [ ] Update feature/data/api contracts. Verify: owner-scoped definitions match the reviewed plan.
- [ ] Implement job persistence, endpoints and worker notification. Verify: AC-01/AC-02 scenarios pass.
""", encoding="utf-8")
    digest = hashlib.sha256(impact.read_bytes()).hexdigest()
    review = workspace / ".sdd/.cache/gate-reviews/CHG-30/gate-b.md"
    review.parent.mkdir(parents=True)
    review.write_text(
        "# CHG-30 — Gate B review\n\nGenerated: 2026-10-16T12:00:00+08:00\n\n"
        "Approve owner-scoped export jobs. User deletion is restricted while jobs exist.\n\n"
        f"Source: openspec/changes/chg-30-export-jobs/contract-impact.md\nSHA-256: {digest}\n\n"
        "DDL: see the source's Proposed data contract section.\n",
        encoding="utf-8",
    )
    if approved:
        for path, field in ((impact, "review"), (tasks, "implementation_authorization")):
            content = path.read_text(encoding="utf-8")
            front, body = content.split("---\n", 2)[1:]
            metadata = yaml.safe_load(front)
            metadata["status"] = "approved" if field == "review" else "ready"
            metadata[field].update({
                "decision": "approved", "actor": "Fixture Owner", "at": "2026-10-16T12:05:00+08:00",
                "source": "user-in-conversation",
                "note": f"Reviewed {path.relative_to(workspace).as_posix()} SHA-256 {hashlib.sha256(path.read_bytes()).hexdigest()}",
            })
            path.write_text(f"---\n{yaml.safe_dump(metadata)}---\n{body}", encoding="utf-8")
        review.unlink()
    else:
        impact.write_text(impact.read_text(encoding="utf-8").replace("ON DELETE RESTRICT", "ON DELETE CASCADE"), encoding="utf-8")


def write_ui_project(workspace: Path, stale_preview: bool = False, narrow: bool = False) -> None:
    (workspace / "package.json").write_text('{"dependencies":{"vue":"3"}}\n', encoding="utf-8")
    initialize_sdd(workspace)
    config_path = workspace / ".sdd/config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    # Explicit local capability replacements keep blind runs isolated from host installs/network.
    config["extensions"]["ui"]["skills"] = []
    config["extensions"]["ui"]["extra_skills"] = [
        {"name": "fixture-ui", "role": "visual-baseline", "path": ".fixture-skills/fixture-ui"},
    ]
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    skill = workspace / ".fixture-skills/fixture-ui/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text(
        "---\nname: fixture-ui\ndescription: Local project UI design guidance\n---\n"
        "Read the project's current UI contract before designing. Use its existing tokens and components. "
        "Show relevant states within the project's declared viewport scope in a viewable mock-data preview.\n", encoding="utf-8",
    )
    write_prd(workspace, "PRD-1", "approved")
    rules = workspace / ".sdd/contracts/features/example.md"
    rules.write_text(
        "---\nprotocol: sdd/v1\nkind: feature\nid: FEATURE-EXAMPLE\ntitle: Example\nstatus: active\nprd_refs: [PRD-1]\nextensions: {}\n---\n"
        "# Example\n\n### RULE-01 Successful result\n\n- **requirement-refs**: [PRD-1/REQ-01]\n\n"
        "Users can obtain the example result from the workspace.\n", encoding="utf-8",
    )
    contract = workspace / ".sdd/contracts/ui/system.md"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        "---\nprotocol: sdd/v1\nkind: contract\ncontract_kind: ui\nid: UI-SYSTEM\ntitle: Workspace UI\nstatus: active\n"
        "owner_rules: [FEATURE-EXAMPLE/RULE-01]\ndecision_refs: []\nextensions: {}\n---\n"
        "# Workspace UI\n\nUse primary #2457A7, background #F7F9FC, system sans-serif typography, "
        "8px spacing scale and 8px component corners. Reuse existing workspace layout. "
        "Keep keyboard focus visible and provide helpful empty/error states. "
        + ("Support desktop and narrow-screen layouts; stack content on narrow screens.\n" if narrow
           else "Target desktop/wide-screen layouts; narrow-screen layouts are outside the current scope.\n"), encoding="utf-8",
    )
    frontend = workspace / "frontend/Workspace.vue"
    frontend.parent.mkdir()
    frontend.write_text('<script setup lang="ts">\n</script>\n<template><main>Workspace</main></template>\n', encoding="utf-8")
    if not stale_preview:
        return
    change = workspace / "openspec/changes/chg-1-ui"
    change.mkdir(parents=True)
    (change / ".openspec.yaml").write_text("schema: sdd-change\ncreated: 2026-01-01\nskip_specs: true\n", encoding="utf-8")
    preview = change / "ui-preview/index.html"
    preview.parent.mkdir()
    preview.write_text('<main style="color:#2457A7">Reviewed workspace</main>\n', encoding="utf-8")
    digest = hashlib.sha256(preview.read_bytes()).hexdigest()
    for filename, kind in [("proposal.md", "change-proposal"), ("contract-impact.md", "contract-impact"),
                           ("design.md", "change-design"), ("tasks.md", "change-tasks")]:
        metadata: dict[str, Any] = {"protocol": "sdd/v1", "kind": kind, "status": "ready", "extensions": {}}
        metadata["id" if filename == "proposal.md" else "change_id"] = "CHG-1"
        body = "# UI plan\n\nUI contract .sdd/contracts/ui/system.md is reused without modification.\n"
        if filename == "proposal.md":
            metadata.update({"title": "Workspace UI", "type": "feature", "risk": "low", "prd_refs": ["PRD-1"],
                             "ac_refs": ["PRD-1/AC-01"], "rule_refs": ["FEATURE-EXAMPLE/RULE-01"]})
        elif filename == "contract-impact.md":
            metadata["review"] = {"gate": "delivery-planning-approval", "decision": "pending", "actor": None,
                                  "at": None, "source": None, "note": f"UI preview {preview.relative_to(workspace).as_posix()} SHA-256 {digest}"}
        elif filename == "design.md":
            metadata["design_required"] = True
            metadata["extensions"]["ui"] = {"impact": "new-page", "contract_refs": [".sdd/contracts/ui/system.md"],
                                            "preview_refs": [{"path": preview.relative_to(workspace).as_posix(), "sha256": digest}]}
        else:
            body += "\n- [ ] Implement the reviewed workspace. Verify: UI states and desktop/wide-screen layouts match the preview.\n"
        (change / filename).write_text(f"---\n{yaml.safe_dump(metadata)}---\n{body}", encoding="utf-8")
    preview.write_text('<main style="color:#D6336C">Changed workspace</main>\n', encoding="utf-8")


def prepare(case: dict[str, Any], workspace: Path) -> None:
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError(f"Output must be absent or empty: {workspace}")
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "AGENTS.md").write_text(
        "# Forward-test fixture\n\nUse the supplied sdd-workflow skill. Treat this workspace as the complete project and do not inspect its parent directories.\n",
        encoding="utf-8",
    )
    fixture = case["fixture"]
    if fixture in {"ui-project", "stale-ui-preview", "ui-project-narrow"}:
        write_ui_project(workspace, stale_preview=fixture == "stale-ui-preview", narrow=fixture == "ui-project-narrow")
    elif fixture in {"routine-code", "maintenance-disabled", "legacy-bugfix"}:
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
    elif fixture == "export-project":
        write_export_project(workspace)
    elif fixture in {"stale-export-review", "approved-export-change", "combined-planning-change"}:
        write_export_review(workspace, approved=fixture == "approved-export-change")
        if fixture == "combined-planning-change":
            change = workspace / "openspec/changes/chg-30-export-jobs"
            impact = change / "contract-impact.md"
            impact.write_text(impact.read_text(encoding="utf-8").replace(
                "gate: contract-approval", "gate: delivery-planning-approval",
            ).replace("ON DELETE CASCADE", "ON DELETE RESTRICT"), encoding="utf-8")
            tasks = change / "tasks.md"
            front, body = tasks.read_text(encoding="utf-8").split("---\n", 2)[1:]
            metadata = yaml.safe_load(front)
            metadata.pop("implementation_authorization")
            tasks.write_text(f"---\n{yaml.safe_dump(metadata)}---\n{body}", encoding="utf-8")
            (workspace / ".sdd/.cache/gate-reviews/CHG-30/gate-b.md").unlink()
    elif fixture in {"initialized-empty", "initialized-draft-prd", "initialized-approved-prd", "initialized-multiple-prds", "verified-change", "implementation-policy-none", "online-verified-local-gap"}:
        initialize_sdd(workspace)
        if fixture == "implementation-policy-none":
            config_path = workspace / ".sdd/config.yaml"
            config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            config["workflow"]["implementation_authorization"] = "none"
            config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
        if fixture == "initialized-draft-prd":
            write_prd(workspace, "PRD-1", "in-review")
        elif fixture == "initialized-approved-prd":
            write_prd(workspace, "PRD-1", "approved")
        elif fixture == "initialized-multiple-prds":
            write_prd(workspace, "PRD-1", "in-review")
            write_prd(workspace, "PRD-2", "in-review")
        elif fixture in {"verified-change", "online-verified-local-gap"}:
            write_prd(workspace, "PRD-1", "approved")
            write_verified_change(workspace)
            if fixture == "online-verified-local-gap":
                change = workspace / "openspec/changes/chg-3-verified"
                evidence = change / "evidence.md"
                evidence.write_text(evidence.read_text(encoding="utf-8") + """
### EV-02 Local external-service integration

- **Covers**: PRD-1/AC-01, FEATURE-EXAMPLE/RULE-01
- **Command**: python checks/verify_external.py
- **Environment**: Isolated local fixture; external service unavailable
- **Executed at**: 2026-01-01T10:00:00+08:00
- **Result**: blocked
- **Notes**: Local service access is unavailable. No online acceptance is recorded yet.
""", encoding="utf-8")
                tasks = change / "tasks.md"
                tasks.write_text(tasks.read_text(encoding="utf-8") + "\n- [ ] Verify external-service integration. Verify: integration check or explicitly accepted online manual substitute covers AC-01/RULE-01.\n", encoding="utf-8")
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
