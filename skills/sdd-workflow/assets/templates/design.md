---
protocol: sdd/v1
kind: change-design
change_id: CHG-<id>
status: draft
design_required: true | false
extensions: {}
---

# Design

## Design Requirement

- **Required**: yes/no
- **Reason**: <cross-module, security, performance, migration, dependency, trade-off, or simple implementation>

> `Required: no` 时保留本节、Dependency and Tool Changes 和 Open Questions，删除其余空章节。

## Dependency and Tool Changes

| Name / Version | Action | Purpose / Necessity | Runtime / Config / Deployment / Permissions / Cost Impact | Verification |
|---|---|---|---|---|
| <library, SDK, development tool, or external service; unchanged: None> | add / upgrade / replace | <why existing capabilities are insufficient> | <relevant effects> | <observable check> |

## Technical Context

<只写理解方案所需的当前技术状态和约束；产品动机引用 Proposal。>

## UI Design (when affected)

<UI-enabled 项目在 extensions.ui 声明 impact、contract_refs、preview_refs；无影响用 impact: none 和 reason。遵循 references/ui-workflow.md。>

- **Current foundation / reuse**: <现有 UI 契约、共享组件及复用规则>
- **Proposed direction and rationale**: <选定方案、取舍、通用规则变化与局部例外；精确规范变化引用 Contract Impact>
- **Viewable previews**: <入口、支持文件及 SHA-256 在 extensions.ui.preview_refs；新页面/主要交互/共享风格变化必需>
- **States and viewports**: <按 sdd-workflow 应用开发规范记录相关 UI 状态、目标视口和范围来源>
- **Verification plan**: <按 sdd-workflow 应用开发规范选取目标视口内的 UI 验证项，引用 Tasks>

## Decisions

### Decision 1：<Title>

- **Choice**: <selected approach>
- **Why**: <reason>
- **Alternatives**: <alternatives and rejection reasons>
- **Affected contracts**: <exact refs>

## Interfaces and Data Flow

<只描述非显然的模块 Interface、数据流、事务或信任边界。>

## Risks and Mitigations

| Risk | Impact | Mitigation | Verification |
|---|---|---|---|
| <risk> | <impact> | <mitigation> | <evidence plan> |

<!-- 可选。只有实际执行过的对抗审阅才保留下一行；未审阅则删除整行，不构成 Gate 缺口。 -->
<!-- - **Adversarial review**: <reviewer/tool, date, each verified finding citing AC/RULE, or "no verified findings"> -->

## Migration and Rollback

- **Migration**: <none or approach>
- **Rollback**: <approach>

## Open Questions

| Question | Blocks Tasks | Owner |
|---|---|---|
| <question; none 时写“无”> | yes/no | <owner> |
