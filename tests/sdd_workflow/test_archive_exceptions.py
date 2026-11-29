from __future__ import annotations

import json

import pytest
import yaml

from test_cli_e2e import run_cli


@pytest.fixture
def evidence_project(tmp_path):
    initialized = run_cli(tmp_path, "init", "--openspec-version", "1.14.1")
    assert initialized.returncode == 0, initialized.stderr
    path = tmp_path / ".sdd/openspec/changes/chg-1-example/evidence.md"
    path.parent.mkdir()
    metadata = {
        "protocol": "sdd/v1", "kind": "change-evidence", "change_id": "CHG-1",
        "status": "verified", "summary": {"passed": 1, "failed": 1, "blocked": 0},
        "archive_review": {
            "gate": "archive-approval", "decision": "approved", "actor": "Reviewer",
            "at": "2026-01-01T12:00:00+08:00", "source": "explicit-user-approval",
            "accepted_exceptions": [{
                "local_evidence": "EV-01", "online_evidence": "EV-02",
                "reason": "Local service unavailable; deployed behavior manually accepted", "owner": "Reviewer",
            }],
        },
    }
    body = """# Evidence

### EV-01 Local integration
- **Covers**: feature/RULE-01
- **Result**: failed
- **Notes**: Local external service unavailable.

### EV-02 Online manual acceptance
- **Covers**: feature/RULE-01
- **Procedure**: Open the deployed feature and run the normal and error scenarios.
- **Observed result**: Both scenarios match the rule.
- **Actor**: Reviewer
- **Executed at**: 2026-01-01T11:00:00+08:00
- **Environment**: Production, release v1
- **Result**: passed
"""
    return tmp_path, path, metadata, body


def validate_fixture(project, metadata, body):
    root, path, _, _ = project
    path.write_text(f"---\n{yaml.safe_dump(metadata)}---\n{body}", encoding="utf-8")
    result = run_cli(root, "validate", "--trace")
    return result, {item["code"] for item in json.loads(result.stdout)["findings"]}


def test_online_manual_acceptance_can_resolve_failed_local_check(evidence_project):
    _, path, metadata, body = evidence_project
    result, codes = validate_fixture(evidence_project, metadata, body)
    assert result.returncode == 0, codes
    saved = path.read_text(encoding="utf-8")
    assert "failed: 1" in saved and "**Result**: failed" in saved


@pytest.mark.parametrize("gap", ["pending", "blocked"])
def test_unexecuted_local_check_can_use_explicit_online_acceptance(evidence_project, gap):
    _, _, metadata, body = evidence_project
    result, codes = validate_fixture(evidence_project, metadata, body.replace("**Result**: failed", f"**Result**: {gap}"))
    assert result.returncode == 0, codes


@pytest.mark.parametrize("missing", ["exceptions", "actor", "source", "online", "manual-details", "reason"])
def test_archive_rejects_unaccepted_or_unsupported_local_gap(evidence_project, missing):
    _, _, metadata, body = evidence_project
    review = metadata["archive_review"]
    if missing == "exceptions":
        review["accepted_exceptions"] = []
    elif missing in {"actor", "source"}:
        review[missing] = None
    elif missing == "online":
        body = body.replace("**Result**: passed", "**Result**: blocked")
    elif missing == "manual-details":
        body = body.replace("- **Actor**: Reviewer\n", "")
    else:
        review["accepted_exceptions"][0].pop("reason")
    result, codes = validate_fixture(evidence_project, metadata, body)
    assert result.returncode == 1
    assert any(code.startswith("ARCHIVE_") for code in codes)


def test_exception_does_not_waive_protocol_validation(evidence_project):
    _, _, metadata, body = evidence_project
    metadata["protocol"] = "invalid"
    result, codes = validate_fixture(evidence_project, metadata, body)
    assert result.returncode == 1 and "PROTOCOL_INVALID" in codes
