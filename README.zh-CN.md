# SDD Workflow Skill

[English](README.md) | **简体中文**

面向 **Claude Code**、**Codex**、**Cursor** 与 **Antigravity** 的通用 **Spec-Driven Development（SDD）** 工作流 Skill。它用可持久化的 PRD、单一真源契约、OpenSpec Change 和可验证 Evidence 代替不可追溯的临时对话计划，让新需求、功能迭代、缺陷修复与重大工程变更都能从产品意图一路追溯到最终交付。

日常代码维护在项目策略允许时直接修改与验证，免去 PRD/CHG 负担；新项目可选生成内置 **三套结构化设计方向 + 亮暗双模式 + 主题画廊** 的 **Vue 3 + FastAPI** 应用骨架；同时支持通过仓库外的**可插拔私有用户 Profile** 将本地各 Agent 的长期记忆脱敏浓缩并接入，不把个人习惯混入开源或团队仓库。

```text
PRD / REQ / AC
      ↓
Feature Rule → API / Data / UI / Event 等专项契约
      ↓
OpenSpec Change：Proposal → Contract Impact → Design → Tasks → Evidence
      ↓
实现 / 测试 / 交付引用 → Archive
```

---

## 目录

- [为什么使用它](#为什么使用它)
- [工作原理](#工作原理)
- [环境要求](#环境要求)
- [安装](#安装)
- [可选：可插拔用户 Profile 与本地记忆浓缩](#可选可插拔用户-profile-与本地记忆浓缩)
- [可选：内置 UI 设计系统与主题画廊](#可选内置-ui-设计系统与主题画廊)
- [可选：`sdd-pstack` 胶水 Skill](#可选sdd-pstack-胶水-skill)
- [快速开始](#快速开始)
- [初始化新项目](#初始化新项目)
- [接入已有项目（Brownfield）](#接入已有项目brownfield)
- [UI 设计与契约治理](#ui-设计与契约治理)
- [从 PRD 到归档的完整流程](#从-prd-到归档的完整流程)
- [常见变更如何进入流程](#常见变更如何进入流程)
- [状态恢复、追溯与审计](#状态恢复追溯与审计)
- [安全边界](#安全边界)
- [项目结构](#项目结构)
- [开发与验证](#开发与验证)
- [开源协议与致谢](#开源协议与致谢)

---

## 为什么使用它

常规对话式开发容易把需求澄清、方案取舍和审批结论留在聊天记录里。`sdd-workflow` 将工作流状态固化在仓库正式 artifact 中，任何新的 Agent 或协作者仅凭 Git 仓库即可恢复一致状态：

- **标准产品输入**：通过按信息充分度推进的 PRD workshop 固化问题、目标用户、范围/非目标、边界、REQ、可测试 AC 与关键场景；上下文充分时一次生成可评审草稿。
- **单一契约真源**：OpenSpec 仅记录交付过程；当前业务规则与专项契约保存在项目配置声明的位置，严禁向 `openspec/specs/` 同步第二份契约。
- **三道人工 Gate（A / B / C）**：Gate A 批准产品意图；Gate B 一次批准契约影响、Design、UI 预览与 Tasks；Gate C 批准验证证据与归档。Agent 不能替用户批准任何 Gate。
- **Brownfield 安全迁移**：先扫描哈希、人工语义分类、候选树独立验证，确认源文件零漂移后再显式切换。
- **日常维护免负担**：不改变业务意图与稳定契约的常规维护直接执行代码修改与验证，不制造多余文档。

---

## 工作原理

| Artifact | 负责内容 | 不负责内容 |
|---|---|---|
| **PRD** | 问题、用户、范围、REQ、AC、关键场景 | 技术设计、代码任务、执行结果 |
| **Feature Rule** | 当前业务行为与边界 | 产品背景、一次性交付计划 |
| **专项契约** | API、数据、UI、事件、部署等精确结构 | 重复描述产品意图 |
| **OpenSpec Change** | `proposal` → `contract-impact` → `design` → `tasks` → `evidence` | 第二份当前态业务契约 |
| **Git / Archive** | 历史沿革与已完成交付 | 当前有效行为说明 |

```mermaid
flowchart LR
    A["PRD Workshop"] --> GA{"Gate A（产品批准）"}
    GA --> P["Proposal"]
    P --> C["Contract Impact"]
    C --> D["Design"]
    D --> T["Tasks"]
    T --> GB{"Gate B（契约 + 实施计划）"}
    GB --> I["契约优先实施"]
    I --> E["Evidence"]
    E --> GC{"Gate C（验证 + 归档）"}
    GC --> R["Archive"]
```

确定性 CLI [`scripts/sdd.py`](skills/sdd-workflow/scripts/sdd.py) 负责初始化、状态推导、协议与追溯校验、维护路径判定与迁移哈希核验；Agent 负责需求澄清、语义判断、组织三段式审阅稿并配合人工完成 Gate。

---

## 环境要求

- **Python** 3.11+（`python -m pip install -r skills/sdd-workflow/scripts/requirements.txt`）
- **OpenSpec CLI** `1.14.1`（`npm install -g @fission-ai/openspec@1.14.1`）
- **Git**（建议配置 `user.name` 与 `user.email`）
- **Node.js** 22.12+（仅在生成并运行可选 Vue 3 应用骨架时需要）

---

## 安装

将 `skills/sdd-workflow` 复制到对应 Agent 宿主的 Skills 目录。复制前始终检查目标不存在，防止静默覆盖本地已有配置：

```bash
# Codex ($CODEX_HOME/skills 或 ~/.codex/skills)
target="${CODEX_HOME:-$HOME/.codex}/skills/sdd-workflow"
test ! -e "$target" && cp -R skills/sdd-workflow "$target"

# Claude Code (~/.claude/skills)
target="$HOME/.claude/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"

# Cursor (.cursor/skills 或 ~/.cursor/skills)
target="$HOME/.cursor/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"

# Antigravity (~/.gemini/config/skills)
target="$HOME/.gemini/config/skills/sdd-workflow"
test ! -e "$target" && mkdir -p "$(dirname "$target")" && cp -R skills/sdd-workflow "$target"
```

---

## 可选：可插拔用户 Profile 与本地记忆浓缩

用户 Profile 是存放在 Skill 目录之外的私有目录，用于承载个人协作习惯、默认回复语言、私有工程规范以及应用脚手架模板覆盖层。查找顺序：`--profile` > `SDD_PROFILE` > `$XDG_CONFIG_HOME/sdd-workflow/profile` > `~/.config/sdd-workflow/profile`。

**优先级边界**：用户当次明确指令 > 项目 `AGENTS.md` / `.sdd` 配置 / SDD Gate > 用户 Profile。Profile 不增加 Gate、不拥有任何 SDD 产物，也不会被当作审批结论；未配置时原有流程完全不变。

```bash
# 1. 查看当前生效的 Profile 索引（未配置时输出 null）
python skills/sdd-workflow/scripts/user_profile.py show

# 2. 只读扫描并脱敏本地 Claude Code / Codex / Cursor / Antigravity 长期记忆与规则
python skills/sdd-workflow/scripts/user_profile.py collect --source all --output /tmp/sdd-memory-staging

# 3. 校验手工编写或浓缩生成的 Profile 草稿（含体积预算、权限边界、脱敏与规则结构）
python skills/sdd-workflow/scripts/user_profile.py --profile /tmp/sdd-profile-draft validate --distilled

# 4. 安装到不存在或为空的目标目录（严禁覆盖已有 Profile）
python skills/sdd-workflow/scripts/user_profile.py install --from /tmp/sdd-profile-draft --distilled
```

- **首批内置记忆源**：
  - `claude`：`~/.claude/CLAUDE.md`、`~/.claude/rules/`、`~/.claude/projects/*/memory/`
  - `codex`：`$CODEX_HOME/AGENTS.override.md`、`AGENTS.md`、`memories/`
  - `cursor`：`~/.cursor/rules/`（工作区规则需显式传 `--workspace`；存储在应用数据库/账号中的 User Rules 与 Memories 可导出为文件后通过 `--source path:<file>` 传入）
  - `antigravity`：`~/.gemini/GEMINI.md`、`~/.gemini/config/rules/`、`~/.gemini/antigravity/knowledge/`
- **确定性本地脱敏**：在写入暂存包前自动脱敏私钥、API Key / GitHub / Slack / Bearer Token、URL 内嵌密码、非回环 IPv4 地址以及系统用户主目录路径，并输出脱敏统计。
- **Agent 审阅式浓缩**：按照 [`profile-distill.md`](skills/sdd-workflow/references/profile-distill.md)，Agent 只读取脱敏暂存包，按情境归类、跨工具去重并暴露冲突项、剥离单项目私有事实、改写为含“原因 + 不适用边界 + 来源哈希”的规则草稿，**经你人工审阅确认后**才执行 `install`。最小示例见 [`examples/profile/`](examples/profile/)。

---

## 可选：内置 UI 设计系统与主题画廊

使用 [`scripts/scaffold.py`](skills/sdd-workflow/scripts/scaffold.py) 生成 **Vue 3 + TypeScript + Vite + Element Plus + FastAPI** 应用骨架时，默认包含中性 RFC 9457 Problem Details 接口契约（可通过个人 Profile 的 `standards` 与 `scaffold_overlay` 替换为自有响应规范）、**三层语义 Token 架构**、通过 WCAG AA（≥ 4.5:1）校验的**亮/暗双模式**、**14 个可复用 Vue 3 组件**与 **6 个标准示例路由**（概览仪表盘、发布列表、发布详情、新建表单、系统设置、四态规范页）：

| 设计方向 (`--theme`) | 默认模式 | 导航骨架与视觉几何 | 设计参考 |
|---|---|---|---|
| `mono`（**极简命令台**） | `dark` | 60px 左侧图标轨道 + 48px 命令顶栏、1px 发丝边框、零阴影平面分层、6px 锐利圆角、36px 高密度行高 | Linear、Vercel Dashboard |
| `soft`（**柔和工作台**） | `light` | 248px 可折叠分组侧栏 + 暖石底色上悬浮的 18px 圆角内嵌白板画布、柔和环境阴影、52px 舒展行高 | Notion、Arc、Apple Settings |
| `vivid`（**品牌企业台**） | `light` | 56px 深海蓝顶部主导航栏 + 次级上下文路径栏（无常驻左侧栏）、8px 规整圆角、44px 斑马纹企业宽表 | Stripe Dashboard、Ant Design Pro |

```bash
# 生成独立主题画廊预览应用（在 /gallery 并排对比三套方向，并在任意示例页实时切换方向与亮/暗模式）
python skills/sdd-workflow/scripts/scaffold.py --output ./ui-gallery-preview --name sdd-gallery --preview

# 生成正式业务应用骨架（仅保留所选方向的纯净代码，不含画廊或切换器）
python skills/sdd-workflow/scripts/scaffold.py --output ./my-app --name my-app --theme mono
```

Token 分层、组件职责与扩展规范详见 [`design-system.md`](skills/sdd-workflow/references/design-system.md)。

---

## 可选：`sdd-pstack` 胶水 Skill

[`skills/sdd-pstack/`](skills/sdd-pstack/) 是可选安装的胶水 Skill，用于将 `sdd-workflow` 与 **Lauren Tan（`poteto`）** 创建的 [**`pstack`**](https://github.com/cursor/plugins/tree/main/pstack) 工程方法体系（如 `poteto-mode`、`interrogate`、`arena`、`architect`、`blast-radius`、`tdd`、`unslop`、`statechart`、`create-verification-skill` 及 `principle-*`）衔接起来。它只在 `sdd-workflow` 已允许的步骤内选择工程方法，不拥有 PRD、契约、Gate 或 Evidence，也不增加审批点。另一个账号或宿主中的安装不能当作当前宿主已安装；未安装时原有 SDD 流程不变。

---

## 快速开始

推荐通过对话调用 Skill，而不是手工编写协议元数据：

```text
使用 $sdd-workflow 检查当前项目状态，并告诉我下一步允许执行什么。
使用 $sdd-workflow 初始化当前项目的 SDD。
使用 $sdd-workflow 梳理“批量导出”需求，PRD 编号为 PRD-1001。
使用 $sdd-workflow 基于已批准的 PRD-1001 创建 Change CHG-1001。
使用 $sdd-workflow 审计当前追溯关系和契约漂移。
use $sdd-workflow 将我本地的 Agent 记忆浓缩为个人 Profile 供我审阅。
```

---

## 初始化新项目

确认 OpenSpec 精确版本（如 `1.14.1`）、项目语言、时区、ID 来源与专项契约路径后初始化：

```bash
python skills/sdd-workflow/scripts/sdd.py --root <repo> init \
  --openspec-version 1.14.1 \
  --language zh-CN \
  --timezone Asia/Shanghai \
  --contract-kind "api=.sdd/contracts/api/**/*.md" \
  --contract-kind "ui=.sdd/contracts/ui/**/*.md"

python skills/sdd-workflow/scripts/sdd.py --root <repo> status
python skills/sdd-workflow/scripts/sdd.py --root <repo> validate --trace
(cd <repo>/.sdd && openspec schema validate sdd-change)
```

---

## 接入已有项目（Brownfield）

已有文档或代码的项目先由 Skill 做只读评估，从三种接入路径中择一：

| 方式 | 适用条件 | 结果 |
|---|---|---|
| **Greenfield** | 没有既有规范文档 | 创建全新的 `.sdd` 与 OpenSpec 结构 |
| **路径映射** | 既有规范已具备稳定 ID、状态、Rule owner 与完整引用 | 在 `.sdd/config.yaml` 直接映射既有路径，不复制第二份文件 |
| **受控迁移** | 任一映射条件不满足 | `migrate inventory` → `migrate plan` → 逐文件语义确认 → 候选树校验 → `migrate verify-source` 无漂移后经人工批准切换 |

---

## UI 设计与契约治理

UI 工作复用既有 **Gate A / B / C**，不新增独立 UI Gate：

- 可选检查或从上游安装外部 UI/框架辅助 Skill（`ui-ux-pro-max`、`frontend-design`、`vue-best-practices`、`vercel-react-best-practices`）：
  ```bash
  python skills/sdd-workflow/scripts/ui.py --root <repo> --ui-stack auto check
  python skills/sdd-workflow/scripts/ui.py --root <repo> --ui-stack vue install --dest <host-skills-dir>
  ```
- 在 Change 的 `design.md` 中声明 `extensions.ui.impact`（`none` / `local` / `new-page` / `interaction` / `shared`），对需要可视化评审的改动绑定预览入口与支持资产的 SHA-256，纳入统一 Gate B 审批。详见 [`ui-workflow.md`](skills/sdd-workflow/references/ui-workflow.md) 与 [`ui-contract.md.tmpl`](skills/sdd-workflow/assets/templates/ui-contract.md.tmpl)。

---

## 从 PRD 到归档的完整流程

1. **PRD workshop**：收敛范围、边界、REQ、AC 与场景，生成 `in-review` 草稿及三部分人类阅读稿（**1. 本次批准范围；2. 核心行为与变化；3. 方案、影响与问题**，详见 [`gate-review.md`](skills/sdd-workflow/references/gate-review.md)）。
2. **Gate A（批准产品意图）**：使用包含完整 ID 的明确指令（如 `批准 PRD-1001`）。获批 PRD 的规范内容保持不可变；后续产品意图变化通过 successor PRD 表达。
3. **Change 规划（`proposal` → `contract-impact` → `design` → `tasks`）**：按五制品依赖顺序连续生成并通过 OpenSpec strict 校验，披露依赖变化与契约影响。
4. **统一 Gate B**：一次批准契约变化、Design（含 UI 预览）与 Tasks（如 `批准 CHG-1001 的交付规划（契约变化及实施计划）`）。
5. **契约优先实施**：先更新 Feature Rule 与稳定专项契约，再修改业务代码与测试，逐项执行 Task 内联 `Verify:`。
6. **Evidence 与 Gate C 归档**：在 `evidence.md` 如实记录 `EV-NN` 验证结果（含经用户明确接受的线上人工验收例外），校验通过后由用户批准归档（`批准归档 CHG-1001`），确保 `openspec/specs/` 始终为空。

---

## 常见变更如何进入流程

| 变更类型 | 流程路径 |
|---|---|
| 新业务能力或验收标准（AC）变化 | PRD → Gate A → Change |
| 已批准 AC 范围内的功能迭代 | Change（引用原已批准 PRD） |
| 恢复既有 PRD/AC 或 Rule 要求的行为缺陷 | Bugfix Change（引用既有来源，不新建 PRD） |
| 不改变业务行为与稳定契约的格式、命名、局部重构、补日志 | 日常维护直改（`sdd.py maintenance-check`） |
| 重大架构调整、数据库迁移、部署拓扑、关键技术替换 | Change（记录具体 `no_prd_reason`，免 PRD） |

---

## 状态恢复、追溯与审计

```bash
python skills/sdd-workflow/scripts/sdd.py --root <repo> status
python skills/sdd-workflow/scripts/sdd.py --root <repo> status --subject CHG-1001
python skills/sdd-workflow/scripts/sdd.py --root <repo> validate --trace
python skills/sdd-workflow/scripts/sdd.py --root <repo> trace PRD-1001
```

---

## 安全边界

以下情况会立即停止状态推进（仍可完成安全的只读检查）：
- 缺少正式对象 ID，或存在多个活跃候选；
- ID、frontmatter、路径、引用或生命周期状态冲突；
- 受保护的阶段转换缺少对应 Gate A / B / C 明确批准（普通的“好的 / 继续 / 确认”绝不等同于 Gate 批准）；
- OpenSpec 缺失、版本不匹配、schema 非 `sdd-change`，或存在写入 `openspec/specs/` 的风险；
- 迁移存在 `Unknown` 分类、信息损失或源文件哈希变化；
- 验证未通过且无已声明的线上人工替代验收，或目标路径与未确认修改冲突。

---

## 项目结构

```text
skills/
├── sdd-workflow/                 # 核心可安装 SDD 工作流 Skill
│   ├── SKILL.md                  # 路由入口、Gate 规则与安全边界
│   ├── scripts/
│   │   ├── sdd.py                # 协议、状态、追溯与迁移确定性 CLI
│   │   ├── ui.py                 # UI 依赖检查与安装工具
│   │   ├── scaffold.py           # Vue 3 + FastAPI 设计系统脚手架生成器
│   │   └── user_profile.py       # 私有用户 Profile 解析、记忆脱敏收集与校验安装工具
│   ├── references/               # 按分支按需加载的流程与设计系统参考
│   └── assets/                   # 配置 Schema、模板、OpenSpec Schema 与三套方向应用资产
└── sdd-pstack/                   # 可选 pstack 胶水 Skill
examples/profile/                 # 最小可移植用户 Profile 示例
tests/sdd_workflow/               # 确定性端到端测试、脚手架/UI/Profile 测试与盲测基建
```

---

## 开发与验证

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt

.venv/bin/python -m ruff check skills/sdd-workflow/scripts tests/sdd_workflow skills/sdd-workflow/assets/application/template/backend
.venv/bin/python -m pytest tests/sdd_workflow -q
```

---

## 开源协议与致谢

- 本仓库基于 **[MIT License](LICENSE)** 开源（`Copyright (c) 2026 simba426`）。
- 第三方致谢与上游开源许可说明详见 **[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)**，包括：
  - **Lauren Tan（`poteto`）** 与 Cursor 团队开源的 **`pstack`**（`cursor/plugins`，MIT License），`skills/sdd-pstack` 基于其工程方法体系构建；
  - `ui-skills.json` 按需引用的上游开源 Skill：**`ui-ux-pro-max-skill`**（`nextlevelbuilder`，MIT License）、**`frontend-design`**（`anthropics/skills`，Apache License 2.0）、**`vue-best-practices`**（`vuejs-ai/skills`，MIT License）与 **`vercel-react-best-practices`**（`vercel-labs/agent-skills`，MIT License）。
