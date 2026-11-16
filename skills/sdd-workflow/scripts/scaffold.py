#!/usr/bin/env python3
"""Generate the bundled application in a new or empty directory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "application"
THEMES = {
    "blue": "清爽蓝色管理台",
    "compact": "紧凑中性管理台",
    "spacious": "宽松简洁工作台",
}


def generate(output: Path, name: str, theme: str, preview: bool = False) -> list[str]:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", name):
        raise ValueError("Name must be a lowercase slug starting with a letter (1-64 characters)")
    if theme not in THEMES:
        raise ValueError(f"Unknown theme: {theme}")
    if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
        raise ValueError(f"Application target must be absent or empty: {output}")
    replacements = {
        "__APP_NAME__": name,
        "__THEME_NAME__": THEMES[theme],
        "__PREVIEW_SETUP__": (
            "import './preview.css'\nconst theme = new URLSearchParams(location.search).get('theme')\n"
            "document.documentElement.dataset.theme = ['blue', 'compact', 'spacious'].includes(theme || '') ? theme! : 'blue'"
            if preview else ""
        ),
        "__PREVIEW_LINKS__": (
            '<nav aria-label="Theme previews"><a href="?theme=blue">清爽蓝色</a> · '
            '<a href="?theme=compact">紧凑中性</a> · <a href="?theme=spacious">宽松简洁</a></nav>'
            if preview else ""
        ),
    }
    files: dict[str, str] = {}
    for source in sorted((ASSETS / "template").rglob("*")):
        if source.is_file():
            content = source.read_text(encoding="utf-8")
            for token, replacement in replacements.items():
                content = content.replace(token, replacement)
            files[source.relative_to(ASSETS / "template").as_posix()] = content
    files["frontend/src/theme.css"] = (ASSETS / "themes" / f"{theme}.css").read_text(encoding="utf-8")
    if preview:
        files["frontend/src/preview.css"] = "\n".join(
            (ASSETS / "themes" / f"{key}.css").read_text(encoding="utf-8").replace(":root", f'html[data-theme="{key}"]')
            for key in THEMES
        )
    files["application.json"] = json.dumps({"name": name, "stack": "vue-fastapi", "theme": theme, "preview": preview}, indent=2) + "\n"
    # Validate and read every asset before creating the target.
    output.mkdir(parents=True, exist_ok=True)
    for relative, content in files.items():
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--name", default="starter-app")
    parser.add_argument("--theme", choices=list(THEMES), default="blue")
    parser.add_argument("--preview", action="store_true", help="Generate a separate demo with all three themes for review")
    args = parser.parse_args()
    try:
        files = generate(args.output.absolute(), args.name, args.theme, args.preview)
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps({"output": str(args.output.absolute()), "files": files}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
