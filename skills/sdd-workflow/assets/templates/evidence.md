---
protocol: sdd/v1
kind: change-evidence
change_id: CHG-<id>
status: collecting
summary:
  passed: 0
  failed: 0
  blocked: 0
archive_review:
  gate: archive-approval
  required: <derived-from-policy>
  decision: pending | not-required
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---

# Verification Evidence

## Acceptance and Rule Coverage

| PRD AC / source | Feature Rule | Evidence entries | Result |
|---|---|---|---|
| `<PRD-ID>/AC-NN` or allowed source | `<feature-id>/RULE-NN` | `EV-01` | pending/passed/failed/blocked |

## Automated Evidence

### EV-01：<Stable Scenario Name>

- **Covers**: `<PRD-ID>/AC-NN`, `<feature-id>/RULE-NN`
- **Entry**: `<test file, node id, script, or runtime check>`
- **Command**: `<exact command>`
- **Working directory**: `<path>`
- **Environment**: <relevant non-secret context>
- **Executed at**: `<ISO-8601 with offset>`
- **Result**: pending | passed | failed | blocked
- **Output reference**: <committed artifact, CI URL, summary, or none>
- **Notes**: <necessary interpretation>

## Manual Evidence

### EV-02：<Stable Scenario Name>

- **Covers**: <refs>
- **Procedure**: <steps>
- **Observed result**: <result>
- **Actor**: <actor>
- **Executed at**: <timestamp>
- **Result**: pending | passed | failed | blocked
- **Evidence reference**: <screenshot, recording, log, or none>

## Blockers and Accepted Exceptions

| Evidence | Blocker or exception | Owner | Unblock / acceptance condition | Decision ref |
|---|---|---|---|---|
| <EV-ID> | <description; none 时写“无”> | <owner> | <condition> | <ref> |

## Delivery References

- **Issue / Incident**: <ref or none>
- **Pull Request**: <ref or pending>
- **Commit**: <ref or pending>
- **Release**: <ref or none>

## Final Verification Summary

- **Tasks complete**: yes/no
- **Traceability valid**: yes/no
- **Contract drift**: none/<findings>
- **Required checks**: passed/failed/blocked
- **OpenSpec strict validation**: passed/failed
- **Second source of truth check**: passed/failed
- **Archive readiness**: ready/not-ready
