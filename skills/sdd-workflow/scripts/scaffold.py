#!/usr/bin/env python3
"""Generate the bundled application in a new or empty directory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from user_profile import ProfileError, resolve as resolve_profile  # noqa: E402


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "application"
STANDARDS = Path(__file__).resolve().parents[1] / "references" / "application-development.md"
# Files the generator owns; a profile overlay cannot replace them.
GENERATED = {
    "application.json",
    "docs/development-standards.md",
    "frontend/src/theme.css",
    "frontend/src/preview.css",
    "frontend/src/preview/GalleryPage.vue",
    "frontend/src/preview/PreviewRibbon.vue",
}
DIRECTIONS: dict[str, dict[str, str]] = {
    "mono": {"label": "Mono Console（极简命令台）", "default_mode": "dark"},
    "soft": {"label": "Soft Workspace（柔和工作台）", "default_mode": "light"},
    "vivid": {"label": "Vivid Enterprise（品牌企业台）", "default_mode": "light"},
}
# Legacy theme names map to their corresponding structural direction.
THEME_ALIASES = {
    "compact": "mono",
    "spacious": "soft",
    "blue": "vivid",
}
COLOR_MODES = ("default", "light", "dark", "auto")


def normalize_theme(raw: str) -> str:
    resolved = THEME_ALIASES.get(raw, raw)
    if resolved not in DIRECTIONS:
        raise ValueError(f"Unknown theme '{raw}'; expected mono, soft, vivid (or legacy alias compact, spacious, blue)")
    return resolved


def resolve_color_mode(direction: str, raw_mode: str) -> str:
    if raw_mode not in COLOR_MODES:
        raise ValueError(f"Unknown color mode '{raw_mode}'; expected default, light, dark, or auto")
    return DIRECTIONS[direction]["default_mode"] if raw_mode == "default" else raw_mode


def build_preview_css() -> str:
    parts = []
    for key in DIRECTIONS:
        css = (ASSETS / "themes" / f"{key}.css").read_text(encoding="utf-8")
        parts.append(css.replace(":root:not([data-direction]),\n", ""))
    return "\n".join(parts)


def generate(output: Path, name: str, theme: str, preview: bool = False,
             profile: dict[str, Any] | None = None, color_mode: str = "default") -> list[str]:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", name):
        raise ValueError("Name must be a lowercase slug starting with a letter (1-64 characters)")
    direction = normalize_theme(theme)
    resolved_mode = resolve_color_mode(direction, color_mode)
    if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
        raise ValueError(f"Application target must be absent or empty: {output}")

    replacements = {
        "__APP_NAME__": name,
        "__THEME_NAME__": DIRECTIONS[direction]["label"],
        "__DIRECTION__": direction,
        "__COLOR_MODE__": resolved_mode,
        "__PREVIEW_MAIN_IMPORTS__": (
            "import './preview.css'\nimport GalleryPage from './preview/GalleryPage.vue'"
            if preview else ""
        ),
        "__PREVIEW_ROUTES__": (
            "{ path: '/', redirect: '/gallery' },\n"
            "  { path: '/gallery', component: GalleryPage, meta: { standaloneGallery: true } },"
            if preview else ""
        ),
        "__PREVIEW_APP_IMPORTS__": (
            "import PreviewRibbon from './preview/PreviewRibbon.vue'" if preview else ""
        ),
        "__PREVIEW_RIBBON__": "<PreviewRibbon />" if preview else "",
    }
    files: dict[str, str] = {}
    sources = [(ASSETS / "template", False)]
    if profile and profile.get("scaffold_overlay"):
        sources.append((Path(profile["scaffold_overlay"]), True))
    for base, is_overlay in sources:
        for source in sorted(base.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(base).as_posix()
            if is_overlay and relative in GENERATED:
                raise ValueError(f"Profile overlay cannot replace generated file: {relative}")
            try:
                content = source.read_text(encoding="utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError(f"Template file must be UTF-8 text: {source}") from exc
            for token, replacement in replacements.items():
                content = content.replace(token, replacement)
            files[relative] = content

    # Generated projects carry their standards so later development follows them without this Skill.
    standards = Path(profile["standards"]) if profile and profile.get("standards") else STANDARDS
    files["docs/development-standards.md"] = standards.read_text(encoding="utf-8")
    files["frontend/src/theme.css"] = (ASSETS / "themes" / f"{direction}.css").read_text(encoding="utf-8")
    if preview:
        files["frontend/src/preview.css"] = build_preview_css()
        for name_in_preview in ("GalleryPage.vue", "PreviewRibbon.vue"):
            files[f"frontend/src/preview/{name_in_preview}"] = (
                ASSETS / "preview" / name_in_preview
            ).read_text(encoding="utf-8")
    files["application.json"] = json.dumps({
        "name": name,
        "stack": "vue-fastapi",
        "theme": direction,
        "color_mode": resolved_mode,
        "preview": preview,
        "profile": profile["name"] if profile else None,
    }, indent=2) + "\n"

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
    parser.add_argument("--theme", choices=[*DIRECTIONS, *THEME_ALIASES], default="vivid")
    parser.add_argument("--color-mode", choices=list(COLOR_MODES), default="default",
                        help="Initial color mode (default uses the direction's signature mode)")
    parser.add_argument("--preview", action="store_true",
                        help="Generate a disposable gallery comparing all three directions and light/dark modes")
    profile_group = parser.add_mutually_exclusive_group()
    profile_group.add_argument("--profile", help="User profile directory (default: SDD_PROFILE or ~/.config/sdd-workflow/profile)")
    profile_group.add_argument("--no-profile", action="store_true", help="Ignore any user profile and use bundled defaults")
    args = parser.parse_args()
    try:
        profile = resolve_profile(args.profile, disabled=args.no_profile)
        files = generate(args.output.absolute(), args.name, args.theme, args.preview, profile, args.color_mode)
    except (ValueError, OSError, ProfileError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps({"output": str(args.output.absolute()), "profile": profile["name"] if profile else None,
                      "files": files}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
