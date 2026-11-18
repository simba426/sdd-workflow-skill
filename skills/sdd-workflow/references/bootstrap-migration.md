# Bootstrap and migration

## Assess before writing

For an uninitialized repository, inventory existing requirements, feature/spec directories, decisions, OpenSpec configuration, project rules, and validation commands. Present exactly one recommendation:

- Greenfield initialization when no stable specs exist.
- Path mapping when existing artifacts expose stable identity, status, source, owner Rule, safe write-back, and complete validation.
- Controlled migration when any mapping condition fails.

Wait for explicit initialization or migration approval before creating `.sdd/`, installing OpenSpec, or rewriting specs.

## Initialize Greenfield

This initializes workflow artifacts only. If the user also requests an application skeleton, use [application-bootstrap.md](application-bootstrap.md) for its independent target, stack and theme choices; existing application code is preserved.

Assess UI scope and host Skill dependencies using [ui-workflow.md](ui-workflow.md) before the setup recommendation. Include needed installs in that existing authorization, preflight targets, install missing authorized capabilities, then initialize with the confirmed `--ui-stack`. Pure backend setup needs no UI Skills; missing UI dependencies prevent reporting UI setup complete.

The default tree groups configuration, PRDs, contracts, decisions and OpenSpec below `.sdd/`; OpenSpec lives at `.sdd/openspec/`. Existing root-level `openspec/` content also requires explicit mapping or migration before default initialization, rather than creating a second delivery tree.

Require the exact compatible OpenSpec version, project language/timezone, ID patterns/providers, contract kinds/globs, and verification commands. Before writing, inspect both the artifact and OpenSpec target roots. If the OpenSpec target contains any file, stop: do not classify it as a placeholder, do not delete or replace it, and do not create `.sdd/config.yaml`. Report the colliding path and require user-directed migration or a different OpenSpec root.

Run `sdd.py init` for all initialization writes; never reproduce its writes manually or bypass an `INIT_TARGET_NOT_EMPTY` result. Review the generated config and add project-specific contract kinds and commands. Initialization is complete when `validate --trace` reaches only expected empty-project findings and OpenSpec can load `sdd-change`.

## Migrate Brownfield

1. Run `migrate inventory` on explicit source roots. Keep its hashes unchanged.
2. Run `migrate plan` with a user-provided migration ID.
3. When Inventory and Plan already occupy the candidate root, initialize with the explicit `--reuse-artifact-root`; OpenSpec and config targets must still be new.
4. Classify every file as PRD, Feature Rule, specialized contract, Decision, historical record, or Unknown.
5. Resolve Unknown, duplicate identity, ownership conflict, loss risk, and target mapping with the user.
6. Generate a complete candidate tree in an isolated staging directory. Preserve legacy origin instead of inventing PRDs.
7. Validate protocol, traceability, single-source ownership, and project commands against the candidate.
8. Run `migrate verify-source`; changed hashes invalidate the plan.
9. Obtain explicit Migration Cutover approval containing the migration ID.
10. Apply one reversible version-control change, remove/archive the old current source, and save the migration report.

The bundled CLI deliberately stops at inventory, plan, and source verification. Semantic classification, candidate generation, and cutover require Agent drafting plus human review; do not automate unresolved meaning.
