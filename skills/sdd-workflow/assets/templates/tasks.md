---
protocol: sdd/v1
kind: change-tasks
change_id: CHG-<id>
status: draft
extensions: {}
---

# Tasks

> 每个 checkbox 描述一个可观察结果，并在同一行给出 Verify 条件。Archive 不作为实施 Task。

> 契约变化和本实施计划由 `contract-impact.md` 的 Gate B 一次批准，无独立实施授权 Gate。线上人工验证替代本地验证时，先在 Evidence 记录替代依据及用户接受的例外，再按实际 Verify 结果或已批准的替代条件标记完成。

## 1. Stable Contracts

- [ ] 1.1 <更新 Contract Impact 中列出的稳定契约> Verify: <path/reference validation command or observable review result>
- [ ] 1.2 <完成契约结构和追溯校验> Verify: <command and expected result>

## 2. Implementation Groups

- [ ] 2.1 <实现一个内聚行为及其测试> Verify: <focused command and expected result>
- [ ] 2.2 <实现下一个内聚行为及其测试> Verify: <focused command and expected result>

<!-- 可选并行分组，仅在本节使用。默认不标记，未标记的分组保持顺序执行。
### Group 2.A: <可观察结果>
- Parallel: independent
- Files: `src/export/**`, `tests/export/**`
- [ ] 2.A.1 <结果> Verify: <command and expected result>
并行分组的 Files 不得重叠。第 1 节契约任务不能并行。增删该标记属于 Gate B 范围变化。
-->

## 3. Derived Artifacts

- [ ] 3.1 <从稳定契约重新生成或同步派生产物；不适用时删除本项> Verify: <drift or generation command>

## 4. Integrated Verification

- [ ] 4.1 <运行受影响测试和项目守卫> Verify: <commands and expected results>
- [ ] 4.2 <完成 AC / Rule / Evidence 覆盖> Verify: <traceability command or review result>
- [ ] 4.3 <填写 Evidence 和实际 Delivery Refs> Verify: <evidence validation command>

## Notes

- <实施中不改变正式范围的任务说明；范围或 AC 变化必须返回 PRD。>
