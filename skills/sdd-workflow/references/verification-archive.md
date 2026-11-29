# Verification, archive, and audit

## Build Evidence

Use stable `EV-NN` entries. For each critical AC and Rule record scenario/entry, command or manual steps, environment, offset timestamp, `passed|failed|blocked`, and evidence reference. A blocked entry names the release condition and owner. Store runtime results only in `evidence.md`.

Compute the verification plan from Change type/risk, affected contract validators, and configured commands. Display commands before running them. Record failures faithfully; do not convert them to passes because a fix seems obvious.

When `extensions.verification.agent_skills` lists a project verification skill, record its runs as described in [sdd-pstack](../../sdd-pstack/SKILL.md#verification-skill-evidence). `sdd.py` checks the extension's shape and does not run the skill.

For affected UI, use the verification scope in [ui-workflow.md](ui-workflow.md#scope-ui-checks) and record the results as described in [ui-workflow.md](ui-workflow.md#verify-and-accumulate). Apply the existing C policy and exception rules without another UI acceptance Gate.

## Evaluate Gate C

Require completed implementation, critical AC/Rule coverage, project guards, OpenSpec strict validation, no known contract/implementation drift, actual delivery references, and resolved or explicitly accepted verification blockers. Run:

```text
python <skill-dir>/scripts/sdd.py --root <repo> validate --trace
python <skill-dir>/scripts/sdd.py --root <repo> trace <CHG-ID>
```

Local tests or runtime checks need not all pass before archive when the user explicitly confirms online manual acceptance and accepts the corresponding gaps. First persist the user's account as a separate passed manual EV: verifier, offset timestamp, deployed environment/version, procedure, observed result and covered AC/Rules. A precise user statement is evidence; do not require screenshots or rerun a production check solely to replace it. Ask only for missing facts needed to identify what was actually verified. Keep the local EV failed/blocked; never report it as passed or change failed counters.

Record each exception in `archive_review.accepted_exceptions` with `local_evidence`, `online_evidence`, `reason` and `owner`. The archive decision's actor/time/source records the human acceptance. Show residual risk and follow-up in Evidence and the review. Verification-only Tasks may be checked against this explicitly accepted substitute; implementation Tasks must actually be complete. Human acceptance does not waive malformed protocol/trace data, missing source ownership, spec-sync prohibition, unimplemented scope, or known functional/contract drift.

If configured, prepare a Gate C review using [gate-review.md](gate-review.md) and accept archive approval under the [approval rules](../SKILL.md#preserve-human-decisions). When local gaps exist, require human acceptance even if ordinary archive confirmation is `none`. An instruction such as `线上已按所列场景人工验收完成，接受 EV-01 的本地验证缺口，批准归档 CHG-123` can confirm evidence, accept the exception and approve archive in one turn; do not introduce another Gate or ask again once the facts are sufficient. Fetch current OpenSpec archive instructions immediately before archiving. Archive the full Change without spec sync, then verify the active copy is gone, the archive copy is unique, and stable contracts remain outside the configured OpenSpec `specs/` directory.

## Audit without mutation

For status, traceability, or drift requests, run `status`, `trace`, and `validate --trace`; inspect declared project validators without executing untrusted commands. Report Findings with stable code, severity, artifact, reference, and remediation. Keep generated trace reports transient unless the user requests versioned audit evidence.
