from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCAFFOLD = ROOT / "skills/sdd-workflow/scripts/scaffold.py"
STANDARDS = ROOT / "skills/sdd-workflow/references/application-development.md"
SAMPLE_PAGES = (
    "frontend/src/pages/DashboardPage.vue",
    "frontend/src/pages/ReleaseListPage.vue",
    "frontend/src/pages/ReleaseDetailPage.vue",
    "frontend/src/pages/ReleaseFormPage.vue",
    "frontend/src/pages/SettingsPage.vue",
    "frontend/src/pages/StatesPage.vue",
)


def generate(target: Path, *args: str, home: Path | None = None):
    # Isolate from any real user profile on the machine running the tests.
    environment = {k: v for k, v in os.environ.items() if k not in {"SDD_PROFILE", "XDG_CONFIG_HOME"}}
    isolated = home or target.parent / "home"
    environment.update({"HOME": str(isolated), "XDG_CONFIG_HOME": str(isolated / ".config")})
    return subprocess.run([sys.executable, str(SCAFFOLD), "--output", str(target), *args],
                          capture_output=True, text=True, env=environment)


@pytest.mark.parametrize(("theme", "expected_direction", "expected_mode"), [
    ("mono", "mono", "dark"),
    ("soft", "soft", "light"),
    ("vivid", "vivid", "light"),
    ("compact", "mono", "dark"),
    ("spacious", "soft", "light"),
    ("blue", "vivid", "light"),
])
def test_direction_generation_aliases_and_backend_behavior(tmp_path, theme, expected_direction, expected_mode):
    target = tmp_path / "application"
    result = generate(target, "--theme", theme)
    assert result.returncode == 0, result.stderr
    config = json.loads((target / "application.json").read_text(encoding="utf-8"))
    assert config["theme"] == expected_direction
    assert config["color_mode"] == expected_mode
    assert not config["preview"] and config["profile"] is None
    assert not (target / "frontend/src/preview.css").exists()
    assert not (target / "frontend/src/preview").exists()
    index_html = (target / "frontend/index.html").read_text(encoding="utf-8")
    assert f'data-direction="{expected_direction}"' in index_html
    assert f'data-color-mode="{expected_mode}"' in index_html
    theme_css = (target / "frontend/src/theme.css").read_text(encoding="utf-8")
    assert f'data-direction="{expected_direction}"][data-color-mode="dark"]' in theme_css
    assert f'data-direction="{expected_direction}"][data-color-mode="light"]' in theme_css
    assert (target / "docs/development-standards.md").read_text(encoding="utf-8") == STANDARDS.read_text(encoding="utf-8")
    assert "docs/development-standards.md" in (target / "AGENTS.md").read_text(encoding="utf-8")
    tested = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=target / "backend", capture_output=True, text=True)
    assert tested.returncode == 0, tested.stdout + tested.stderr


def test_explicit_color_mode_override(tmp_path):
    target = tmp_path / "dark-vivid"
    assert generate(target, "--theme", "vivid", "--color-mode", "dark").returncode == 0
    config = json.loads((target / "application.json").read_text(encoding="utf-8"))
    assert (config["theme"], config["color_mode"]) == ("vivid", "dark")
    assert 'data-color-mode="dark"' in (target / "frontend/index.html").read_text(encoding="utf-8")


def test_invalid_name_and_collision_do_not_write(tmp_path):
    target = tmp_path / "new"
    assert generate(target, "--name", "../../outside").returncode == 2
    assert not target.exists()
    target.mkdir()
    existing = target / "keep.txt"
    existing.write_text("user content", encoding="utf-8")
    assert generate(target).returncode == 2
    assert list(target.iterdir()) == [existing]
    assert existing.read_text() == "user content"


def test_preview_gallery_and_ordinary_generation_share_sample_pages(tmp_path):
    ordinary, preview = tmp_path / "ordinary", tmp_path / "preview"
    assert generate(ordinary).returncode == 0
    assert generate(preview, "--preview").returncode == 0
    for page in SAMPLE_PAGES:
        assert (ordinary / page).read_bytes() == (preview / page).read_bytes(), page
    assert (preview / "frontend/src/preview.css").is_file()
    assert (preview / "frontend/src/preview/GalleryPage.vue").is_file()
    assert (preview / "frontend/src/preview/PreviewRibbon.vue").is_file()
    assert "PreviewRibbon" not in (ordinary / "frontend/src/App.vue").read_text(encoding="utf-8")
    assert "GalleryPage" not in (ordinary / "frontend/src/main.ts").read_text(encoding="utf-8")
    assert not (ordinary / ".sdd").exists()


def make_profile(root: Path, overlay: dict[str, str]) -> Path:
    files = {"standards/dev.md": "# Personal standards\n", **{f"overlay/{k}": v for k, v in overlay.items()}}
    for relative, content in files.items():
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        (root / relative).write_text(content, encoding="utf-8")
    (root / "profile.yaml").write_text(
        "schema_version: 1\nname: mine\nstandards: standards/dev.md\nscaffold_overlay: overlay\n", encoding="utf-8")
    return root


def test_default_profile_supplies_standards_and_overlay(tmp_path):
    home = tmp_path / "home"
    make_profile(home / ".config/sdd-workflow/profile", {"README.md": "# __APP_NAME__ by me\n", "frontend/src/extra.ts": "export {}\n"})
    target = tmp_path / "application"
    result = generate(target, "--name", "demo-app", home=home)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["profile"] == "mine"
    assert json.loads((target / "application.json").read_text(encoding="utf-8"))["profile"] == "mine"
    assert (target / "docs/development-standards.md").read_text(encoding="utf-8") == "# Personal standards\n"
    assert (target / "README.md").read_text(encoding="utf-8") == "# demo-app by me\n"
    assert (target / "frontend/src/extra.ts").is_file()
    assert (target / "backend/app/common.py").is_file()

    ignored = tmp_path / "ignored"
    assert generate(ignored, "--no-profile", home=home).returncode == 0
    assert (ignored / "docs/development-standards.md").read_text(encoding="utf-8") == STANDARDS.read_text(encoding="utf-8")


@pytest.mark.parametrize("overlay", [
    {"application.json": "{}"},
    {"docs/development-standards.md": "x"},
    {"frontend/src/preview/GalleryPage.vue": "x"},
])
def test_overlay_cannot_replace_generated_files(tmp_path, overlay):
    profile = make_profile(tmp_path / "profile", overlay)
    target = tmp_path / "application"
    result = generate(target, "--profile", str(profile))
    assert result.returncode == 2 and "cannot replace" in result.stderr
    assert not target.exists()


def test_invalid_explicit_profile_does_not_write(tmp_path):
    target = tmp_path / "application"
    result = generate(target, "--profile", str(tmp_path / "missing"))
    assert result.returncode == 2 and "not found" in result.stderr
    assert not target.exists()
