# SDD Workflow Skill

面向 Codex 与 Cursor 的通用 Spec-driven Development（SDD）工作流 Skill。它用可持久化的 PRD、稳定契约、OpenSpec Change 和验证证据代替不可追溯的临时计划，让新需求、功能迭代、Bugfix 与工程变更都能从产品意图追溯到最终交付。

日常代码维护在项目策略允许时直接修改和验证，不生成 PRD/CHG。新项目还可以选择 Vue/FastAPI 应用模板与三种 UI 主题；已有项目仅初始化 SDD 时保持既有代码和技术栈。

核心追溯链：

```text
PRD / REQ / AC
      ↓
Feature Rule → API / Data / UI / Event 等专项契约
      ↓
OpenSpec Change：Proposal → Contract Impact → Design → Tasks → Evidence
      ↓
实现 / 测试 / 发布引用 → Archive
```

## 目录

- [为什么使用它](#为什么使用它)
- [工作原理](#工作原理)
- [环境要求](#环境要求)
- [安装](#安装)
- [可选：pstack](#可选pstack)
- [快速开始](#快速开始)
- [初始化新项目](#初始化新项目)
- [接入已有项目](#接入已有项目)
- [UI 设计与风格维护](#ui-设计与风格维护)
- [从 PRD 到交付的完整流程](#从-prd-到交付的完整流程)
- [常见变更如何进入流程](#常见变更如何进入流程)
- [状态恢复、追溯与审计](#状态恢复追溯与审计)
- [安全边界](#安全边界)
- [开发与验证](#开发与验证)

## 为什么使用它

常规对话式开发容易把需求澄清、开发计划和审批结论留在聊天记录里。`sdd-workflow` 将这些信息写入仓库内的正式 artifact，使任何新的 Agent 或团队成员都可以从 Git 恢复当前状态。

- **标准产品输入**：通过按信息充分度推进的 PRD workshop 固化用户、范围、边界、交互、REQ、AC 和关键测试场景；内容清楚时直接形成可评审草稿。
- **稳定追溯**：以稳定 ID 连接 PRD、Requirement、Acceptance Criteria、Feature Rule、专项契约、Change 与 Evidence。
- **契约优先**：先批准契约影响并更新当前态契约，再修改实现与测试。
- **可恢复执行**：工作流状态来自仓库 artifact，不依赖原始对话或 Plan Mode。
- **受控决策**：三个审批点为 A 产品、B 交付规划、C 验证与归档；Agent 可以起草、检查和报告，但不能替用户批准。
- **单一真源**：OpenSpec 只保存交付过程，稳定契约保存在项目配置声明的位置；禁止向 `openspec/specs/` 同步第二份当前契约。
- **Brownfield 安全迁移**：先扫描、哈希、分类和生成候选树，源文件变化或语义未确认时阻止切换。

## 工作原理

Skill 将职责分成五类 artifact：

| Artifact | 负责内容 | 不负责内容 |
|---|---|---|
| PRD | 问题、用户、范围、REQ、AC、关键场景 | 技术设计、代码任务、执行结果 |
| Feature Rule | 当前业务行为与边界 | 产品背景、一次性交付计划 |
| 专项契约 | API、数据、UI、事件、部署等精确结构 | 重复描述产品意图 |
| OpenSpec Change | Proposal、契约影响、设计、任务、Evidence、交付引用 | 第二份当前态业务契约 |
| Git / Archive | 历史与已完成交付 | 当前行为说明 |

完整生命周期由三个 Gate 约束：

```mermaid
flowchart LR
    A[PRD workshop] --> GA{Gate A\n产品批准}
    GA --> P[Proposal]
    P --> C[Contract Impact]
    C --> D[Design]
    D --> T[Tasks]
    T --> GB{Gate B\n契约与实施计划一起批准}
    GB --> I[契约优先实施]
    I --> E[Evidence]
    E --> GC{Gate C\n验证与归档批准}
    GC --> R[Archive]
```

OpenSpec Change 使用固定的五制品 DAG：

```text
proposal → contract-impact → design → tasks → evidence
```

一次请求可以按依赖顺序连续生成 `proposal` 到 `tasks`，然后用一份 Gate B 审阅稿、一次批准覆盖契约变化、Design 和 Tasks；也可以显式限定只处理一个 artifact。确定性 CLI [`sdd.py`](skills/sdd-workflow/scripts/sdd.py) 负责初始化、状态、校验、追溯和迁移哈希；Agent 负责必要的需求澄清、语义分类、契约判断以及与用户完成 Gate。

## 环境要求

- Python 3.11+
- OpenSpec CLI 1.14.1
- Codex 或 Cursor 的 Skills 支持
- Git，且建议配置 `user.name` 和 `user.email`

有 UI 的项目在引入 SDD 时检查 UI UX Pro Max、Anthropic Frontend Design，以及对应框架的 Vue Best Practices 或 Vercel React Best Practices。所需安装纳入现有初始化授权，保留已有 Skill；纯后端不需要这些依赖。

Python 运行依赖：

```powershell
python -m pip install -r skills/sdd-workflow/scripts/requirements.txt
```

开发依赖：

```powershell
python -m pip install -r requirements-dev.txt
```

确认 OpenSpec 版本：

```powershell
openspec --version
# 1.14.1
```

## 安装

### 从 GitHub 安装

仓库发布到 GitHub 后，可以在 Codex 中使用 `skill-installer` 安装仓库内的 `skills/sdd-workflow` 路径：

```text
请安装 https://github.com/<owner>/<repo>/tree/<ref>/skills/sdd-workflow 中的 Skill
```

安装后在下一轮对话中使用 `$sdd-workflow`。

### 从本地仓库安装

PowerShell：

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$target = Join-Path $codexHome "skills\sdd-workflow"

if (Test-Path $target) {
    throw "目标已存在，请先明确升级策略：$target"
}

Copy-Item -Recurse "skills\sdd-workflow" $target
```

Bash：

```bash
codex_home="${CODEX_HOME:-$HOME/.codex}"
target="$codex_home/skills/sdd-workflow"
test ! -e "$target" || { echo "Target already exists: $target" >&2; exit 1; }
cp -R skills/sdd-workflow "$target"
```

安装流程会在目标已存在时停止，避免静默覆盖个人 Skill。重新启动宿主或在下一轮对话中确认 Skill 已被发现。

Cursor 使用项目或用户 Skill 目录，同样在目标已存在时停止：

```bash
target=".cursor/skills/sdd-workflow"   # 或 "$HOME/.cursor/skills/sdd-workflow"
test ! -e "$target" || { echo "Target already exists: $target" >&2; exit 1; }
mkdir -p "$(dirname "$target")"
cp -R skills/sdd-workflow "$target"
```

```powershell
$target = Join-Path (Get-Location) ".cursor\skills\sdd-workflow"
if (Test-Path $target) { throw "目标已存在，请先明确升级策略：$target" }
New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
Copy-Item -Recurse "skills\sdd-workflow" $target
```

用户级目录把 `$target` 换成 `Join-Path $HOME ".cursor\skills\sdd-workflow"`。安装后在下一轮对话中使用，或直接阅读该目录中的 `SKILL.md`。

## 可选：pstack

`skills/sdd-pstack` 是单独安装的胶水 Skill。它在 `sdd-workflow` 已经允许的步骤里选择 pstack 的工程方法，不拥有 PRD、契约、Gate 或 Evidence，也不增加审批点。未安装时，原有 SDD 流程不变。

pstack 本体来自 [cursor/plugins 的 pstack 目录](https://github.com/cursor/plugins/tree/main/pstack)。除 `setup-pstack` 外，当前上游 Skill 都设置 `disable-model-invocation: true`，描述匹配不会自动加载它们。另一个账号里的安装，包括 Grok Bot 账号，不能当作本机 IDE 已安装。

Cursor：

```text
/add-plugin pstack
```

然后把 `skills/sdd-pstack` 复制到 `.cursor/skills/sdd-pstack` 或 `~/.cursor/skills/sdd-pstack`，目标已存在则停止。需要某个 pstack 方法时使用 `/<skill>`；斜杠命令不可用时，阅读已安装插件中的 `skills/<name>/SKILL.md`，不要写死插件缓存哈希。

Codex 没有上游插件安装命令。把需要的 `pstack/skills/<name>` 复制到 `$CODEX_HOME/skills/<name>`（默认 `~/.codex/skills/<name>`），目标已存在则停止，并在使用前阅读其中的 `SKILL.md`。胶水 Skill 同样复制到 `$CODEX_HOME/skills/sdd-pstack`。

项目验证技能、中/高风险对抗审阅和独立并行任务组的记录方式写在胶水 Skill 与 `sdd-workflow` 的现有 artifact 中。`extensions.verification.agent_skills` 可选；默认配置仍是 `extensions: {}`。`ui.py` 的 `--skills-root` 必须写在 `check` 或 `install` 之前，显式根会替换 Codex 与 `~/.agents/skills` 默认值。Cursor 目录示例：

```text
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack <stack> --skills-root .cursor/skills --skills-root ~/.cursor/skills check
```

## 快速开始

推荐通过对话调用 Skill，而不是手工编写 artifact：

```text
使用 $sdd-workflow 检查当前项目状态，并告诉我下一步允许执行什么。
```

常用指令：

```text
使用 $sdd-workflow 初始化当前项目的 SDD。
使用 $sdd-workflow 梳理一个新需求，PRD 编号由我提供。
使用 $sdd-workflow 继续 PRD-1001。
使用 $sdd-workflow 基于 PRD-1001 创建 Change CHG-1001。
使用 $sdd-workflow 继续 CHG-1001。
使用 $sdd-workflow 审计当前追溯关系和契约漂移。
```

状态与审计请求会报告 `Subject`、`State`、`Completed`、`Gate`、`Verification`、`Blockers` 和 `Next`；人工审批使用下面的三部分阅读稿。

后续 CLI 示例默认在目标项目根目录执行，并使用以下 PowerShell 变量：

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$sdd = Join-Path $codexHome "skills\sdd-workflow\scripts\sdd.py"
$project = (Get-Location).Path
```

## 初始化新项目

### 可选：生成应用骨架

明确请求应用模板时，Skill 依次确认技术栈、基础能力和 UI 风格，展示最终配置后生成。已明确的选择与授权直接沿用。默认组合为 Vue 3、TypeScript、Vite、Element Plus、Router、Pinia、Axios，以及 FastAPI、Pydantic Settings、Uvicorn。数据库、认证、国际化和云 SDK 不包含在第一版模板中。

基础能力包括标准响应与业务码、异常处理、请求封装、分页、列表布局、提示与确认、环境配置、健康检查及请求关联日志。内置主题为清爽蓝色、紧凑中性和宽松简洁；样式自包含，保留 Element Plus，普通应用只含所选主题。

```powershell
python skills/sdd-workflow/scripts/scaffold.py --output <new-app-directory> --name starter-app --theme blue
python skills/sdd-workflow/scripts/scaffold.py --output <separate-preview-directory> --name theme-preview --preview
```

应用目标必须不存在或为空。生成器不会创建 `.sdd`；需要 SDD 时再通过下述初始化流程生成。主题预览使用同一示例列表，验证方法见生成的 README。生成应用要求 Python 3.11+、Node.js 22.12+。

### 1. 准备参数

至少确认：

- OpenSpec 精确版本，例如 `1.14.1`
- 项目语言和时区
- PRD、Change、Decision 的 ID 来源和格式
- 专项契约类型及文件 glob，例如 API、数据模型或 UI
- 项目验证命令

示例对话：

```text
使用 $sdd-workflow 初始化这个新项目。
OpenSpec 使用 1.14.1，语言为 zh-CN，时区为 Asia/Shanghai。
PRD、CHG、ADR 编号由我手动提供。
API 契约位于 .sdd/contracts/api/**/*.md。
我确认按这些参数初始化。
```

### 2. 由 Skill 初始化

Skill 会检查 `.sdd` 与 OpenSpec 目标是否安全，然后调用：

```powershell
python $sdd --root $project init `
  --openspec-version 1.14.1 `
  --language zh-CN `
  --timezone Asia/Shanghai `
  --contract-kind "api=.sdd/contracts/api/**/*.md"
```

可以重复使用 `--contract-kind ID=GLOB` 声明更多专项契约：

```powershell
--contract-kind "data=.sdd/contracts/data/**/*.md" `
--contract-kind "ui=.sdd/contracts/ui/**/*.md"
```

### 3. 检查生成结果

默认结构：

```text
.sdd/
├── config.yaml
├── requirements/prds/
├── contracts/features/
├── decisions/
├── migrations/archive/
├── templates/
├── .cache/                     # 审批稿需保存为文件时使用 gate-reviews/
└── openspec/
    ├── config.yaml
    ├── changes/archive/
    └── schemas/sdd-change/
```

专项契约路径由 `.sdd/config.yaml` 中的 `contracts.kinds` 声明，不要求都位于 `.sdd/`。

新项目默认 `openspec.root: .sdd/openspec`。OpenSpec CLI 从其父目录发现 `openspec/`，因此下面的 OpenSpec 命令在 `$project/.sdd` 执行；SDD CLI 仍以项目根为准。已有项目保持配置的原位置，不自动搬迁或新建第二棵 Change 树。

验证：

```powershell
python $sdd --root $project status
python $sdd --root $project validate --trace
Push-Location (Join-Path $project ".sdd")
try { openspec schema validate sdd-change } finally { Pop-Location }
```

Greenfield 初始化完成的判断标准：

- `.sdd/config.yaml` 可以加载；
- OpenSpec 精确版本匹配；
- `sdd-change` schema 有效并包含五制品 DAG；
- `.sdd/openspec/specs/` 不存在或为空；
- `validate --trace` 没有错误 finding。

## 接入已有项目

已有规范的项目不能直接假设为 Greenfield。先让 Skill 只读评估：

```text
使用 $sdd-workflow 评估当前项目的既有需求、Feature、API、数据模型、ADR 和 OpenSpec 配置。
先给出 Greenfield、路径映射或受控迁移三者中的一个建议，不要修改文件。
```

Skill 会选择一种接入方式：

| 方式 | 适用条件 | 结果 |
|---|---|---|
| Greenfield | 项目没有稳定规范 | 创建新的 `.sdd` 和 OpenSpec 结构 |
| 路径映射 | 既有文档已有稳定 ID、状态、来源、Rule owner、可安全回写且校验完整 | `.sdd/config.yaml` 映射既有真源，不复制内容 |
| 受控迁移 | 任一映射条件不满足 | 全量 inventory、人工分类、候选树验证和显式 cutover |

### 路径映射

当既有规范已经满足协议要求时：

1. 用户确认采用路径映射。
2. Skill 初始化新的 `.sdd/config.yaml` 和一个全新的 OpenSpec 根目录。
3. 在 `paths.*` 和 `contracts.kinds[*].files` 中指向既有规范位置。
4. 运行 `validate --trace`，解决重复 ID、缺失 owner Rule、缺失 Gate 或追溯断点。
5. 保持既有文件为唯一真源，不在 `.sdd` 复制第二份内容。

### 受控迁移

假设既有规范位于 `legacy-spec/`，先创建不可变清单：

```powershell
New-Item -ItemType Directory -Force .sdd-migration | Out-Null

python $sdd --root $project migrate inventory `
  --source legacy-spec `
  --output .sdd-migration/inventory.json
```

存在多个源目录时重复传入 `--source`。然后由用户提供正式迁移 ID：

```powershell
python $sdd --root $project migrate plan `
  --inventory .sdd-migration/inventory.json `
  --migration-id MIG-1001 `
  --output .sdd-migration/MIG-1001-plan.md
```

接下来通过对话完成语义映射：

```text
使用 $sdd-workflow 继续 MIG-1001。
逐文件确认 PRD、Feature Rule、专项契约、Decision、历史记录或 Unknown 分类。
在我确认映射前，不要生成候选树或执行切换。
```

确认映射后，Skill 才会初始化候选 artifact root：

```powershell
python $sdd --root $project init `
  --openspec-version 1.14.1 `
  --artifact-root .sdd-migration `
  --openspec-root .sdd-migration/openspec `
  --reuse-artifact-root
```

`--reuse-artifact-root` 只允许复用已经保存 Inventory/Plan 的候选目录；`.sdd/config.yaml` 与 OpenSpec 目标仍必须是新的。

切换前必须重新验证源哈希：

```powershell
python $sdd --root $project migrate verify-source `
  --inventory .sdd-migration/inventory.json
```

只有以下条件全部成立才能 cutover：

- 所有文件均已分类，Unknown 为零；
- 重复 ID、owner 冲突和信息损失风险已解决；
- 候选树通过协议、追溯和项目验证；
- `verify-source` 确认源文件未变化；
- 用户使用完整迁移 ID 明确批准切换。

Skill 不自动猜测既有文档的语义，也不会在未批准时覆盖或删除源规范。

## UI 设计与风格维护

UI 工作沿用 A／B／C：A 确认用户任务、设备与 UX 验收目标；B 用同一份审阅稿批准可查看的 UI 方案、契约变化和实施计划；C 验证实际页面与方案的一致性，不增加 UI Gate。

UI 设计和验收默认面向桌面／宽屏；仅当用户、已批准需求或当前 UI 契约明确要求时，才考虑窄屏／移动端及相应响应式检查。依赖 Skill 的通用移动优先建议不扩大项目范围；未要求的窄屏检查不作为 Gate 阻塞项或验收缺口。

初始化会检测项目技术栈，也可以用 `sdd.py init --ui-stack none|design|vue|react` 显式选择。`design` 适用于其他框架或尚未选型的 UI 项目。依赖检查是只读的；授权初始化时说明安装来源和目标，然后安装缺失项：

```text
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack auto check
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack vue install --dest <host-skills-dir>
```

安装解析上游提交、保存来源与内容哈希，并在已有目录存在时保留原安装。仅有相同名称不能证明来源一致；结构检查后还需阅读实际 Skill、核对来源并验证必要能力。`sdd.py init` 本身只写项目配置，不执行网络安装。安装失败时报告未完成步骤，不能宣称 UI 流程就绪。

配置保存在 `extensions.ui`；`extra_skills` 可按名称、职责和本地路径接入用户安装的设计或审查 Skill。默认 UI 契约位于 `.sdd/contracts/ui/`，已有项目通过 `contracts.kinds` 映射现存规范。详见可安装产物中的 [UI workflow](skills/sdd-workflow/references/ui-workflow.md) 与 [UI contract template](skills/sdd-workflow/assets/templates/ui-contract.md.tmpl)。

新页面首先读取当前 UI 契约与共享组件，再用知识库补充本次缺口。新页面、主要交互和共享风格变化在 Design 中记录预览入口及支持文件的 SHA-256；`validate` 会报告缺失、越界或内容变化。预览是五制品之外的支持资产，不新增流程 artifact；B 前使用模拟数据，正式实现仍在 B 后开始。

通用规则和局部例外在 B 一起评审，获批 UI 契约先于代码更新；C 的 Evidence 记录实际视口、状态、交互、键盘、响应式及适用的可访问性/性能检查。风格规范保持单一真源，UI UX Pro Max 生成的 `MASTER.md`、页面规则和 tokens 作为候选或明确的派生产物，不另维护第二套独立规范。

## 从 PRD 到交付的完整流程

以下示例使用 `PRD-1001` 和 `CHG-1001`。正式 ID 始终来自项目配置声明的 provider；默认 `manual` 表示由用户输入，Skill 不自动生成或递增编号。

### 1. PRD workshop

发起需求：

```text
使用 $sdd-workflow 梳理“批量导出”需求。
PRD 编号为 PRD-1001。根据我提供的信息直接生成可评审 PRD，不要创建 Change。
```

Skill 先检查需求描述与仓库事实是否足够覆盖：

- 问题、用户与业务结果；
- In Scope、Non-goals 与兼容策略；
- 权限、数据、交互、失败恢复与非功能边界；
- Requirements、Acceptance Criteria 与关键测试场景；
- 发布、迁移、监控和 Open Questions。

对话没有最低轮次。信息足够时，Skill 在当前交互直接生成完整草稿和 Gate A 审阅稿；只有缺失决定会实质改变范围、行为、AC 或风险接受时才集中提问。产品内容完整时，PRD 进入 `in-review`。

### 2. Gate A：批准产品意图

普通的“确认”不会批准 PRD。使用包含完整 ID 的明确指令：

```text
批准 PRD-1001
```

Skill 记录批准人、带时区时间、对话来源和说明。批准后的规范性 PRD 内容保持不可变；如果后续改变用户结果或 AC，应创建 successor PRD，而不是静默改写历史。

### 3. 创建 Change Proposal

```text
使用 $sdd-workflow 基于已批准的 PRD-1001 创建功能 Change。
CHG 编号为 CHG-1001，标题为“批量导出交付”，范围仅包含 AC-01 和 AC-02，风险为 medium。生成 proposal、contract-impact、design 和 tasks 供我集中评审。
```

`proposal.md` 记录交付来源、范围、Non-goals、结果、风险和外部引用，但不复制 PRD 的产品背景。默认情况下，Skill 会继续按依赖顺序生成到 `tasks.md`，逐个严格校验后提供 Gate 审阅稿；如果只想处理 Proposal，可以在指令中明确限定。

审批前的审阅稿由完整源文档生成，篇幅适合一条回复阅读时直接在对话中展示，不另建 Markdown 文件。仅当大量定义、表格或流程使对话难以阅读，或用户要求保存时，写入配置的 `paths.cache` 下 `gate-reviews/<subject-id>/gate-<letter>.md` 并提供链接。

阅读稿只含三部分：**1. 本次批准范围；2. 核心行为与变化；3. 方案、影响与问题**。第一部分简述批准对象与允许推进的动作，主要篇幅用于第二、第三部分，连贯说明场景、整体流程、步骤衔接、方案取舍以及边界和失败问题。技术定义并入第三部分结合解释展示。以易读和正常信息量为准，不用固定字数或屏数压缩内容；阅读稿不展示审批指令教学、源文件版本表、SHA-256 或独立附录。

| Gate | 人工 review 重点 |
|---|---|
| A | 产品范围、核心场景与规则、可观察验收结果、待决定的产品取舍 |
| B | 契约变化、表/接口/逻辑和兼容影响，以及 Design、依赖精确版本、Tasks、部署、回滚和验证，一次审批 |
| C | 交付结果、关键 AC/Rule Evidence、本地验证缺口与线上人工验收、用户接受的例外、交付引用与归档范围 |

受影响的完整 DDL 放在 Gate B 第三部分，结合解释表用途和关键约束/索引。依赖变化及实施影响一并披露；无关类别不列空白占位。

展示前将源路径、章节/ID、展示时间、inline/文件标识和 SHA-256 写入 Gate owner 既有 `note`，供 Agent 检查审批对应版本，不放进阅读稿。修改意见先回写源文档再重新展示；审批内容变化时重新审阅受影响的 Gate。元数据变化或缓存删除不会单独导致重审。明确批准当前对象时不额外要求文件或再次确认。详细规则见 [`gate-review.md`](skills/sdd-workflow/references/gate-review.md)。

### 4. 契约影响

```text
继续 CHG-1001，只修订契约影响。
```

`contract-impact.md` 必须列出：

- PRD/AC → Feature Rule → 交付结果 → Evidence 的追溯；
- Feature、Decision、Migration、Release；
- `.sdd/config.yaml` 配置的每一种专项契约；
- 兼容、迁移、灰度、回滚和所有权影响；
- `none` 影响的具体原因。

### 5. Design、Tasks 与统一 Gate B

```text
继续 CHG-1001，只修订 design。
继续 CHG-1001，只修订 tasks。
```

Design 和 Tasks 通常已随 Change 规划一起生成，上述指令用于定向修订。Design 记录必要的交付取舍；不需要额外设计时也必须说明原因。Tasks 按以下顺序组织：

1. 稳定契约；
2. 实现与聚焦测试；
3. 单向派生产物；
4. 集成验证与 Evidence。

每个 checkbox 都必须包含可观察结果和 `Verify` 条件。规划完整后一次批准契约变化、Design 和 Tasks，批准记录保存在 `contract-impact.md` 的 `review`，指纹覆盖三份文件：

```text
批准 CHG-1001 的交付规划（契约变化及实施计划）
```

不再单独审批实施授权。旧配置的 `workflow.implementation_authorization` 仅为兼容保留；既有 B/C 授权按原批准范围恢复，旧 Gate D 按 `archive_review` 识别为归档。

### 6. 契约优先实施

```text
使用 $sdd-workflow 实施 CHG-1001。
```

Skill 按相邻 Task group 推进：

1. 更新 Feature Rule 和受影响的专项稳定契约；
2. 运行契约校验；
3. 修改实现和就近测试；
4. 更新单向派生产物；
5. 执行 Task 的 Verify；
6. Verify 通过或验证任务满足用户明确接受的线上人工替代条件后勾选；未实施的工作不能勾选完成。

如果实现过程中发现新的用户结果或 AC 变化，流程返回 PRD；如果发现未声明的契约影响，更新 Contract Impact 并重新经过 Gate B。

### 7. Evidence 与交付验证

```text
使用 $sdd-workflow 验证 CHG-1001，并生成 Evidence。
```

`evidence.md` 使用稳定的 `EV-NN` 记录：覆盖的 AC/Rule、命令或人工步骤、环境、时间、结果和证据引用。验证至少包括：

```powershell
python $sdd --root $project validate --trace
python $sdd --root $project trace CHG-1001
Push-Location (Join-Path $project ".sdd")
try { openspec validate --changes --strict } finally { Pop-Location }
```

失败和 blocked 结果必须原样记录，不能因为“修复看起来正确”而改成 passed。

### 8. Gate C 与归档

当 Tasks、关键 AC/Rule Evidence、项目守卫、OpenSpec strict validation、交付引用和漂移检查全部完成后：

```text
批准归档 CHG-1001
```

本地测试未执行或未通过时，也可由用户确认线上人工验收并明确接受本地验证例外后归档：保留本地 failed/blocked EV，另建 passed 的线上人工 EV，记录验收人、时间、环境/版本、步骤、观察结果和 AC/Rule 覆盖。在 `archive_review.accepted_exceptions` 中连接本地/线上 EV 并记录原因、负责人，批准人、时间和来源保存在归档决策中。用户明确陈述可以作为人工证据，无须强制截图，也不增加第四个审批点。

例如：`线上已按所列场景人工验收完成，接受 EV-01 的本地验证缺口，批准归档 CHG-1001`。实现必须完成；协议错误、缺失追溯和已知功能漂移仍需解决。

Skill 归档完整 Change，随后确认：

- active Change 已移除；
- archive 中只有一个同 ID 记录；
- 稳定契约仍在项目配置的位置；
- `openspec/specs/` 为空；
- 归档过程没有执行 spec sync。

## 常见变更如何进入流程

| 变更类型 | 来源要求 |
|---|---|
| 新功能 / Enhancement | 必须引用已批准 PRD |
| 已批准范围内的迭代 | 引用原 PRD，并证明 AC 未改变 |
| Bugfix | 引用预期行为对应的 PRD/AC，或既有 legacy Rule |
| 日常格式、命名、局部重构、补日志、落实既有编码规范 | 不改变行为/契约且策略允许时直接修改与验证，免 PRD/CHG |
| 架构、数据库迁移、部署拓扑、关键技术替换 | 创建 CHG，记录具体 `no_prd_reason`，免 PRD |
| 改变业务意图或验收标准 | 返回 PRD workshop；恢复既有要求的缺陷引用原来源 |

新项目默认启用 `workflow.maintenance_exemption`。已有配置的显式禁用保持有效；`include` 为空表示所有合规实现文件，`exclude` 优先，稳定契约和流程制品始终不豁免。路径策略可用 `sdd.py maintenance-check --path <file>` 检查，语义判断仍由 Agent 根据源码和契约完成。

CHG 的 Design 必须展示新增、升级或替换的库、SDK、开发工具和外部服务，包括名称/版本、用途/必要性、配置/运行/部署影响及验证；没有变化明确写无，即使无需完整设计也保留清单。评审摘要同步展示关键新增项。

示例：

```text
使用 $sdd-workflow 创建工具链 Change CHG-2001：为 lint 增加缓存，不改变运行时或用户行为。
```

Skill 应创建 `type: tooling` Proposal、保留空 PRD 引用，并写明具体 `no_prd_reason`，而不是虚构产品 PRD。

## 状态恢复、追溯与审计

对话中断后可以直接恢复：

```text
使用 $sdd-workflow 继续 PRD-1001。
使用 $sdd-workflow 继续 CHG-1001。
```

如果存在多个活动对象且用户没有提供完整 ID，Skill 会列出候选并停止推进。

确定性命令：

```powershell
# 当前活动对象和解析问题
python $sdd --root $project status

# 查看单个对象
python $sdd --root $project status --subject CHG-1001

# 校验协议、Gate、owner 与追溯
python $sdd --root $project validate --trace

# 输出全部或指定对象的追溯图
python $sdd --root $project trace
python $sdd --root $project trace PRD-1001
```

审计请求只读运行 `status`、`trace` 与 `validate --trace`，不会自动创建 PRD、Change 或修改当前契约。

## 安全边界

以下情况会停止状态推进，同时尽可能完成安全的只读检查：

- 缺少正式对象 ID，或存在多个同等候选；
- ID、frontmatter、路径、引用或生命周期状态冲突；
- 请求进入受保护的下一阶段，但 Gate A/B 或配置要求的归档 Gate C 尚未批准；Gate B 待审批不阻止起草 Design/Tasks；
- 产品范围、AC、风险接受或关键 Open Question 未解决；
- OpenSpec 缺失、版本不匹配、schema 不是 `sdd-change`，或无法排除 spec sync；
- 初始化目标内已有 OpenSpec 文件；
- 迁移存在 Unknown、信息损失或源哈希变化；
- 验证失败且没有明确接受的线上人工替代依据，或目标文件与用户未确认的修改重叠；
- 需要外部权限、凭据或组织决策。

特别注意：

- `确认` 不等于批准；正式批准必须包含动作、对象含义和完整 ID。
- Skill 不生成、递增、复用或释放正式 ID。
- 已批准 PRD 的产品意图变化通过 successor PRD 表达。
- 初始化不会把现有 OpenSpec 文件当作占位文件覆盖。
- Plan Mode 只用于临时推理；正式计划必须保存在 Change Tasks。

## 项目结构

```text
skills/sdd-workflow/
├── SKILL.md                  # Agent 入口和路由
├── agents/openai.yaml        # Codex UI 元数据
├── scripts/sdd.py            # 确定性 CLI
├── references/               # 按流程分支加载的规则
└── assets/
    ├── default-config.yaml
    ├── schemas/
    ├── openspec/
    └── templates/

skills/sdd-pstack/            # 可选胶水 Skill，不参与 SDD 真源
├── SKILL.md
└── agents/openai.yaml

tests/sdd_workflow/
├── test_cli_e2e.py
├── test_forward_fixture_builder.py
├── test_install_smoke.py
├── forward_cases.yaml
└── scorecard.schema.json
```

协议细节见 [`SKILL.md`](skills/sdd-workflow/SKILL.md)，各流程分支见 [`references/`](skills/sdd-workflow/references/)。

## 开发与验证

创建隔离环境：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

提交前：

```powershell
.\.venv\Scripts\python.exe -m ruff check skills/sdd-workflow/scripts/sdd.py skills/sdd-workflow/scripts/ui.py tests/sdd_workflow
.\.venv\Scripts\python.exe -m ruff check skills/sdd-workflow/scripts/scaffold.py skills/sdd-workflow/assets/application/template/backend
.\.venv\Scripts\python.exe -m pytest tests/sdd_workflow -q
```

测试覆盖：

- Greenfield 初始化与五制品 OpenSpec DAG；
- OpenSpec 精确版本与已有目录防覆盖；
- Brownfield inventory、迁移计划和源哈希漂移；
- PRD Gate、Rule owner、重复 ID 和 trace；
- 隔离 `CODEX_HOME` 安装后的真实初始化；
- 26 个 blind Forward Test case 及隐藏 scorecard；覆盖维护策略、重大工程变更、既有缺陷修复、工具披露、可选应用、伪装业务变更、技术审阅、过期审阅稿、旧审批恢复、统一规划审批、线上人工验收归档和三部分对话审批稿。
- 应用生成目标保护、主题选择、生成后端的真实异常/响应/关联日志行为；生成前端的请求失败处理通过其独立测试验证。

Forward Test 运行产物保存在 `tests/sdd_workflow/results/`，不提交到 Git。
