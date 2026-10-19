# OpenSpec Change

## Resolve or create

Search active and archive directories for the complete Change ID. Resume one active match, report terminal history read-only, and stop on duplicates. For a new Change require user/provider ID, type, risk, title/slug, scope, non-goals, outcome, and valid sources.

- Feature/enhancement: reference an approved PRD.
- Iteration: reference the approved PRD and show its AC is unchanged.
- Bugfix: reference the expected PRD/AC or an existing legacy Rule.
- Refactor/tooling/CI/non-normative docs: record a concrete allowed `no_prd_reason`.
- Any changed user-observable result returns to PRD.

Confirm metadata before creating the OpenSpec Change with the configured executable, exact version, and `sdd-change` schema.
Run the OpenSpec executable from the parent directory of configured `openspec.root`, including when the project uses an isolated pilot root.

## Advance the artifact DAG

Before each step, request OpenSpec JSON status. Fetch JSON instructions for only the next ready artifact and load its direct dependencies:

1. `proposal.md`: delivery source, scope, non-goals, outcome, risk, external refs.
2. `contract-impact.md`: trace AC/Rule outcomes and account for Feature, Decision, migration, release, and every configured contract kind.
3. `design.md`: record necessary delivery trade-offs or a reason design is not required.
4. `tasks.md`: order stable contracts, implementation/tests, derived artifacts, integrated verification; include inline Verify for every checkbox.
5. `evidence.md`: create during verification, not contract review.

Generate one ready artifact per interaction. A non-obvious `none` impact needs a reason. Product ambiguity returns to PRD. Gate B approval must explicitly name contract approval and the Change ID before implementation preparation continues.

Run OpenSpec strict validation after each artifact. Treat any instruction to sync specs or write `openspec/specs/` as a hard stop.
