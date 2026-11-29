# Third-Party Notices and Acknowledgments

This repository (`sdd-workflow-skill`) is licensed under the [MIT License](LICENSE). It integrates with or references several open-source skills, plugins, and tools created by the community. Upstream third-party skills are **not** vendored or redistributed inside this repository unless explicitly noted; they are installed directly from their upstream repositories when authorized by the user, and remain governed by their respective licenses.

---

## 1. pstack (by Lauren Tan / `poteto`)

- **Upstream repository**: <https://github.com/cursor/plugins/tree/main/pstack>
- **Author**: Lauren Tan (`poteto`) and Cursor contributors
- **Upstream license**: MIT License
- **Relationship**: [`skills/sdd-pstack/`](skills/sdd-pstack/) in this repository is an optional glue skill authored to coordinate `sdd-workflow`'s artifact/Gate protocol with `pstack`'s engineering playbooks and principles (including `poteto-mode`, `interrogate`, `arena`, `architect`, `blast-radius`, `sharpen`, `tdd`, `unslop`, `statechart`, `create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `figure-it-out`, `show-me-your-work`, `swarm`, and `principle-*`). Upstream `pstack` files are installed separately by the user from `cursor/plugins`.

---

## 2. Upstream UI & Framework Skills Referenced in `ui-skills.json`

[`skills/sdd-workflow/assets/ui-skills.json`](skills/sdd-workflow/assets/ui-skills.json) declares optional external skills that [`scripts/ui.py`](skills/sdd-workflow/scripts/ui.py) checks or fetches from GitHub during authorized UI project setup:

| Skill ID | Upstream Repository & Path | Author / Maintainer | Upstream License |
|---|---|---|---|
| `ui-ux-pro-max` | <https://github.com/nextlevelbuilder/ui-ux-pro-max-skill> (`.claude/skills/ui-ux-pro-max`) | `nextlevelbuilder` | MIT License |
| `frontend-design` | <https://github.com/anthropics/skills> (`skills/frontend-design`) | Anthropic | Apache License 2.0 |
| `vue-best-practices` | <https://github.com/vuejs-ai/skills> (`skills/vue-best-practices`) | `vuejs-ai` | MIT License |
| `vercel-react-best-practices` | <https://github.com/vercel-labs/agent-skills> (`skills/react-best-practices`) | Vercel (`vercel-labs`) | MIT License |

When `scripts/ui.py install` installs any of these skills into a user's local host skill directory, the upstream files—including their license notices—are fetched directly from the upstream repository at a resolved commit and recorded in `.sdd-source.json`.

---

## 3. Workflow CLI and Starter Application Ecosystem

- **OpenSpec CLI** (`@fission-ai/openspec`, <https://github.com/Fission-AI/OpenSpec>): external CLI invoked for `sdd-change` DAG validation and status reporting.
- **Starter Template Dependencies** (resolved from npm and PyPI only when a user generates a starter application via `scripts/scaffold.py`): Vue 3 (MIT), Vite (MIT), Element Plus (MIT), Pinia (MIT), Vue Router (MIT), Axios (MIT), Vitest (MIT), FastAPI (MIT), Pydantic & Pydantic Settings (MIT), Starlette (BSD-3-Clause), Uvicorn (BSD-3-Clause), HTTPX (BSD-3-Clause), and Pytest (MIT).
