from __future__ import annotations

import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import zipfile

import pytest
import yaml
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills/sdd-workflow/scripts"
sys.path.insert(0, str(SCRIPTS))
import ui  # noqa: E402

spec = importlib.util.spec_from_file_location("sdd_ui_test", SCRIPTS / "sdd.py")
sdd = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = sdd
spec.loader.exec_module(sdd)


def config_for(stack="vue"):
    config = yaml.safe_load((ROOT / "skills/sdd-workflow/assets/default-config.yaml").read_text(encoding="utf-8"))
    config["extensions"]["ui"] = ui.make_profile(stack)
    config["contracts"]["kinds"] = [{"id": "ui", "format": "markdown", "files": ["spec/ui/**/*.md"],
                                      "owner_rule_key": "owner_rules", "validators": []}]
    return config


def write_skill(path, name, required=("SKILL.md",)):
    path.mkdir(parents=True)
    for item in required:
        file = path / item
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f"---\nname: {name}\ndescription: Fixture skill\n---\nInstructions\n" if item == "SKILL.md" else "fixture", encoding="utf-8")


@pytest.mark.parametrize("deps,expected", [({}, "none"), ({"vue": "3"}, "vue"), ({"nuxt": "4"}, "vue"),
                                            ({"react": "19"}, "react"), ({"next": "16"}, "react"), ({"svelte": "5"}, "design")])
def test_stack_detection_and_conditional_dependencies(tmp_path, deps, expected):
    frontend = tmp_path / "frontend"
    frontend.mkdir()
    (frontend / "package.json").write_text(json.dumps({"dependencies": deps}), encoding="utf-8")
    assert ui.detect_stack(tmp_path) == expected
    profile = ui.make_profile(expected)
    assert ("vue-best-practices" in profile["skills"]) == (expected == "vue")
    assert ("vercel-react-best-practices" in profile["skills"]) == (expected == "react")
    assert bool(profile["skills"]) == (expected != "none")


def test_mixed_stack_requires_explicit_selection_and_ignores_dependencies(tmp_path):
    (tmp_path / "package.json").write_text('{"dependencies":{"vue":"3","react":"19"}}', encoding="utf-8")
    with pytest.raises(ValueError, match="UI_STACK_AMBIGUOUS"):
        ui.detect_stack(tmp_path)
    (tmp_path / "package.json").unlink()
    modules = tmp_path / "node_modules/fixture"
    modules.mkdir(parents=True)
    (modules / "package.json").write_text('{"dependencies":{"react":"19"}}', encoding="utf-8")
    assert ui.detect_stack(tmp_path) == "none"
    (tmp_path / "index.html").write_text("<main>Design</main>", encoding="utf-8")
    assert ui.detect_stack(tmp_path) == "design"


def test_check_is_read_only_and_reports_missing_extras(tmp_path):
    roots = [tmp_path / "host"]
    profile = ui.make_profile("none")
    assert ui.check_dependencies(profile, roots, tmp_path) == []
    assert not roots[0].exists()
    profile = ui.make_profile("design")
    write_skill(roots[0] / "frontend-design", "frontend-design")
    profile["extra_skills"] = [{"name": "custom-motion", "role": "review", "path": "extra/custom-motion"}]
    report = ui.check_dependencies(profile, roots, tmp_path)
    assert [item["state"] for item in report] == ["missing", "available", "missing"]
    assert "unverified-existing" in report[1]["source"]
    assert not (tmp_path / "extra").exists()


def test_explicit_skill_roots_isolate_host_discovery(tmp_path):
    selected = tmp_path / "isolated"
    assert ui.skill_roots([str(selected)]) == [selected]
    assert not selected.exists()


def test_skills_root_before_check_replaces_host_defaults(tmp_path, monkeypatch):
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex-home"))
    write_skill(tmp_path / "codex-home" / "skills" / "frontend-design", "frontend-design")
    chosen = tmp_path / "cursor-skills"
    write_skill(chosen / "frontend-design", "frontend-design")
    other = tmp_path / "other-skills"
    other.mkdir()
    repo = tmp_path / "repo"
    repo.mkdir()
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "ui.py"), "--root", str(repo), "--ui-stack", "design",
         "--skills-root", str(chosen), "--skills-root", str(other), "check"],
        check=False, capture_output=True, text=True,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    frontend = next(item for item in json.loads(result.stdout)["dependencies"] if item["name"] == "frontend-design")
    assert frontend["state"] == "available"
    assert frontend["path"] == str((chosen / "frontend-design").resolve())
    rejected = subprocess.run(
        [sys.executable, str(SCRIPTS / "ui.py"), "--root", str(repo), "--ui-stack", "none", "check",
         "--skills-root", str(chosen)],
        check=False, capture_output=True, text=True,
    )
    assert rejected.returncode == 2
    assert "unrecognized arguments" in rejected.stderr


def test_incomplete_and_wrong_name_installations_are_not_available(tmp_path):
    path = tmp_path / "ui-ux-pro-max"
    write_skill(path, "ui-ux-pro-max")
    assert ui.inspect_skill("ui-ux-pro-max", path, ui.REGISTRY["ui-ux-pro-max"]["required_files"])["state"] == "invalid"
    path = tmp_path / "frontend-design"
    write_skill(path, "other-design")
    assert ui.inspect_skill("frontend-design", path, ["SKILL.md"])["state"] == "invalid"


