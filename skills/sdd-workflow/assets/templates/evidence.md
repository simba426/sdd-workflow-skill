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
  accepted_exceptions: []
extensions: {}
---

# Verification Evidence

## Acceptance and Rule Coverage

| PRD AC / source | Feature Rule | Evidence entries | Result |
|---|---|---|---|
| `<PRD-ID>/AC-NN` or allowed source | `<feature-id>/RULE-NN` | `EV-01` | pending/passed/failed/blocked |

<!-- 可选：extensions.verification.agent_skills 中的技能运行也使用 EV 条目。Entry 写技能路径；失败的自动检查保持 failed。 -->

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
- **Environment**: <online environment and deployed version for online acceptance>
- **Result**: pending | passed | failed | blocked
- **Evidence reference**: <screenshot, recording, log, or none>

## Blockers and Accepted Exceptions

> UI 变更使用上述 EV 记录实际页面版本、目标视口/状态、与 Gate B 预览及 UI 契约的对比、关键交互/键盘/可访问性和适用性能结果；默认仅验收桌面/宽屏，明确要求时才加入窄屏，未要求的窄屏检查不记为验证缺口；构建通过不能替代 UI 验证。无 UI 影响时删除本提示。

| Evidence | Blocker or exception | Owner | Unblock / acceptance condition | Decision ref |
|---|---|---|---|---|
| <EV-ID> | <description; none 时写“无”> | <owner> | <condition> | <ref> |

允许用户在确认线上人工验收完成后，明确接受未执行或未通过的本地验证并批准 Gate C 归档。本地结果保持 failed/blocked；另建 passed 的线上人工 EV，记录验证人、带时区时间、线上环境/版本、步骤、观察结果及覆盖的 AC/Rule。人工对当前版本的明确陈述可以作为证据，无须强制截图。

每个被接受的本地验证例外写入 `archive_review.accepted_exceptions`：`local_evidence`（EV-ID）、`online_evidence`（EV-ID）、`reason`、`owner`。接受人、时间和明确批准来源使用同一 `archive_review` 记录。未完成实施、缺失线上验收、已知功能漂移或协议校验错误不能由本地验证例外替代。

## Delivery References

- **Issue / Incident**: <ref or none>
- **Pull Request**: <ref or pending>
- **Commit**: <ref or pending>
- **Release**: <ref or none>

## Final Verification Summary

- **Tasks complete**: yes/no
- **Accepted local verification exceptions**: none/<local EV → online EV, reason and approval ref>
- **Traceability valid**: yes/no
- **Contract drift**: none/<findings>
- **Required checks**: passed/failed/blocked
- **OpenSpec strict validation**: passed/failed
- **Second source of truth check**: passed/failed
- **Archive readiness**: ready/not-ready
