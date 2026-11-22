from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import yaml
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills/sdd-workflow/scripts"
sys.path.insert(0, str(SCRIPTS))

spec = importlib.util.spec_from_file_location("sdd_pstack_hooks", SCRIPTS / "sdd.py")
sdd = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = sdd
spec.loader.exec_module(sdd)


def codes(body: str) -> set[str]:
    return {item.code for item in sdd.validate_parallel_groups(body, "tasks.md")}


def section(body: str) -> str:
    return f"## 1. Stable Contracts\n\n- [ ] 1.1 Update contracts Verify: contract check\n\n{body}\n"


def test_unmarked_tasks_and_template_comments_stay_sequential() -> None:
    template = (ROOT / "skills/sdd-workflow/assets/templates/tasks.md").read_text(encoding="utf-8")
    assert codes(template) == set()
    assert codes(section("## 2. Implementation Groups\n\n- [ ] 2.1 Ship export Verify: pytest tests/export")) == set()


def test_disjoint_section_two_groups_are_accepted() -> None:
    body = section(
        """## 2. Implementation Groups

### Group 2.A: Export
- Parallel: independent
- Files: `src/export/**`, `tests/export/**`
- [ ] 2.A.1 Export rows Verify: pytest tests/export

### Group 2.B: Billing
- Parallel: independent
- Files: src/billing/**, tests/billing/**
- [ ] 2.B.1 Bill rows Verify: pytest tests/billing
"""
    )
    assert codes(body) == set()


def test_overlapping_parallel_files_are_rejected() -> None:
    body = section(
        """## 2. Implementation Groups

### Group 2.A: Export
- Parallel: independent
- Files: `src/**`, `package-lock.json`

### Group 2.B: API
- Parallel: independent
- Files: `src/api/**`, `package-lock.json`
"""
    )
    findings = sdd.validate_parallel_groups(body, "tasks.md")
    assert {item.code for item in findings} == {"TASK_PARALLEL_OVERLAP"}
    assert any("package-lock.json" in (item.reference or "") for item in findings)
    assert any("src/**" in (item.reference or "") and "src/api/**" in (item.reference or "") for item in findings)


def test_parallel_marker_outside_section_two_or_without_files_is_rejected() -> None:
    stable = """## 1. Stable Contracts

### Group 1.A: Contracts
- Parallel: independent
- Files: `contracts/**`
"""
    assert "TASK_PARALLEL_FORBIDDEN" in codes(stable)
    missing_files = section(
        """## 2. Implementation Groups

### Group 2.A: Export
- Parallel: independent
- [ ] 2.A.1 Export rows Verify: pytest tests/export
"""
    )
    assert codes(missing_files) == {"TASK_PARALLEL_MALFORMED"}
    files_only = section(
        """## 2. Implementation Groups

### Group 2.A: Export
- Files: `src/export/**`
"""
    )
    assert codes(files_only) == {"TASK_PARALLEL_MALFORMED"}
    escaped = section(
        """## 2. Implementation Groups

### Group 2.A: Export
- Parallel: independent
- Files: `../secrets/**`
"""
    )
    assert codes(escaped) == {"TASK_PARALLEL_MALFORMED"}


def test_extension_suffixes_do_not_count_as_overlap() -> None:
    body = section(
        """## 2. Implementation Groups

### Group 2.A: Python
- Parallel: independent
- Files: `src/*.py`

### Group 2.B: Markdown
- Parallel: independent
- Files: `src/*.md`
"""
    )
    assert codes(body) == set()


