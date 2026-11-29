# AGENTS — SDD Workflow Skill

本仓库维护通用 `sdd-workflow` Skill，以及可选的 `sdd-pstack` 胶水 Skill。不承载任何业务项目的稳定契约、迁移结果或个人私有习惯。

## 修改边界

- `skills/sdd-workflow/` 是可安装产物；保持项目与个人无关，不写入业务仓库路径、真实 PRD/CHG/MIG 编号、凭据、本机用户路径或组织规则。
- 个人协作习惯与私有开发规范通过仓库外的用户 Profile（`scripts/user_profile.py`）接入，不提交进本仓库。
- `skills/sdd-pstack/` 只在已安装 pstack 时选择工程方法。它不拥有 PRD、契约、Gate 或 Evidence，不写入业务路径或真实编号。
- `tests/sdd_workflow/` 是确定性测试与 blind Forward Test 基建；隐藏 oracle 不得进入 agent prompt。
- 行为变化必须同时更新对应测试；安全 case 必须 100% 通过。
- OpenSpec 只承载 Change 交付记录，禁止生成第二份稳定契约真源。

## 提交前验证

```bash
python -m ruff check skills/sdd-workflow/scripts tests/sdd_workflow skills/sdd-workflow/assets/application/template/backend
python -m pytest tests/sdd_workflow -q
# 若宿主提供 skill-creator 校验脚本（默认 CODEX_HOME=~/.codex）：
python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" skills/sdd-workflow
python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" skills/sdd-pstack
```

安装验证必须使用隔离目标，确认目标不存在后再复制 `skills/sdd-workflow`，并至少验证 Skill schema、CLI、Greenfield 初始化、用户 Profile CLI、应用脚手架和 OpenSpec `sdd-change` schema。
