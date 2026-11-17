# Verification, archive, and audit

## Build Evidence

Use stable `EV-NN` entries. For each critical AC and Rule record scenario/entry, command or manual steps, environment, offset timestamp, `passed|failed|blocked`, and evidence reference. A blocked entry names the release condition and owner. Store runtime results only in `evidence.md`.

Compute the verification plan from Change type/risk, affected contract validators, and configured commands. Display commands before running them. Record failures faithfully; do not convert them to passes because a fix seems obvious.

## Evaluate Gate D

Require completed Tasks, critical AC/Rule coverage, project guards, OpenSpec strict validation, no known contract/implementation drift, actual delivery references, and resolved or authorized blockers. Run:

```text
python <skill-dir>/scripts/sdd.py --root <repo> validate --trace
python <skill-dir>/scripts/sdd.py --root <repo> trace <CHG-ID>
```

If configured, prepare a Gate D review using [gate-review.md](gate-review.md) and require explicit archive approval naming the complete Change ID. Fetch current OpenSpec archive instructions immediately before archiving. Archive the full Change without spec sync, then verify the active copy is gone, the archive copy is unique, and stable contracts remain outside `openspec/specs/`.

## Audit without mutation

For status, traceability, or drift requests, run `status`, `trace`, and `validate --trace`; inspect declared project validators without executing untrusted commands. Report Findings with stable code, severity, artifact, reference, and remediation. Keep generated trace reports transient unless the user requests versioned audit evidence.
