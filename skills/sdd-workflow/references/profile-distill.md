# Distill local agent memories into a user profile

Read this reference when the user asks to create, distill, validate, or install a personal profile from local coding-agent instructions and long-term memories (`Claude Code`, `Codex`, `Cursor`, `Antigravity`, or exported Markdown/text files). This route produces no SDD PRD, Change, Gate record, or Evidence.

A user profile ranks below the user's current instruction, project `AGENTS.md`/`.sdd` configuration, and SDD Gates. It adds no Gate and owns no artifact.

## 1. Collect and sanitize deterministically

Confirm source scope before scanning a workspace:

- By default scan user-level global sources (`--source all`: Claude Code, Codex, Cursor, Antigravity).
- Pass `--workspace <repo>` only when the user explicitly wants rules from a repository generalized into personal defaults.
- Pass `--source path:<file-or-dir>` for exported Cursor User Rules/Memories or custom notes.

Run `collect` into a fresh scratch staging directory:

```text
python <skill-dir>/scripts/user_profile.py collect --output <scratch-staging-dir> [--source <spec>]... [--workspace <repo>]
```

Supported sources:

| Source | User-level locations | Workspace locations (only with `--workspace`) |
|---|---|---|
| `claude` | `~/.claude/CLAUDE.md`, `~/.claude/rules/**/*.md`, `~/.claude/projects/*/memory/**/*.md` | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md`, `.claude/rules/**/*.md` |
| `codex` | `$CODEX_HOME/AGENTS.override.md`, `$CODEX_HOME/AGENTS.md`, `$CODEX_HOME/memories/**/*.md` (default `~/.codex`) | `AGENTS.override.md`, `AGENTS.md` |
| `cursor` | `~/.cursor/rules/**/*.{mdc,md}` (app-stored User Rules/Memories require export via `path:<file>`) | `.cursor/rules/**/*.{mdc,md}`, `.cursorrules`, `AGENTS.md` |
| `antigravity` | `~/.gemini/GEMINI.md`, `~/.gemini/AGENTS.md`, `~/.gemini/config/{GEMINI,AGENTS}.md`, `~/.gemini/config/rules/**/*.md`, `~/.gemini/antigravity/GEMINI.md`, `~/.gemini/antigravity/knowledge/**/*.md` | `GEMINI.md`, `AGENTS.md`, `.agents/rules/**/*.md`, `.agent/rules/**/*.md` |
| `path:<target>` | Explicit `.md`, `.mdc`, or `.txt` file or directory | — |

Read **only** `<scratch-staging-dir>/manifest.json` and the sanitized files under `<scratch-staging-dir>/sources/`. Do not read raw agent memory files directly to bypass redaction, and never echo credentials or ask the user to paste secret values. If `items` is empty, report the checked providers and any `notes` (such as exporting Cursor app rules) and stop.

## 2. Distill into portable habits and optional standards

Synthesize the staged sources into a draft directory `<scratch-draft-dir>/`:

1. **Group by situation**:
   - `when: always` (`habits/core.md`): keep brief (at most 10 rules) for universal defaults such as reply language, commit/push boundaries, and scope discipline.
   - Situational files (`habits/<topic>.md`) with specific `when` triggers so only relevant rules load per task (for example debugging/diagnosis, implementation/UI, verification/evidence, release/deployment, security/environment).
   - `standards/development.md` (optional): include only reusable application architecture, API, logging, or test conventions meant to be copied into newly generated starter apps.
   - `scaffold/` (optional): include starter template file overrides only when the user explicitly requests custom starter code.
2. **Deduplicate and surface conflicts**:
   - Merge repeated instructions across agents into a single rule and credit all contributing sources.
   - When two sources disagree (for example conflicting language preferences, commit habits, or API conventions), do **not** pick silently: present both options with their `source_path` in the review summary so the user decides.
3. **Strip non-portable facts**:
   - Drop repository paths, package/service names, database tables, internal URLs/hosts, issue/PRD/CHG IDs, one-off incident notes, and host-specific slash commands or tool names.
   - Drop any rule that claims to skip, add, or auto-approve an SDD Gate, own PRDs/contracts/Evidence, or write `openspec/specs/`.
4. **Format every numbered habit rule with rationale and boundary**:
   ```markdown
   1. **<Imperative rule summary>.** <Concrete default behavior.>
      - Why: <Reason the rule exists, used to judge whether it fits.>
      - Not applicable: <Explicit exception or boundary, or `none`.>
      - Sources: `<provider>:<source_path>`
   ```
   Localized labels (`为什么：` / `原因：`, `不适用：` / `例外：`, `来源：`) are equally valid when writing in the user's preferred language.
5. **Write `profile.yaml` with provenance and validate the draft**:
   - Set `schema_version: 1`, `name`, `language`, `distilled: true`, `habits`, optional `standards` / `scaffold_overlay`, and `sources` (`provider`, `source_path`, `sha256` copied from contributing `manifest.json` items).
   - Run deterministic validation before presenting the draft:
     ```text
     python <skill-dir>/scripts/user_profile.py --profile <scratch-draft-dir> validate --distilled
     ```
   - Fix every schema, budget, path, secret, authority, or rule-completeness error before asking for review.

## 3. Review with the user before installing

Present a concise review in the conversation:

1. **Collected sources and redactions**: file count, providers, redaction totals, skipped files, and any Cursor export note.
2. **Proposed profile**: `profile.yaml` summary (`language`, `habits` triggers, optional `standards`/`scaffold_overlay`) and the drafted rules.
3. **Filtered items and open conflicts**: one-line summary of dropped project-specific material, plus any cross-agent conflict requiring the user's choice.
4. **Destination check**: show the exact target (`~/.config/sdd-workflow/profile`, `$SDD_PROFILE`, or `--profile <dir>`). Check whether the target already exists and is non-empty; if so, ask the user for a new `--profile <dir>` or manual archival—never delete or overwrite an existing profile.

Stop and wait for explicit user approval before writing outside the scratch directory.

## 4. Install and verify

Once the user approves the draft (after applying any requested edits and re-running `validate --distilled`), install and verify:

```text
python <skill-dir>/scripts/user_profile.py [--profile <dest>] install --from <scratch-draft-dir> --distilled
python <skill-dir>/scripts/user_profile.py [--profile <dest>] show
```

Completion: the approved profile validates with `--distilled`, installs into an absent or empty target without modifying agent memory sources, and `show` returns its active index.
