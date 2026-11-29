# Optional application bootstrap

SDD initialization and application scaffolding are separate operations. A request to initialize SDD alone uses [bootstrap-migration.md](bootstrap-migration.md) and generates no application. Existing projects keep their framework and code. Generate an application only when requested, in a new or empty application directory.

## Resolve choices

1. Confirm initialization intent and target location from the request/repository.
2. Offer the bundled stack: Vue 3 + TypeScript + Vite + Element Plus + Router + Pinia + Axios; FastAPI + Pydantic Settings + Uvicorn. Other stacks require a separately designed implementation; do not advertise nonexistent built-in templates.
3. Explain the included baseline: RFC 9457 Problem Details / status codes (or active user-profile overlay), exception handling, request client, design-system component kit (14 components), six sample pages (dashboard, list, detail, form, settings, states), environment settings, health check and request-correlated logs. Authentication/database/i18n/cloud SDKs are project-specific future choices, not bundled options.
4. Ask for the structural UI direction (see [design-system.md](design-system.md)), offering `mono` (Mono Console · 极简命令台，暗色优先), `soft` (Soft Workspace · 柔和工作台，亮色优先), `vivid` (Vivid Enterprise · 品牌企业台，亮色优先；默认). Legacy names (`compact`, `spacious`, `blue`) map to those three directions. Every direction ships both light and dark tokens; pass `--color-mode default|light|dark|auto` when overriding the initial mode.
5. Show the final target, stack, baseline, direction and color mode, marking defaults. Reuse explicit choices and authorization already supplied; ask only for consequential missing choices. Present a gallery preview before a style decision when helpful.

Include the Vue UI dependency profile from [ui-workflow.md](ui-workflow.md) in authorized application setup. Bundled directions are starting candidates; for combined SDD setup, maintain the chosen direction and semantic tokens in configured UI contracts and use existing Gate B for later UI changes, rather than introducing a theme Gate.

Read `scripts/scaffold.py --help` for the generator. Use `--preview` only for a separate disposable review directory: `/gallery` presents all three directions side by side with a live direction and light/dark preview ribbon across all six sample pages. The ordinary application contains only the selected direction and has no theme or mode switcher. Open the preview and inspect the target viewports before delivery when browser tools are available. Use the viewport rules in [ui-workflow.md](ui-workflow.md#scope-ui-checks).

The generator reads bundled assets and validates options and the target before writing; it refuses a nonempty target. It does not write SDD configuration. For a combined application + SDD request, preflight both targets first, generate the application, then use `sdd.py init` for SDD writes; report any partial failure accurately. Keep the application root distinct from configured SDD/OpenSpec artifact target directories.

## Verify generated output

Use an isolated environment and the generated README setup and verification commands. Install dependencies, run the checks, make a live health request, and check preview interactions. Report the tested runtimes. Disclose intentional dependency changes in the project's Change where applicable.

The generator writes `docs/development-standards.md`, and the generated `AGENTS.md` requires reading it before code changes, so later development follows these standards with or without this Skill. The standards come from the active user profile's `standards` file when one is declared, otherwise from [application-development.md](application-development.md). A profile `scaffold_overlay` replaces or adds template files, for example the user's own API envelope; the generator refuses overlays of the files it owns. Pass `--profile <dir>` or `--no-profile` to override discovery, and report the profile name the generator prints. Verify that the generated `AGENTS.md` matches the [application AGENTS.md template](../assets/application/template/AGENTS.md) and the standards copy matches its source. Consult the same standards when reviewing the starter's API, UI and tests.

Completion: the chosen application runs and its checks pass, or material environmental limitations are explicitly recorded. For SDD-only requests, completion remains the existing SDD criterion and does not require Node or application dependencies.
