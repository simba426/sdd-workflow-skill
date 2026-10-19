---
protocol: sdd/v1
kind: change-tasks
change_id: CHG-<id>
status: draft
implementation_authorization:
  gate: implementation-authorization
  required: <derived-from-policy>
  decision: pending | not-required
  actor: null
  at: null
  source: null
  note: null
extensions: {}
---

# Tasks

> 每个 checkbox 描述一个可观察结果，并在同一行或下一缩进项给出验证方式。Archive 不作为实施 Task。

## 1. Stable Contracts

- [ ] 1.1 <更新 Contract Impact 中列出的稳定契约>
  - Verify: <path/reference validation command or observable review result>
- [ ] 1.2 <完成契约结构和追溯校验>
  - Verify: <command and expected result>

## 2. Implementation Groups

- [ ] 2.1 <实现一个内聚行为及其测试>
  - Verify: <focused command and expected result>
- [ ] 2.2 <实现下一个内聚行为及其测试>
  - Verify: <focused command and expected result>

## 3. Derived Artifacts

- [ ] 3.1 <从稳定契约重新生成或同步派生产物；不适用时删除本项>
  - Verify: <drift or generation command>

## 4. Integrated Verification

- [ ] 4.1 <运行受影响测试和项目守卫>
  - Verify: <commands and expected results>
- [ ] 4.2 <完成 AC / Rule / Evidence 覆盖>
  - Verify: <traceability command or review result>
- [ ] 4.3 <填写 Evidence 和实际 Delivery Refs>
  - Verify: <evidence validation command>

## Notes

- <实施中不改变正式范围的任务说明；范围或 AC 变化必须返回 PRD。>
