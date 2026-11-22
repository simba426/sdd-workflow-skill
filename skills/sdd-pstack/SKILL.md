---
name: sdd-pstack
description: Use with sdd-workflow when a repository has .sdd/config.yaml and work moves through a PRD, Change, apply, verify, archive, or migration step, or when pstack is used inside that SDD project. Chooses optional pstack methods without taking ownership of artifacts, Gates, or Evidence.
---

# SDD + pstack

`sdd-workflow` owns what is true and what is allowed: PRDs, Feature Rules, contracts, Change artifacts, Gates, and Evidence. This skill only chooses an engineering method inside a step `sdd-workflow` already allows. On artifacts, Gates, IDs, and Evidence, `sdd-workflow` wins.

If a pstack skill file cannot be read on this host, continue with `sdd-workflow` and name the missing file. Do not invent a method result. Installation in another account, including a Grok Bot account, does not install the skill on this host.

## Find pstack

Upstream skills live at `pstack/skills/<name>/SKILL.md` in `github.com/cursor/plugins`. The skills used below set `disable-model-invocation: true` (checked on upstream `main`, where `setup-pstack` is the exception), so a matching description does not load them. `setup-pstack` only writes model choices and is not an SDD step.

- **Cursor:** install the plugin with `/add-plugin pstack`. Invoke a skill with `/<skill>`. If the slash command is unavailable, read that skill's `SKILL.md` from the installed plugin. Do not hard-code a plugin-cache hash. `setup-pstack` writes `~/.cursor/rules/pstack-models.mdc`; that file is not part of SDD state.
- **Codex:** upstream does not publish a Codex plugin. Copy the needed `skills/<name>` directory into `$CODEX_HOME/skills/<name>` (default `~/.codex/skills/<name>`), and stop if that directory already exists. Read its `SKILL.md` before using it. Cursor plugin state and `~/.cursor/rules/pstack-models.mdc` are not a Codex install.

Principle files are named `principle-<kebab-name>`. A Cursor-only step (plugin subagents, Bugbot, automations, or a multi-model panel the host cannot start) is skipped and recorded as not run. Do not describe that skip as a completed review.

## Hard rules

1. Persisted SDD artifacts are the only workflow state. poteto-mode todo lists, show-me-your-work TSVs, and arena worktrees are scratch. Copy the conclusion into the owning artifact or discard it.
2. Only a human approves Gates A, B, and C, with the action and full ID required by `sdd-workflow`. `principle-never-block-on-the-human` applies only inside an already allowed step. Silence, ordinary confirmation, and Git identity are not approval.
3. Do not create a second source of truth. Write pstack conclusions into `contract-impact.md`, `design.md`, or `evidence.md`. Do not add spec files or write `openspec/specs/`.
4. Every `tasks.md` checkbox keeps its inline `Verify:`. pstack does not decide whether the checkbox exists.
5. Classify the route with `sdd-workflow` first. `MAINTENANCE` uses no SDD artifacts. A poteto-mode refactoring or bug-fix playbook is only the method when that route already applies.

## Do not ritualize specialized skills

Read a pstack skill only when its own trigger matches. Otherwise skip it.

- `principle-attack-the-premise` applies only after two or more fixes that share one premise have failed the same gate.
- `tdd` applies only when the user asks for a failing test, or a bug has a cheap local test path. Skip an unclear, expensive, or integration-heavy test. The task's `Verify:` still runs.
- `create-formal-verification-skill` and `statechart` apply only when tests cannot reach the property, or a Rule state machine must be shown to its owner. Ordinary Changes skip them.
- `unslop` may clean prose. It must not remove frontmatter, IDs, Gate records, `Verify:` lines, or the three-part Gate review in `references/gate-review.md`.

## Risk

`proposal.md` has `risk: low | medium | high`. `sdd.py` does not validate that field. If it is missing or not one of those three values, treat routing as `medium` and add an Open Question on the proposal. Do not lower a recorded risk. Before requesting Gate B, raise it when Contract Impact includes permissions, destructive data changes, migration, or a shared-contract change.

## Where a method may attach

Skip a row when its condition is false.

