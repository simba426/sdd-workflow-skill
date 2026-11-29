# Classify maintenance before resolving IDs

PRDs own business intent and Acceptance Criteria. Changes track delivery of business work and major engineering changes. Ordinary code maintenance uses Git and relevant verification rather than workflow artifacts.

| Intent | Route |
|---|---|
| New business capability, rule, or Acceptance Criterion | PRD then Change |
| Restore behavior already required by approved PRD/AC or legacy Rule | Bugfix Change referencing that source; no new PRD |
| Formatting, naming, local refactoring, adding diagnostic logs, implementing existing coding standards without behavior/contract changes | Maintenance |
| Architecture redesign, database migration, deployment topology, critical technology replacement | Change with concrete `no_prd_reason` |
| API shape, error codes, permission, persistence, or other stable contract change | Change and contract review; PRD only if business intent/AC changes |

Inspect the owning implementation and contracts before deciding. A request labeled refactor or cleanup can still change business behavior. Mixed requests follow the more substantial route for the affected work; do not use maintenance to apply a pending Change or bypass its Gates. If the user explicitly requests Change tracking, honor it.

## Apply project policy

Without SDD configuration, authorized routine maintenance may proceed under repository instructions; it does not require SDD initialization. Resolve explicit config or `SDD_CONFIG` when present; invalid/missing explicit configuration is an error, not a policy-free fallback.

With configuration use `workflow.maintenance_exemption`:

- `enabled: false`: use a Change with no PRD; preserve this explicit project choice.
- `enabled: true`: eligible routine work is direct maintenance.
- `include`: repository-relative file globs; empty means all otherwise eligible implementation files.
- `exclude`: repository-relative globs that override `include`.
- Configured PRDs, Features, Decisions, specialized contracts, OpenSpec artifacts and `.sdd/config.yaml` are always outside the exemption.
- Globs use `/`; `*` matches within one segment, `**` spans segments (including zero segments). Case follows the operating system (case-insensitive on Windows). All affected files must qualify. Symlinks resolving outside the repository do not qualify.

Use `sdd.py maintenance-check --path <file>` for every affected path in one command. This read-only check evaluates paths/policy only; the agent still owns semantic classification. Supply `--impact business`, `contract`, or `major` when inspection finds that impact. New projects enable maintenance by default; never rewrite existing policy merely to permit a task.

## Execute and verify

For application code, read and apply the [project's development standards](openspec-change.md#select-project-development-standards) relevant to the authorized maintenance scope.

Perform the requested surgical code change and appropriate tests/build/lint. Report changed behavior (or its preservation), validation and material limits. Create no PRD, CHG, fabricated ID, workflow Evidence or Gate record for exempt maintenance. Reclassify before implementing an unexpected business or contract change.
