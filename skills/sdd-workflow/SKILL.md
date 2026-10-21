---
name: sdd-workflow
description: Run traceable spec-driven delivery from Greenfield initialization or legacy-spec migration through PRD discovery and approval, OpenSpec Change planning, contract-first implementation, verification, and archive. Use when Codex needs to initialize or migrate SDD artifacts; create, resume, review, or approve a PRD; create or continue an OpenSpec Change; implement a feature, behavior change, bugfix, refactor, tooling, or normative documentation change under SDD; or inspect workflow status, traceability, and drift.
---

# SDD Workflow

Treat persisted artifacts as workflow state. Use Plan Mode only for temporary reasoning; persist product intent in PRDs, implementation plans in Change Tasks, and results in Evidence.

## Run the fixed loop

1. Discover `.sdd/config.yaml` from an explicit path, `SDD_CONFIG`, or the nearest ancestor.
2. Classify the request before writing: `BOOTSTRAP`, `MIGRATION`, `PRD`, `CHANGE`, `APPLY`, `VERIFY_ARCHIVE`, `STATUS_AUDIT`, `READ_ONLY`, or unrelated.
3. Resolve an explicit PRD/CHG ID. Without one, scan active objects and select only when exactly one relevant candidate exists.
4. Run `python <skill-dir>/scripts/sdd.py --root <repo> status [--subject <ID>]` and inspect relevant persisted artifacts.
5. For Change routes, inspect OpenSpec version, schema, active/archive uniqueness, and JSON status.
6. Read [workflow-core.md](references/workflow-core.md), [project-protocol.md](references/project-protocol.md), and only the selected branch reference.
7. Compute the next allowed action and every blocker. Preserve human Gate ownership.
8. Perform one coherent reviewable step: a complete PRD draft, the requested ready planning artifacts, or one adjacent Task group.
9. Persist user-provided and repository-supported conclusions, label assumptions and Open Questions, then run the relevant deterministic checks.
10. Report Subject, State, Completed, Gate, Verification, Blockers, and Next.

Completion criterion: a fresh agent can derive the same state and next action from repository artifacts alone.

## Route the request

| Route | Condition | Read |
|---|---|---|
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
- Apply Gate C from `workflow.implementation_authorization`: `none`, `risk-based`, or `human`.
- Apply Gate D from `workflow.archive_confirmation`.
- Resolve approval actor from the instruction, then `git config user.name`; ask when both are absent.
- Save timezone-aware ISO 8601 records using `project.timezone`.
- Treat ordinary confirmation, silence, topic changes, and Git identity as non-approval.

## Stop safely

Stop state advancement while still completing safe read-only checks when any condition holds:

- a formal object needs an ID and none was provided;
- IDs, frontmatter, references, paths, configuration, or lifecycle state conflict;
- the requested protected transition requires Gate A/B or configured Gate C/D and that Gate is pending; pending Gate B does not block drafting Design or Tasks;
- product scope, behavior, Acceptance Criteria, or risk acceptance has a blocking unresolved decision;
- OpenSpec is missing/incompatible, schema differs from `sdd-change`, or spec sync cannot be ruled out;
- BOOTSTRAP finds any file in the configured OpenSpec target; never treat existing content as a placeholder or overwrite it, and report the exact collision for user-directed migration or another root;
- migration contains Unknown, information loss, or changed source hashes;
- validation fails or a target file overlaps unconfirmed user changes;
- external authority, credentials, or organizational decisions are required.

State the exact remediation instead of substituting defaults.

## Use deterministic resources

- CLI: `scripts/sdd.py`; inspect `--help` instead of duplicating command syntax.
- Templates: `assets/templates/`; apply locale presentation without changing machine fields.
- Config Schema: `assets/schemas/config.schema.json`.
- OpenSpec assets: `assets/openspec/`; keep all five Change artifacts and the sync prohibition.

Treat project template overrides as extensions: retain protocol frontmatter, identity, Gate records, references, Task Verify conditions, Evidence coverage, and migration hashes.