| SDD step | Use a pstack skill only when | Record in |
|---|---|---|
| Intake | the ask is too vague to classify | no new artifact; IDs still come from the user. `sharpen` rewrites a prompt and does not start the work |
| PRD | the open product question is the domain model | `prd.md`. Every REQ still needs a testable AC. Gate A is unchanged |
| Proposal | scope is larger than the outcome | `proposal.md` |
| Contract impact | touched modules may hide a contract kind | `contract-impact.md`, after `blast-radius` |
| Design | the change crosses a module boundary (`architect`); a decision is contested (`arena`); a Rule state machine must be shown (`statechart`) | `design.md` |
| Tasks | the delivery has multiple verifiable units | `tasks.md`, including the parallel marker below |
| Before Gate B | routed risk is `medium` or `high` | Design Risks, from `interrogate` on the plan |
| Apply | the Change type matches a poteto-mode feature, bug-fix, or refactoring playbook | tick a task only after its `Verify:` passes |
| Verify | the user wants a project verification skill, or routed risk is `medium` or `high` | `evidence.md` |
| Archive | a PR is being opened | Evidence delivery references. Gate C follows `workflow.archive_confirmation` |
| Migration | classification is unsettled | the migration plan. Cutover still needs the MIG ID approval |
| After delivery | the same lesson should become a check | `.sdd/templates` or `AGENTS.md`, not a second spec |

`principle-model-the-domain`, `principle-subtract-before-you-add`, `principle-sequence-verifiable-units`, `principle-fix-root-causes`, and `principle-prove-it-works` are the usual matches for the PRD, proposal, task, debug, and completion rows. `figure-it-out` and `show-me-your-work` are for migration classification, not for a normal Change.

## Adversarial review

Before asking for Gate B, run `interrogate` on the planning artifacts when routed risk is `medium` or `high`. Low risk does not get this review. Record the outcome in `design.md` under Risks:

- reviewer or tool, date, and each verified finding with the AC or Rule it breaks; or
- `no verified findings`

Leave out findings the review did not prove. Do not add a Gate. If `interrogate` cannot be read or the host cannot run its panel, say that and do not request Gate B as though the review happened. If the human later gives a valid Gate B approval, record that decision under `sdd-workflow`; do not invent the approval or the review.

## Verification skill evidence

`create-verification-skill` writes `.cursor/skills/verify-<app>/SKILL.md`. Cursor can discover that project skill. Codex does not discover `.cursor/skills` by default; the file is still readable, and the config below may point at it or at a Codex skills path. Use `maintain-verification-skill` only when that map has drifted. Create the skill once, when the project has no scripted user-level proof and the user wants one.

```yaml
extensions:
  verification:
    agent_skills:
      - name: verify-app
        path: .cursor/skills/verify-app/SKILL.md
        covers: [ui]
```

`extensions: {}` remains the default. `sdd.py` accepts this shape and rejects a malformed entry. It does not execute the skill. A run is one `EV-NN` in `evidence.md`: **Entry** is the skill path, the command or procedure is the drive steps, and the output reference is the transcript or screenshots. Set **Covers** to the AC or Rule. A failed automated check stays failed.

## Parallel implementation

Default to one adjacent task group, as `references/contract-apply.md` requires. `swarm` may fan out read-only work at any time. It may implement only section 2 groups marked in `tasks.md`:

```markdown
### Group 2.A: <outcome>
- Parallel: independent
- Files: `src/export/**`, `tests/export/**`
- [ ] 2.A.1 <result> Verify: <command>
```

`Files` lists every path the group may write. Parallel groups must not overlap, including lockfiles, shared config, generated code, and migrations. `sdd.py` reports `TASK_PARALLEL_MALFORMED`, `TASK_PARALLEL_FORBIDDEN`, or `TASK_PARALLEL_OVERLAP`. Section 1 is never parallel and finishes first. A worker that needs a path outside its `Files` stops. Unmarked groups do not run in the same wave as a parallel group. After the parallel work finishes, run every group's Verify and section 4 on the merged tree before ticking anything. Changing the marker changes Tasks, so renew Gate B before applying the new split. On a host that cannot spawn separate workers, run the same groups one after another under the same file rules.

## Traceability

Keep `PRD/REQ` → `AC` → Feature Rule → contract path → Change task `Verify:` → `EV-NN` → PR or commit. pstack output attaches to an existing link. An interrogate finding cites the AC or Rule it breaks. A verification-skill run is an EV with **Covers** set.

## Writing

Gate reviews stay in the three-part prose from `references/gate-review.md`. Source artifacts follow `sdd-workflow`: state each fact once, and drop unused optional sections without removing frontmatter, IDs, Gate records, or `Verify:`.