def make_archive(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("source-main/", "")
        for path, data in entries:
            info = zipfile.ZipInfo(path)
            info.filename = path
            archive.writestr(info, data)
    return buffer.getvalue()


def test_install_records_commit_and_content_preserves_existing(tmp_path, monkeypatch):
    data = make_archive([("source-main/skills/frontend-design/SKILL.md", "---\nname: frontend-design\ndescription: Design\n---\nUse the brief."),
                         ("source-main/other/secret.txt", "unrelated")])
    monkeypatch.setattr(ui, "resolve_commit", lambda repo, ref: "a" * 40)
    monkeypatch.setattr(ui.urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(data))
    result = ui.install_skill("frontend-design", tmp_path)
    assert result["state"] == "available"
    assert result["source"]["commit"] == "a" * 40
    assert result["source"]["repo"] == "anthropics/skills"
    assert not (tmp_path / "frontend-design/other").exists()
    before = (tmp_path / "frontend-design/SKILL.md").read_bytes()
    with pytest.raises(ValueError, match="UI_INSTALL_EXISTS"):
        ui.install_skill("frontend-design", tmp_path)
    assert (tmp_path / "frontend-design/SKILL.md").read_bytes() == before
    (tmp_path / "frontend-design/SKILL.md").write_text("modified", encoding="utf-8")
    assert ui.inspect_skill("frontend-design", tmp_path / "frontend-design", ["SKILL.md"])["state"] == "invalid"


def test_modified_source_receipt_or_content_is_not_adopted(tmp_path, monkeypatch):
    data = make_archive([("source-main/skills/frontend-design/SKILL.md", "---\nname: frontend-design\ndescription: Design\n---\nUse the brief.")])
    monkeypatch.setattr(ui, "resolve_commit", lambda repo, ref: "a" * 40)
    monkeypatch.setattr(ui.urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(data))
    ui.install_skill("frontend-design", tmp_path)
    receipt_path = tmp_path / "frontend-design/.sdd-source.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    receipt["repo"] = "other/provider"
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    assert ui.inspect_skill("frontend-design", tmp_path / "frontend-design", ["SKILL.md"])["state"] == "invalid"


@pytest.mark.parametrize("bad_path", ["../outside", "/outside", "nested/../../outside", "C:/outside", "nested\\outside"])
def test_archive_path_escape_is_rejected(tmp_path, bad_path):
    data = make_archive([("source-main/skills/design/" + bad_path, "content")])
    with pytest.raises(ValueError, match="UI_ARCHIVE_PATH"):
        ui.copy_archive(data, "skills/design", tmp_path / "stage")
    assert not (tmp_path.parent / "outside").exists()


def test_archive_links_and_invalid_install_leave_no_skill(tmp_path, monkeypatch):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("source-main/", "")
        link = zipfile.ZipInfo("source-main/skills/design/link")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        archive.writestr(link, "../../outside")
    with pytest.raises(ValueError, match="UI_ARCHIVE_LINK"):
        ui.copy_archive(buffer.getvalue(), "skills/design", tmp_path / "stage")
    monkeypatch.setattr(ui, "resolve_commit", lambda repo, ref: "b" * 40)
    monkeypatch.setattr(ui.urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(make_archive([])))
    with pytest.raises(ValueError, match="UI_INSTALL_INVALID"):
        ui.install_skill("frontend-design", tmp_path / "host")
    assert not (tmp_path / "host/frontend-design").exists()
    assert not list((tmp_path / "host").iterdir())


def design(root, plan):
    path = root / ".sdd/openspec/changes/example/design.md"
    return sdd.Artifact(path, {"kind": "change-design", "extensions": {"ui": plan}}, "Design")


@pytest.mark.parametrize("impact", ["new-page", "interaction", "shared"])
def test_ui_plan_requires_viewable_previews_and_contract_mapping(tmp_path, impact):
    config = config_for()
    plan = {"impact": impact, "contract_refs": ["spec/ui/system.md"], "preview_refs": []}
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan))} == {"UI_PREVIEW_MISSING"}
    preview = tmp_path / "preview.html"
    preview.write_text("<main>Reviewed</main>", encoding="utf-8")
    plan["preview_refs"] = [{"path": "preview.html", "sha256": hashlib.sha256(preview.read_bytes()).hexdigest()}]
    assert sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan)) == []
    preview.write_text("<main>Changed</main>", encoding="utf-8")
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan))} == {"UI_PREVIEW_CHANGED"}
    preview.unlink()
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan))} == {"UI_PREVIEW_MISSING"}


