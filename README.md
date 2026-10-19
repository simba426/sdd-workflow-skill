# SDD Workflow Skill

通用、可追溯的 Spec-driven Development Skill，覆盖 Greenfield 初始化、既有规范迁移、PRD 审批、OpenSpec Change、契约优先实施、验证与归档。

## 环境

- Python 3.11+
- OpenSpec CLI 1.14.1
- Python 依赖见 `skills/sdd-workflow/scripts/requirements.txt`

开发依赖：

```powershell
python -m pip install -r requirements-dev.txt
```

## 安装

将 `skills/sdd-workflow` 完整复制到 `$CODEX_HOME/skills/sdd-workflow`。目标目录已存在时停止，由使用者明确选择升级或另一个目标；安装流程不得覆盖已有 Skill。

发布到 GitHub 后，也可以使用 Codex `skill-installer` 从仓库的 `skills/sdd-workflow` 路径安装。

## 验证

```powershell
python -m ruff check skills/sdd-workflow/scripts/sdd.py tests/sdd_workflow
python -m pytest tests/sdd_workflow -q
python C:\Users\XZN1WX\.codex\skills\.system\skill-creator\scripts\quick_validate.py skills/sdd-workflow
```

Forward Test 的 case、fixture builder 与 scorecard schema 位于 `tests/sdd_workflow/`。运行产物保存在其 `results/` 下且不提交。
