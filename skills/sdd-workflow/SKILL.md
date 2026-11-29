---
name: sdd-workflow
description: Run traceable spec-driven delivery from project initialization through PRD, OpenSpec Change, implementation, verification, and archive. Use for SDD setup or migration, optional Vue/FastAPI application scaffolding, business changes, defect delivery, major engineering changes, and workflow audits. Route routine code maintenance directly without PRD or Change when project policy permits.
---

# SDD Workflow

Treat persisted artifacts as workflow state. Use Plan Mode only for temporary reasoning; persist product intent in PRDs, implementation plans in Change Tasks, and results in Evidence.

## Run the fixed loop

`MAINTENANCE`, `APPLICATION_BOOTSTRAP`, and `PROFILE` finish using their branch reference's completion criterion. They do not enter the formal ID, status, Gate or artifact steps below. The remaining steps govern SDD lifecycle work.

1. Classify intent before resolving formal objects: `MAINTENANCE`, `APPLICATION_BOOTSTRAP`, `PROFILE`, `BOOTSTRAP`, `MIGRATION`, `PRD`, `CHANGE`, `APPLY`, `VERIFY_ARCHIVE`, `STATUS_AUDIT`, `READ_ONLY`, or unrelated. For maintenance read [maintenance.md](references/maintenance.md), check policy, then perform authorized code work without creating workflow artifacts. For application scaffolding read [application-bootstrap.md](references/application-bootstrap.md). For personal profile setup or local agent memory distillation read [profile-distill.md](references/profile-distill.md).
2. For SDD lifecycle routes discover `.sdd/config.yaml` from an explicit path, `SDD_CONFIG`, or the nearest ancestor.
3. Resolve an explicit PRD/CHG ID. Without one, scan active objects and select only when exactly one relevant candidate exists.
4. Run `python <skill-dir>/scripts/sdd.py --root <repo> status [--subject <ID>]` and inspect relevant persisted artifacts.
5. For Change routes, inspect OpenSpec version, schema, active/archive uniqueness, and JSON status.
6. Read [workflow-core.md](references/workflow-core.md), [project-protocol.md](references/project-protocol.md), and only the selected branch reference.
   For application code, follow the project's own development standards; [Select project development standards](references/openspec-change.md#select-project-development-standards) says where they live.
   For UI setup, new pages, visual/interaction changes, UI review or frontend implementation, also read [ui-workflow.md](references/ui-workflow.md). Check configured UI capabilities; use only applicable design/framework Skills and current project UI contracts.
7. Compute the next allowed action and every blocker. Preserve human Gate ownership.
8. Perform one coherent reviewable step: a complete PRD draft, the requested ready planning artifacts, or one adjacent Task group.
9. Persist user-provided and repository-supported conclusions, label assumptions and Open Questions, then run the relevant deterministic checks.
10. Before requesting a human Gate decision, present the three-part review described in [gate-review.md](references/gate-review.md), normally in the conversation. Keep workflow bookkeeping in persisted artifacts; use the structured status report for status/audit requests rather than appending it to the human review.

Completion criterion: a fresh agent can derive the same state and next action from repository artifacts alone.

## Route the request

| Route | Condition | Read |
|---|---|---|
| `MAINTENANCE` | Routine code work preserving business intent, behavior and stable contracts | [maintenance.md](references/maintenance.md) |
| `APPLICATION_BOOTSTRAP` | User requests a new application skeleton or theme previews | [application-bootstrap.md](references/application-bootstrap.md) |
| `PROFILE` | User asks to distill local agent memories or manage their personal profile | [profile-distill.md](references/profile-distill.md) |
| `BOOTSTRAP` | No config and the user requests initialization | [bootstrap-migration.md](references/bootstrap-migration.md) |
| `MIGRATION` | Existing specs cannot safely map to the protocol | [bootstrap-migration.md](references/bootstrap-migration.md) |
| `PRD` | New or changed product intent; PRD review, recovery, or approval | [prd-workshop.md](references/prd-workshop.md) |
| `CHANGE` | Create/resume Change or produce its artifacts | [openspec-change.md](references/openspec-change.md) |
| `APPLY` | Implement a Ready Change | [contract-apply.md](references/contract-apply.md) |
| `VERIFY_ARCHIVE` | Build Evidence, verify, or archive | [verification-archive.md](references/verification-archive.md) |
| `STATUS_AUDIT` | Status, traceability, drift, or protocol check | [verification-archive.md](references/verification-archive.md) |
| `READ_ONLY` | Explain, diagnose, research, or review without implementation authority | Read artifacts only; create no PRD or Change |

