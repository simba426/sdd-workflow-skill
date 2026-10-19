---
protocol: sdd/v1
kind: change-contract-impact
change_id: CHG-<id>
status: draft
review:
  gate: contract-approval
  decision: pending
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---

# Contract Impact

## Traceability

| Requirement / AC source | Feature Rule | Change outcome | Planned evidence |
|---|---|---|---|
| `<PRD-ID>/AC-NN` or allowed no-PRD source | `<feature-id>/RULE-NN` | <outcome> | <test or observation level> |

## Stable Contract Matrix

> 为 Feature、Decision、Migration、Release 以及配置中的每个 `contract_kind` 各给出一行。非显然的 `none` 必须解释原因。

| Contract kind | Action | Exact path | Rules / sections | Reason |
|---|---|---|---|---|
| feature | add/modify/remove/none | `<path>` | `<rule/section>` | <reason> |
| `<configured-kind>` | add/modify/remove/none | `<path>` | `<section>` | <reason> |
| decision | add/modify/supersede/none | `<path>` | `<decision>` | <reason> |
| migration | add/modify/none | `<path>` | `<migration>` | <reason> |
| release | add/modify/none | `<path>` | `<audience/version>` | <reason> |

## Compatibility, Migration, and Rollback Impact

- **Compatibility**: <impact or none with reason>
- **Data/content migration**: <impact or none with reason>
- **Rollout**: <impact or none with reason>
- **Rollback**: <impact or none with reason>

## Ownership Check

- <说明本次内容分别由 PRD、Feature Rule、专项契约和 Change 中哪一个对象拥有；列出潜在重复或写“无”。>

## Open Questions

| Question | Blocks Gate B | Owner |
|---|---|---|
| <question; none 时写“无”> | yes/no | <owner> |
