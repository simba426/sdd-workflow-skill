# SDD Workflow Skill

**English** | [简体中文](README.zh-CN.md)

A portable **Spec-Driven Development (SDD)** workflow skill for coding agents (**Claude Code**, **Codex**, **Cursor**, and **Antigravity**). It replaces ephemeral chat plans with persisted PRDs, single-owner contracts, OpenSpec Changes, and verifiable Evidence so features, iterations, bugfixes, and architectural changes remain traceable from product intent to delivery.

Routine code maintenance runs directly without PRD/Change overhead when project policy allows. New projects can optionally scaffold a **Vue 3 + FastAPI** application with a built-in **three-direction UI design system and interactive theme gallery**, and individual developers can attach a **private pluggable User Profile** distilled from their local coding-agent memories without committing personal habits into shared repositories.

```text
PRD / REQ / AC
      ↓
Feature Rule → Specialized Contracts (API / Data / UI / Event / ...)
      ↓
OpenSpec Change: Proposal → Contract Impact → Design → Tasks → Evidence
      ↓
Implementation / Tests / Delivery Refs → Archive
```

---

## Table of Contents

- [Why SDD Workflow](#why-sdd-workflow)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Optional: Pluggable User Profile & Memory Distillation](#optional-pluggable-user-profile--memory-distillation)
- [Optional: Bundled UI Design System & Theme Gallery](#optional-bundled-ui-design-system--theme-gallery)
- [Optional: `sdd-pstack` Glue Skill](#optional-sdd-pstack-glue-skill)
- [Quick Start](#quick-start)
- [Initializing a New Project](#initializing-a-new-project)
- [Onboarding an Existing (Brownfield) Project](#onboarding-an-existing-brownfield-project)
- [UI Design & Contract Governance](#ui-design--contract-governance)
- [End-to-End Lifecycle (PRD to Archive)](#end-to-end-lifecycle-prd-to-archive)
- [Routing Everyday Work](#routing-everyday-work)
- [Safety Boundaries](#safety-boundaries)
- [Repository Structure](#repository-structure)
- [Development & Verification](#development--verification)
- [License & Acknowledgments](#license--acknowledgments)

---

## Why SDD Workflow

Conversational coding often traps scope clarifications, architecture trade-offs, and human approvals inside transient chat history. `sdd-workflow` persists workflow state in repository artifacts so any fresh agent or teammate can derive the exact state and next allowed step from Git alone:

- **Structured PRD Workshop**: Captures problem, target users, scope/non-goals, permissions/failure boundaries, `REQ`s, testable `AC`s, and scenarios—producing a reviewable draft in one pass whenever context suffices.
- **Single-Source Contracts**: OpenSpec tracks delivery Changes only; stable business rules and API/Data/UI contracts live in configured project paths (`openspec/specs/` sync is strictly prohibited).
- **Three Human Gates (A / B / C)**: Gate A approves product intent; Gate B approves Contract Impact, Design, UI previews, and Tasks together in one decision; Gate C approves Verification Evidence and archival. Agents never self-approve Gates.
- **Safe Brownfield Migration**: Hash-verified inventory, human semantic classification, isolated candidate validation, and drift-checked cutover.
- **Zero-Overhead Routine Maintenance**: Eligible formatting, naming, local refactors, and diagnostic logging bypass PRD/Change creation while still running verification.

---

## How It Works

| Artifact | Owns | Does Not Own |
|---|---|---|
| **PRD** | Problem, users, scope, `REQ`s, `AC`s, key scenarios | Technical design, task checklists, execution results |
| **Feature Rule** | Current normative business behavior and boundaries | Historical rationale, one-off delivery plans |
| **Specialized Contract** | Exact API, Data, UI, Event, or deployment structures | Restating product intent |
| **OpenSpec Change** | `proposal` → `contract-impact` → `design` → `tasks` → `evidence` | A second copy of stable contracts |
| **Git / Archive** | Historical lineage and completed Changes | Current normative behavior |

```mermaid
flowchart LR
    A["PRD Workshop"] --> GA{"Gate A (Product)"}
    GA --> P["Proposal"]
    P --> C["Contract Impact"]
    C --> D["Design"]
    D --> T["Tasks"]
    T --> GB{"Gate B (Contracts + Plan)"}
    GB --> I["Contract-First Apply"]
    I --> E["Evidence"]
    E --> GC{"Gate C (Verify + Archive)"}
    GC --> R["Archive"]
```

Deterministic CLI [`scripts/sdd.py`](skills/sdd-workflow/scripts/sdd.py) handles initialization, status derivation, validation, traceability graphs, maintenance path checks, and migration source hashing.

---

## Requirements

- **Python** 3.11+ (`python -m pip install -r skills/sdd-workflow/scripts/requirements.txt`)
- **OpenSpec CLI** `1.14.1` (`npm install -g @fission-ai/openspec@1.14.1`)
- **Git** (with `user.name` and `user.email` configured)
- **Node.js** 22.12+ (only when generating and running the optional Vue 3 starter application)

---

## Installation

Copy `skills/sdd-workflow` into your agent host's skills directory. Always check that the target does not already exist so local customizations are never overwritten silently:

```bash
# Codex ($CODEX_HOME/skills or ~/.codex/skills)
target="${CODEX_HOME:-$HOME/.codex}/skills/sdd-workflow"
test ! -e "$target" && cp -R skills/sdd-workflow "$target"

# Claude Code (~/.claude/skills)
target="$HOME/.claude/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"

# Cursor (.cursor/skills or ~/.cursor/skills)
target="$HOME/.cursor/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"

# Antigravity (~/.gemini/config/skills)
target="$HOME/.gemini/config/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"
```

---

## Optional: Pluggable User Profile & Memory Distillation

Keep personal collaboration habits, preferred reply language, and custom starter conventions in a **private external profile** outside the skill directory (`--profile` > `SDD_PROFILE` > `$XDG_CONFIG_HOME/sdd-workflow/profile` > `~/.config/sdd-workflow/profile`).

**Precedence**: Current explicit user instruction > Project `AGENTS.md` / `.sdd` config / SDD Gates > User Profile. A profile adds no Gate, owns no SDD artifact, and never counts as Gate approval.

```bash
# 1. Inspect active profile (prints null when unconfigured)
python skills/sdd-workflow/scripts/user_profile.py show

# 2. Collect & redact local memories from Claude Code, Codex, Cursor, Antigravity, or exported files
python skills/sdd-workflow/scripts/user_profile.py collect --source all --output /tmp/sdd-memory-staging

# 3. Validate a hand-authored or distilled profile draft
python skills/sdd-workflow/scripts/user_profile.py --profile /tmp/sdd-profile-draft validate --distilled

# 4. Install into an absent or empty profile target (refuses to overwrite)
python skills/sdd-workflow/scripts/user_profile.py install --from /tmp/sdd-profile-draft --distilled
```

- **Supported memory sources**: `claude` (`~/.claude/CLAUDE.md`, `rules/`, `projects/*/memory/`), `codex` (`$CODEX_HOME/AGENTS*.md`, `memories/`), `cursor` (`.cursor/rules/`, plus `path:<file>` for app-exported User Rules/Memories), and `antigravity` (`~/.gemini/GEMINI.md`, `config/rules/`, `antigravity/knowledge/`).
- **Automatic redaction**: Private keys, API/GitHub/Slack/Bearer tokens, credentials in URLs, non-loopback IPv4 addresses, and OS user home paths are redacted before staging files are written.
- **Agent-guided distillation**: Ask the agent to *"distill my local agent memories into an SDD user profile"*; it follows [`profile-distill.md`](skills/sdd-workflow/references/profile-distill.md) to deduplicate rules, surface cross-agent conflicts, attach `Why` + `Not applicable` boundaries, and wait for your review before installing.
- See [`examples/profile/`](examples/profile/) for a minimal template.

---

## Optional: Bundled UI Design System & Theme Gallery

When scaffolding a new **Vue 3 + TypeScript + Vite + Element Plus + FastAPI** starter application, `scripts/scaffold.py` includes a three-tier token system (`Primitive` → `Semantic` → `Component / Element Plus Bridge`), **light and dark modes** passing WCAG AA contrast, **14 reusable Vue 3 components**, **6 sample routes** (`/`, `/releases`, `/releases/:id`, `/create`, `/settings`, `/states`), and an RFC 9457 Problem Details backend baseline (customizable via your User Profile's `standards` and `scaffold_overlay`):

| Direction (`--theme`) | Default Mode | Structural Topology & Geometry | Inspired By |
|---|---|---|---|
| `mono` (**Mono Console**) | `dark` | 60px left icon rail + 48px command topbar, 1px hairline borders, zero resting shadow, 6px sharp corners, 36px dense rows | Linear, Vercel Dashboard |
| `soft` (**Soft Workspace**) | `light` | 248px collapsible grouped sidebar on warm stone canvas + 18px rounded inset workspace sheet, soft elevation, 52px airy rows | Notion, Arc, Apple Settings |
| `vivid` (**Vivid Enterprise**) | `light` | 56px dark-slate horizontal masthead + contextual sub-bar (no permanent left sidebar), 8px corners, 44px zebra-striped tables | Stripe Dashboard, Ant Design Pro |

```bash
# Generate a disposable Theme Gallery comparing all 3 directions and Light/Dark modes at /gallery
python skills/sdd-workflow/scripts/scaffold.py --output ./ui-gallery-preview --name sdd-gallery --preview

# Generate a production starter with a single chosen direction (no gallery or switcher code)
python skills/sdd-workflow/scripts/scaffold.py --output ./my-app --name my-app --theme mono
```

Full token, component, and UI-contract conventions are documented in [`design-system.md`](skills/sdd-workflow/references/design-system.md).

---

## Optional: `sdd-pstack` Glue Skill

[`skills/sdd-pstack/`](skills/sdd-pstack/) is an optional companion skill connecting `sdd-workflow` to [**`pstack`**](https://github.com/cursor/plugins/tree/main/pstack) by **Lauren Tan (`poteto`)**. It selects `pstack` engineering methods (`poteto-mode`, `interrogate`, `arena`, `architect`, `blast-radius`, `tdd`, `unslop`, `statechart`, `create-verification-skill`, and `principle-*`) inside steps that `sdd-workflow` already permits, without adding Gates or creating a second source of truth. If `pstack` is not installed, `sdd-workflow` runs unchanged.

---

## Quick Start

Invoke the skill conversationally rather than hand-authoring protocol frontmatter:

```text
Use $sdd-workflow to check the current project status and tell me the next allowed action.
Use $sdd-workflow to initialize SDD in this repository.
Use $sdd-workflow to draft a PRD for batch CSV export (ID: PRD-1001).
Use $sdd-workflow to create Change CHG-1001 from approved PRD-1001.
Use $sdd-workflow to audit traceability and contract drift.
```

---

## Initializing a New Project

```bash
python skills/sdd-workflow/scripts/sdd.py --root <repo> init \
  --openspec-version 1.14.1 \
  --language en \
  --timezone UTC \
  --contract-kind "api=.sdd/contracts/api/**/*.md" \
  --contract-kind "ui=.sdd/contracts/ui/**/*.md"

python skills/sdd-workflow/scripts/sdd.py --root <repo> validate --trace
(cd <repo>/.sdd && openspec schema validate sdd-change)
```

---

## Onboarding an Existing (Brownfield) Project

Never assume an existing repository is Greenfield. Ask the skill for a read-only assessment first; it will recommend one of three paths:

1. **Greenfield**: No existing specs → initialize `.sdd/` directly.
2. **Path Mapping**: Existing specs already carry stable IDs, status, Rule owners, and clean links → point `.sdd/config.yaml` at existing paths without copying files.
3. **Controlled Migration**: Run `sdd.py migrate inventory`, `sdd.py migrate plan --migration-id MIG-1001`, confirm per-file classifications interactively, validate a candidate tree, re-check `sdd.py migrate verify-source`, and cut over only after explicit human approval.

---

## UI Design & Contract Governance

UI work uses the same **Gate A / B / C** lifecycle—no extra UI-only Gate:

- Check or install optional external design/framework skills (`ui-ux-pro-max`, `frontend-design`, `vue-best-practices`, `vercel-react-best-practices`) via [`scripts/ui.py`](skills/sdd-workflow/scripts/ui.py):
  ```bash
  python skills/sdd-workflow/scripts/ui.py --root <repo> --ui-stack auto check
  python skills/sdd-workflow/scripts/ui.py --root <repo> --ui-stack vue install --dest <host-skills-dir>
  ```
- Classify UI impact (`none`, `local`, `new-page`, `interaction`, `shared`) in `design.md` and bind reviewed preview files by SHA-256 before Gate B. See [`ui-workflow.md`](skills/sdd-workflow/references/ui-workflow.md).

---

## End-to-End Lifecycle (PRD to Archive)

1. **PRD Workshop** → Draft `PRD-1001` (`in-review`) and present a concise three-part human review (**1. Approval Scope; 2. Core Behavior & Changes; 3. Approach, Impact & Open Questions**).
2. **Gate A** → Explicit human approval naming the full ID (e.g., `Approve PRD-1001`). Approved normative PRD sections become immutable; later intent changes use a successor PRD.
3. **Change Planning (`proposal` → `contract-impact` → `design` → `tasks`)** → Generated in dependency order and validated strictly with OpenSpec (`sdd-change` schema).
4. **Unified Gate B** → One human decision approves Contract Impact, Design (including dependency disclosures and UI previews), and Tasks together (`Approve delivery plan for CHG-1001`).
5. **Contract-First Apply** → Update Feature Rules and specialized contracts first, then implementation and tests, verifying each Task checkbox's inline `Verify:` condition.
6. **Verification & Gate C Archive** → Record `EV-NN` results in `evidence.md`, run `sdd.py validate --trace`, obtain Gate C confirmation (`Approve archive for CHG-1001`), and archive cleanly with `openspec/specs/` remaining empty.

---

## Routing Everyday Work

| Change Type | Route |
|---|---|
| New capability or changed Acceptance Criteria | PRD → Gate A → Change |
| Iteration within approved `AC`s | Change referencing approved PRD |
| Bugfix restoring already-specified behavior | Bugfix Change referencing existing PRD/AC or Rule |
| Formatting, naming, local refactor, diagnostic logs (no behavior/contract change) | Direct Maintenance (`sdd.py maintenance-check`) |
| Architecture redesign, DB migration, major dependency/topology change | Change with concrete `no_prd_reason` |

---

## Safety Boundaries

State advancement stops (while read-only checks still run) whenever:
- Formal object IDs are missing, ambiguous, or duplicated;
- Gate A, B, or configured Gate C is pending (`"ok"` or `"continue"` never counts as Gate approval);
- OpenSpec is missing, version-mismatched, or attempts to write `openspec/specs/`;
- Brownfield migration contains `Unknown` classifications, information loss, or modified source hashes;
- Target files collide with unconfirmed user changes or existing OpenSpec directories.

---

## Repository Structure

```text
skills/
├── sdd-workflow/                 # Core installable SDD workflow skill
│   ├── SKILL.md                  # Entry router, Gate rules, safety stops
│   ├── scripts/
│   │   ├── sdd.py                # Deterministic protocol, trace & migration CLI
│   │   ├── ui.py                 # UI skill dependency checker & installer
│   │   ├── scaffold.py           # Vue 3 + FastAPI design-system starter generator
│   │   └── user_profile.py       # Private profile resolver, memory collector & validator
│   ├── references/               # Progressive branch references (PRD, Change, UI, Profile, ...)
│   └── assets/                   # Schemas, templates, OpenSpec schema, 3-direction starter
└── sdd-pstack/                   # Optional pstack glue skill
examples/profile/                 # Minimal portable User Profile example
tests/sdd_workflow/               # Deterministic E2E, UI, scaffold, profile & blind forward tests
```

---

## Development & Verification

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt

.venv/bin/python -m ruff check skills/sdd-workflow/scripts tests/sdd_workflow skills/sdd-workflow/assets/application/template/backend
.venv/bin/python -m pytest tests/sdd_workflow -q
```

---

## License & Acknowledgments

- Licensed under the **[MIT License](LICENSE)** (`Copyright (c) 2026 simba426`).
- Acknowledgments and upstream license notices—including **`pstack`** by **Lauren Tan (`poteto`)** (`cursor/plugins`, MIT), **`ui-ux-pro-max-skill`** (`nextlevelbuilder`, MIT), **`frontend-design`** (`anthropics/skills`, Apache-2.0), **`vue-best-practices`** (`vuejs-ai/skills`, MIT), and **`vercel-react-best-practices`** (`vercel-labs/agent-skills`, MIT)—are documented in **[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)**.
