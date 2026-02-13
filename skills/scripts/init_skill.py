#!/usr/bin/env python3
"""Initialize a new skill directory with a minimal template."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def validate_skill_name(skill_name: str) -> None:
    if not SKILL_NAME_PATTERN.match(skill_name):
        raise ValueError(
            "skill-name must match ^[a-z0-9][a-z0-9-]*$ "
            "(lowercase letters, numbers, hyphen)"
        )


def write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def build_template(skill_name: str) -> str:
    return f"""---
name: {skill_name}
description: TODO: Describe what this skill does and when to use it.
---

# {skill_name}

## Instructions
- Replace this section with concrete, imperative instructions.
- Keep this file concise and move large references into references/ files.
"""


def init_skill(skill_name: str, output_path: Path) -> Path:
    validate_skill_name(skill_name)

    skill_dir = output_path / skill_name
    if skill_dir.exists():
        raise FileExistsError(f"Skill directory already exists: {skill_dir}")

    (skill_dir / "scripts").mkdir(parents=True, exist_ok=False)
    (skill_dir / "references").mkdir(parents=True, exist_ok=True)
    (skill_dir / "assets").mkdir(parents=True, exist_ok=True)

    write_file(skill_dir / "SKILL.md", build_template(skill_name))
    write_file(
        skill_dir / "scripts" / "example.sh",
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        'echo "Replace with a reusable script."\n',
    )
    write_file(
        skill_dir / "references" / "example.md",
        "# Example Reference\n\n"
        "Replace this file with domain-specific references as needed.\n",
    )
    write_file(
        skill_dir / "assets" / ".gitkeep",
        "",
    )

    return skill_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a skill directory template."
    )
    parser.add_argument("skill_name", help="Skill directory name")
    parser.add_argument(
        "--path",
        required=True,
        help="Output directory where the new skill directory is created",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = Path(args.path).expanduser().resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    try:
        skill_dir = init_skill(args.skill_name, output_path)
    except (ValueError, FileExistsError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Initialized skill: {skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