def test_verification_extension_is_optional_and_shaped() -> None:
    schema = json.loads((ROOT / "skills/sdd-workflow/assets/schemas/config.schema.json").read_text(encoding="utf-8"))
    config = yaml.safe_load((ROOT / "skills/sdd-workflow/assets/default-config.yaml").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    assert config["extensions"] == {}
    assert not list(validator.iter_errors(config))
    config["extensions"]["custom"] = {"kept": True}
    assert not list(validator.iter_errors(config))
    config["extensions"]["verification"] = {
        "agent_skills": [{"name": "verify-app", "path": ".cursor/skills/verify-app/SKILL.md", "covers": ["ui"]}]
    }
    assert not list(validator.iter_errors(config))
    config["extensions"]["verification"] = {"agent_skills": [{"name": "verify-app"}]}
    assert list(validator.iter_errors(config))


def test_load_project_accepts_verification_skills_without_changing_defaults(tmp_path: Path) -> None:
    source = yaml.safe_load((ROOT / "skills/sdd-workflow/assets/default-config.yaml").read_text(encoding="utf-8"))
    source["openspec"]["version"] = "1.14.1"
    config_path = tmp_path / ".sdd" / "config.yaml"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(yaml.safe_dump(source, sort_keys=False), encoding="utf-8")
    _, _, loaded = sdd.load_project(tmp_path)
    assert "verification" not in loaded["extensions"]

    source["extensions"]["verification"] = {
        "agent_skills": [{"name": "verify-app", "path": ".codex/skills/verify-app/SKILL.md"}]
    }
    config_path.write_text(yaml.safe_dump(source, sort_keys=False), encoding="utf-8")
    _, _, loaded = sdd.load_project(tmp_path)
    assert loaded["extensions"]["verification"]["agent_skills"][0]["name"] == "verify-app"

    source["extensions"]["verification"]["agent_skills"][0].pop("path")
    config_path.write_text(yaml.safe_dump(source, sort_keys=False), encoding="utf-8")
    try:
        sdd.load_project(tmp_path)
    except sdd.SddError as exc:
        assert str(exc).startswith("CONFIG_SCHEMA:")
    else:
        raise AssertionError("malformed verification skill was accepted")


def test_parallel_groups_do_not_change_trace_validation_for_ordinary_or_disjoint_tasks(tmp_path: Path) -> None:
    initialized = subprocess.run(
        [sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "init", "--openspec-version", "1.14.1", "--ui-stack", "none"],
        check=False, capture_output=True, text=True,
    )
    assert initialized.returncode == 0, initialized.stderr
    change = tmp_path / ".sdd/openspec/changes/chg-parallel"
    change.mkdir(parents=True)
    tasks = change / "tasks.md"
    tasks.write_text(
        "---\nprotocol: sdd/v1\nkind: change-tasks\nchange_id: CHG-1\nstatus: draft\nextensions: {}\n---\n"
        "## 1. Stable Contracts\n\n- [ ] 1.1 Contracts Verify: review contracts\n\n"
        "## 2. Implementation Groups\n\n- [ ] 2.1 One behavior Verify: pytest tests/one\n",
        encoding="utf-8",
    )
    ordinary = subprocess.run(
        [sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "validate", "--trace"],
        check=False, capture_output=True, text=True,
    )
    assert ordinary.returncode == 0, ordinary.stdout + ordinary.stderr
    tasks.write_text(
        tasks.read_text(encoding="utf-8")
        + "\n### Group 2.A: Export\n- Parallel: independent\n- Files: `src/export/**`\n"
        + "- [ ] 2.A.1 Export Verify: pytest tests/export\n\n"
        + "### Group 2.B: Billing\n- Parallel: independent\n- Files: `src/billing/**`\n"
        + "- [ ] 2.B.1 Billing Verify: pytest tests/billing\n",
        encoding="utf-8",
    )
    disjoint = subprocess.run(
        [sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "validate", "--trace"],
        check=False, capture_output=True, text=True,
    )
    assert disjoint.returncode == 0, disjoint.stdout + disjoint.stderr
    tasks.write_text(
        tasks.read_text(encoding="utf-8").replace("`src/billing/**`", "`src/export/api/**`"),
        encoding="utf-8",
    )
    overlap = subprocess.run(
        [sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "validate", "--trace"],
        check=False, capture_output=True, text=True,
    )
    assert overlap.returncode == 1
    assert any(item["code"] == "TASK_PARALLEL_OVERLAP" for item in json.loads(overlap.stdout)["findings"])


def test_sdd_pstack_skill_is_invocable_and_examples_match_the_protocol() -> None:
    text = (ROOT / "skills/sdd-pstack/SKILL.md").read_text(encoding="utf-8")
    metadata = yaml.safe_load(text.split("---", 2)[1])
    assert metadata["name"] == "sdd-pstack"
    assert isinstance(metadata["description"], str) and len(metadata["description"]) <= 1024
    assert metadata.get("disable-model-invocation") is not True
    assert "sdd-workflow" in text
    assert "TASK_PARALLEL_OVERLAP" in text
    assert "extensions.verification.agent_skills" in text or "agent_skills" in text
    assert "--skills-root" not in text
    schema = yaml.safe_load((ROOT / "skills/sdd-workflow/assets/openspec/schemas/sdd-change/schema.yaml").read_text(encoding="utf-8"))
    instructions = "\n".join(item["instruction"] for item in schema["artifacts"]) + schema["apply"]["instruction"]
    assert "Parallel: independent" in instructions
    assert "adds no Gate" in (ROOT / "skills/sdd-workflow/SKILL.md").read_text(encoding="utf-8")
