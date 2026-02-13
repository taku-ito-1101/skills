# Skills Workspace Guide

This directory stores installable skills.

## Recommended workspace layout

```text
skills/
├── scripts/
│   ├── init_skill.py
│   └── package_skill.py
├── skills/
│   ├── README.md
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── scripts/
│       ├── references/
│       └── assets/
└── dist/
```

## Skill creation flow

1. Understand concrete use-cases for the skill.
2. Plan reusable resources (`scripts/`, `references/`, `assets/`).
3. Initialize a new skill:

   ```bash
   python3 skills/scripts/init_skill.py <skill-name> --path skills/skills
   ```

4. Edit `<skill-name>/SKILL.md` and add or remove resource files.
5. Package the skill:

   ```bash
   python3 skills/scripts/package_skill.py skills/skills/<skill-name> skills/dist
   ```

6. Iterate based on real usage feedback.

## Notes

- `SKILL.md` must include YAML frontmatter with only:
  - `name`
  - `description`
- Keep `SKILL.md` concise and move detailed references to `references/`.