Exit this skill for unrelated requests.

## Preserve human decisions

- Accept Gate A or B only from an unambiguous instruction containing the approval action, Gate/object meaning, and full subject ID.
- Gate B approves contract changes, Design and Tasks together in one delivery-planning decision; do not request a separate implementation approval.
  For UI changes this includes the viewable design and its source-bound preview assets; UI adds no Gate.
- Apply Gate C (Verification/Archive) from `workflow.archive_confirmation`; explicit human acceptance can resolve local verification gaps supported by online manual evidence.
- Resolve approval actor from the instruction, then `git config user.name`; ask when both are absent.
- Save timezone-aware ISO 8601 records using `project.timezone`.
- Treat ordinary confirmation, silence, topic changes, and Git identity as non-approval.

## Stop safely

Stop state advancement while still completing safe read-only checks when any condition holds:

- a formal object needs an ID and none was provided;
- IDs, frontmatter, references, paths, configuration, or lifecycle state conflict;
- the requested protected transition requires Gate A/B or configured archive Gate C and that Gate is pending; pending Gate B does not block drafting Design or Tasks;
- product scope, behavior, Acceptance Criteria, or risk acceptance has a blocking unresolved decision;
- OpenSpec is missing/incompatible, schema differs from `sdd-change`, or spec sync cannot be ruled out;
- BOOTSTRAP finds any file in the configured OpenSpec target; never treat existing content as a placeholder or overwrite it, and report the exact collision for user-directed migration or another root;
- migration contains Unknown, information loss, or changed source hashes;
- validation fails or a target file overlaps unconfirmed user changes;
- external authority, credentials, or organizational decisions are required.

State the exact remediation instead of substituting defaults.

## Optional pstack methods

An installed `sdd-pstack` skill may choose engineering methods inside a step this skill already allows. It does not own PRDs, contracts, Gates, Tasks, or Evidence, and it adds no Gate. If that skill is absent, continue this workflow unchanged.

## Apply the user profile

A user profile is a private directory of the user's personal habits and development standards, kept outside this skill. At the start of a task run `python <skill-dir>/scripts/user_profile.py show`. A `null` result means no profile; continue unchanged. An error means the configured profile is unusable; tell the user the reason and continue without it.

When a profile is returned, read its `always` entries, and read other entries only when their `when` situation matches the current task. Use its `language` for replies unless the user chose another. The user's current explicit instruction outranks project rules (`AGENTS.md`, `.sdd` configuration) and SDD Gates, which outrank the profile. On conflict follow the higher source and say so in one sentence. The profile adds no Gate, owns no artifact, and never counts as approval. To build or update a profile from local agent memories, follow [profile-distill.md](references/profile-distill.md).

## Use deterministic resources

- CLI: `scripts/sdd.py`; inspect `--help` instead of duplicating command syntax.
- Templates: `assets/templates/`; apply locale presentation without changing machine fields.
- Config Schema: `assets/schemas/config.schema.json`.
- UI profile/dependencies: `scripts/ui.py`, `assets/ui-skills.json`; current UI contracts use configured `contracts.kinds`.
- User profile: `scripts/user_profile.py` (`show`, `collect`, `validate`, `install`).
- OpenSpec assets: `assets/openspec/`; keep all five Change artifacts and the sync prohibition.

Treat project template overrides as extensions: retain protocol frontmatter, identity, Gate records, references, Task Verify conditions, Evidence coverage, and migration hashes.
