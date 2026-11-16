from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCAFFOLD = ROOT / "skills/sdd-workflow/scripts/scaffold.py"


def generate(target: Path, *args: str):
    return subprocess.run([sys.executable, str(SCAFFOLD), "--output", str(target), *args], capture_output=True, text=True)


@pytest.mark.parametrize("theme", ["blue", "compact", "spacious"])
def test_theme_generation_and_backend_behavior(tmp_path, theme):
    target = tmp_path / "application"
    result = generate(target, "--theme", theme)
    assert result.returncode == 0, result.stderr
    config = json.loads((target / "application.json").read_text(encoding="utf-8"))
    assert config["theme"] == theme and not config["preview"]
    assert not (target / "frontend/src/preview.css").exists()
    # Generated application tests exercise error stacks, HTTP semantics, IDs and configuration.
    tested = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=target / "backend", capture_output=True, text=True)
    assert tested.returncode == 0, tested.stdout + tested.stderr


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


def test_preview_and_ordinary_generation_share_demo(tmp_path):
    ordinary, preview = tmp_path / "ordinary", tmp_path / "preview"
    assert generate(ordinary).returncode == 0
    assert generate(preview, "--preview").returncode == 0
    demo = "frontend/src/pages/DemoPage.vue"
    assert (ordinary / demo).read_bytes() == (preview / demo).read_bytes()
    assert (preview / "frontend/src/preview.css").exists()
    assert not (ordinary / ".sdd").exists()
