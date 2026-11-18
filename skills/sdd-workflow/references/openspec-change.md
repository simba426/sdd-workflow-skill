# OpenSpec Change

## Resolve or create

Search active and archive directories for the complete Change ID. Resume one active match, report terminal history read-only, and stop on duplicates. For a new Change require user/provider ID, type, risk, title/slug, scope, non-goals, outcome, and valid sources.

- Feature/enhancement: reference an approved PRD.
- Iteration: reference the approved PRD and show its AC is unchanged.
- Bugfix: reference the expected PRD/AC or an existing legacy Rule.
- Major engineering work or project-required maintenance tracking: record a concrete allowed `no_prd_reason`. Exempt routine maintenance follows [maintenance.md](maintenance.md) without a Change.
- Return to PRD for changed business intent or Acceptance Criteria; restoring already required behavior uses its existing source.

Resolve metadata from the request, approved PRD, configuration, and repository before asking. Ask only for a missing value that prevents a valid Change or requested artifact. When the request authorizes creation and the required values are available, create the OpenSpec Change immediately with the configured executable, exact version, and `sdd-change` schema.
Run the OpenSpec executable from the parent directory of configured `openspec.root`, including when the project uses an isolated pilot root.

## Advance the artifact DAG

Before each artifact, request OpenSpec JSON status. Fetch JSON instructions for the next ready artifact and load its direct dependencies:

1. `proposal.md`: delivery source, scope, non-goals, outcome, risk, external refs.
2. `contract-impact.md`: trace AC/Rule outcomes and account for Feature, Decision, migration, release, and every configured contract kind.
3. `design.md`: record necessary delivery trade-offs or a reason design is not required, plus dependency/tool changes even when full design is unnecessary.
4. `tasks.md`: order stable contracts, implementation/tests, derived artifacts, integrated verification; include inline Verify for every checkbox.
5. `evidence.md`: create during verification, not contract review.

When the user asks to create or prepare a Change, generate every ready planning artifact from `proposal.md` through `tasks.md` in dependency order in the same interaction. Stop earlier only when the user scoped the request to one artifact, a dependency is unavailable, or a blocking decision prevents a reviewable draft. Never create `evidence.md` before verification.

Use the approved PRD, prior artifacts, configuration, and repository facts as the default source. Do not ask the user to repeat or reconfirm facts they already establish. Return to PRD only when an ambiguity would change product scope or Acceptance Criteria; otherwise record a reviewable assumption or Open Question in the owning artifact.

Run OpenSpec strict validation after each generated artifact. Persist precise proposed contract changes in Contract Impact, with Design owning delivery rationale, then prepare one Gate B review covering Contract Impact, Design and Tasks using [gate-review.md](gate-review.md). A non-obvious `none` impact needs a reason. Gate B approval must explicitly name delivery-planning approval and the Change ID, for example `批准 CHG-123 的交付规划（契约变化及实施计划）`. Pending Gate B blocks contract application and implementation, not drafting Design or Tasks. A contract-only instruction does not approve unreviewed implementation scope.

Expose added, upgraded or replaced runtime libraries, SDKs, build/development tools and external services in Design. Use the Gate review's disclosure rules. Write `None` when unchanged. Ordinary dependencies add no Gate; external authority follows the existing authorization policy.

Treat any instruction to sync specs or write `openspec/specs/` as a hard stop.

For UI-enabled projects classify this Change's UI impact in Design using [ui-workflow.md](ui-workflow.md). Put precise proposed UI contract changes in Contract Impact, previews/rationale in Design and verification in Tasks; retain the five-artifact DAG. A backend-only Change records `impact: none` with a reason and requires no UI preview.