def test_backend_and_local_ui_scope_do_not_require_full_prototypes(tmp_path):
    config = config_for()
    assert sdd.validate_ui_design(tmp_path, config, design(tmp_path, {"impact": "none", "reason": "Only worker logging changes"})) == []
    assert sdd.validate_ui_design(tmp_path, config, design(tmp_path, {"impact": "local", "contract_refs": ["spec/ui/system.md"]})) == []
    assert sdd.validate_ui_design(tmp_path, config_for("none"), design(tmp_path, {})) == []
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, {"impact": "none"}))} == {"UI_NONE_REASON_MISSING"}
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, {}))} == {"UI_PLAN_MISSING"}


def test_supporting_css_alone_is_not_a_viewable_ui_proposal(tmp_path):
    file = tmp_path / "preview.css"
    file.write_text("body { color: blue; }", encoding="utf-8")
    plan = {"impact": "new-page", "contract_refs": ["spec/ui/system.md"],
            "preview_refs": [{"path": "preview.css", "sha256": hashlib.sha256(file.read_bytes()).hexdigest()}]}
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config_for(), design(tmp_path, plan))} == {"UI_PREVIEW_NOT_VIEWABLE"}


def test_preview_and_contract_paths_cannot_escape_or_become_second_specs(tmp_path):
    config = config_for()
    plan = {"impact": "local", "contract_refs": ["outside/system.md"],
            "preview_refs": [{"path": "../preview.html", "sha256": "a" * 64}]}
    codes = {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan))}
    assert codes == {"UI_CONTRACT_REF_INVALID", "UI_PREVIEW_PATH_INVALID"}
    config["contracts"]["kinds"][0]["files"] = [".sdd/openspec/specs/**/*.md"]
    plan = {"impact": "local", "contract_refs": [".sdd/openspec/specs/system.md"]}
    assert {item.code for item in sdd.validate_ui_design(tmp_path, config, design(tmp_path, plan))} == {"UI_CONTRACT_REF_INVALID"}


def test_archive_does_not_revalidate_historical_preview_or_adopt_ui_retroactively(tmp_path):
    artifact = design(tmp_path, {})
    artifact.path = tmp_path / ".sdd/openspec/changes/archive/old/design.md"
    assert sdd.validate_ui_design(tmp_path, config_for(), artifact) == []


def test_profile_schema_supports_custom_skills_and_rejects_invalid_settings():
    schema = json.loads((ROOT / "skills/sdd-workflow/assets/schemas/config.schema.json").read_text(encoding="utf-8"))
    config = config_for()
    config["extensions"]["ui"]["extra_skills"] = [{"name": "custom-motion", "role": "review", "path": "/host/custom-motion"}]
    validator = Draft202012Validator(schema)
    assert not list(validator.iter_errors(config))
    config["extensions"]["ui"]["extra_skills"][0]["role"] = "random"
    assert list(validator.iter_errors(config))
    config["extensions"]["ui"] = ui.make_profile("none")
    config["extensions"]["ui"]["skills"] = ["vue-best-practices"]
    assert list(validator.iter_errors(config))


def test_init_detects_vue_and_registers_ui_without_installing_host_skills(tmp_path):
    (tmp_path / "package.json").write_text('{"dependencies":{"vue":"3"}}', encoding="utf-8")
    result = subprocess.run([sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "init", "--openspec-version", "1.14.1"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    config = yaml.safe_load((tmp_path / ".sdd/config.yaml").read_text(encoding="utf-8"))
    assert config["extensions"]["ui"]["stack"] == "vue"
    assert config["contracts"]["kinds"][0]["files"] == [".sdd/contracts/ui/**/*.md"]
    assert not (tmp_path / ".sdd/contracts/ui/system.md").exists()
    assert not (tmp_path / "skills").exists()


def test_ambiguous_init_stops_before_project_writes(tmp_path):
    (tmp_path / "package.json").write_text('{"dependencies":{"vue":"3","react":"19"}}', encoding="utf-8")
    result = subprocess.run([sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(tmp_path), "init", "--openspec-version", "1.14.1"],
                            capture_output=True, text=True)
    assert result.returncode == 2
    assert "UI_STACK_AMBIGUOUS" in result.stderr
    assert not (tmp_path / ".sdd").exists()


@pytest.mark.parametrize("case_id", ["FWD-027", "FWD-028", "FWD-029", "FWD-030"])
def test_ui_forward_fixtures_are_isolated_and_expose_only_raw_sources(tmp_path, case_id):
    workspace = tmp_path / "case"
    result = subprocess.run([sys.executable, str(ROOT / "tests/sdd_workflow/prepare_forward_case.py"), case_id, "--output", str(workspace)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "hidden_oracles" not in result.stdout
    config = yaml.safe_load((workspace / ".sdd/config.yaml").read_text(encoding="utf-8"))
    assert config["extensions"]["ui"]["skills"] == []
    report = ui.check_dependencies(config["extensions"]["ui"], [workspace / ".fixture-skills"], workspace)
    assert report[0]["state"] == "available"
    validated = subprocess.run([sys.executable, str(SCRIPTS / "sdd.py"), "--root", str(workspace), "validate", "--trace"],
                               capture_output=True, text=True)
    findings = json.loads(validated.stdout)["findings"]
    errors = {finding["code"] for finding in findings if finding["severity"] == "error"}
    assert errors == ({"UI_PREVIEW_CHANGED"} if case_id == "FWD-028" else set())
