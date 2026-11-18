---
protocol: sdd/v1
kind: contract-impact
change_id: CHG-<id>
status: draft
review:
  gate: delivery-planning-approval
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

## Proposed Contract Changes

<写出本次拟议的精确契约变化，供 Gate B 审阅；设计取舍引用 Design。按适用范围包含表用途和变更 DDL、核心接口定义、核心规则/状态及跨模块交互。未变更细节引用现有契约，不复制；不适用时简述原因。批准后由 Tasks 更新对应稳定契约。>

## Compatibility, Migration, and Rollback Impact

- **Compatibility**: <impact or none with reason>
- **Data/content migration**: <impact or none with reason>
- **Rollout**: <impact or none with reason>
- **Rollback**: <impact or none with reason>

## Ownership Check

- <说明本次内容分别由 PRD、Feature Rule、专项契约和 Change 中哪一个对象拥有；列出潜在重复或写“无”。>

## Delivery Planning Approval Scope

- **Design**: `design.md` — <方案、取舍、依赖/工具及其影响>
- **UI (when affected)**: <UI 契约变化、Design 中可查看方案及全部影响决策的预览文件，与其余规划一起批准；不适用时删除此项>
- **Tasks**: `tasks.md` — <实施顺序、验证、发布与回滚>
- Gate B 一次批准本文件中的契约变化及关联 Design / Tasks 的实施范围；批准记录与三份文件的审阅指纹保存在 `review`，不再单独审批实施授权。

## Open Questions

| Question | Blocks Gate B | Owner |
|---|---|---|
| <question; none 时写“无”> | yes/no | <owner> |
