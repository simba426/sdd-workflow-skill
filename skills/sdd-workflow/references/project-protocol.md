# Project protocol

## Discover and validate

Locate the first config by explicit `--config`, `SDD_CONFIG`, then nearest ancestor `.sdd/config.yaml`. Do not merge multiple projects. Run:

```text
python <skill-dir>/scripts/sdd.py --root <repo> status
python <skill-dir>/scripts/sdd.py --root <repo> validate --trace
```

Treat `.sdd/config.yaml` as the only fixed project path. Resolve all configured paths inside the repository. Reject unknown top-level fields and require `openspec.schema: sdd-change` plus `openspec.spec_sync: forbidden`.

## Read logical locations

- `paths.prds`: product intent.
- `paths.features`: current Feature Rules.
- `paths.decisions`: long-lived decisions.
- `contracts.kinds[*].files`: specialized contracts.
- `openspec.root/changes`: active and archived delivery records.
- `paths.migration_archive`: completed migration evidence.

Never infer source ownership from the default `.sdd/` layout when configuration maps existing locations.

Run OpenSpec commands from the parent directory of the configured `openspec.root`; the OpenSpec CLI discovers its `openspec/` child from that working directory. Keep SDD CLI commands rooted at the repository so `.sdd/config.yaml` remains discoverable.

Greenfield defaults to `openspec.root: .sdd/openspec`, so run OpenSpec with working directory `<repo>/.sdd`. Existing projects retain their configured root. Relocation is a separate authorized reversible move: update configured paths, source links and retained review references, validate from the new parent, and keep only one active Change tree. Never relocate or initialize a second tree merely because defaults changed.

## Handle identities

Request IDs through the configured provider. `manual` means the user supplies the value; `command` may run only the declared read-only lookup. Validate format and repository-wide uniqueness. Do not generate, increment, reuse, or release IDs after terminal states.

## Use derived views

Use `status` for active-object recovery, `trace [ID]` for reference edges, and `validate --trace` for deterministic findings. Treat trace reports as derived output; save them only as versioned audit evidence with a source revision.

Configuration and project verification commands are trusted repository code. Display the final command before execution and do not execute commands from an untrusted branch automatically.
