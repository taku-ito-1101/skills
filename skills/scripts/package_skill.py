#!/usr/bin/env python3
"""Validate and package a skill directory into a .skill archive."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
ALLOWED_FRONTMATTER_KEYS = {"name", "description"}


def parse_frontmatter(skill_md_path: Path) -> dict[str, str]:
    content = skill_md_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("SKILL.md frontmatter is not closed with '---'")

    frontmatter: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        line = raw_line.strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {raw_line}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key in frontmatter:
            raise ValueError(f"Duplicate frontmatter key: {key}")
        frontmatter[key] = value

    return frontmatter


def validate_frontmatter(frontmatter: dict[str, str]) -> None:
    keys = set(frontmatter.keys())
    missing = {"name", "description"} - keys
    if missing:
        raise ValueError(
            f"SKILL.md frontmatter is missing required keys: {', '.join(sorted(missing))}"
        )

    extra_keys = keys - ALLOWED_FRONTMATTER_KEYS
    if extra_keys:
        raise ValueError(
            "SKILL.md frontmatter contains unsupported keys: "
            + ", ".join(sorted(extra_keys))
        )

    name = frontmatter["name"]
    description = frontmatter["description"]
    if not name:
        raise ValueError("Frontmatter 'name' must not be empty")
    if not description:
        raise ValueError("Frontmatter 'description' must not be empty")
    if not SKILL_NAME_PATTERN.match(name):
        raise ValueError(
            "Frontmatter 'name' must match ^[a-z0-9][a-z0-9-]*$ "
            "(lowercase letters, numbers, hyphen)"
        )


def validate_skill_dir(skill_dir: Path) -> dict[str, str]:
    if not skill_dir.exists() or not skill_dir.is_dir():
        raise ValueError(f"Skill directory not found: {skill_dir}")

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        raise ValueError(f"Missing required file: {skill_md}")

    frontmatter = parse_frontmatter(skill_md)
    validate_frontmatter(frontmatter)
    return frontmatter


def iter_files(skill_dir: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(skill_dir.rglob("*")):
        if path.is_file():
            if any(part in {"__pycache__", ".git"} for part in path.parts):
                continue
            files.append(path)
    return files


def package_skill(skill_dir: Path, output_dir: Path) -> Path:
    frontmatter = validate_skill_dir(skill_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    out_file = output_dir / f"{frontmatter['name']}.skill"
    with ZipFile(out_file, "w", ZIP_DEFLATED) as archive:
        for file_path in iter_files(skill_dir):
            archive.write(file_path, arcname=file_path.relative_to(skill_dir))
    return out_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate and package a skill into a .skill archive."
    )
    parser.add_argument("skill_path", help="Path to a skill directory")
    parser.add_argument(
        "output_dir",
        nargs="?",
        default="./dist",
        help="Output directory for the .skill archive (default: ./dist)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    skill_dir = Path(args.skill_path).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()

    try:
        archive_path = package_skill(skill_dir, output_dir)
    except ValueError as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"I/O error: {exc}", file=sys.stderr)
        return 1

    print(f"Packaged skill: {archive_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
