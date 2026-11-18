# Optional application bootstrap

SDD initialization and application scaffolding are separate operations. A request to initialize SDD alone uses [bootstrap-migration.md](bootstrap-migration.md) and generates no application. Existing projects keep their framework and code. Generate an application only when requested, in a new or empty application directory.

## Resolve choices

1. Confirm initialization intent and target location from the request/repository.
2. Offer the bundled stack: Vue 3 + TypeScript + Vite + Element Plus + Router + Pinia + Axios; FastAPI + Pydantic Settings + Uvicorn. Other stacks require a separately designed implementation; do not advertise nonexistent built-in templates.
3. Explain the included baseline: standard responses/error codes, exception handling, request client, pagination, list layout, messages/confirmation, environment settings, health check and request-correlated logs. Authentication/database/i18n/cloud SDKs are project-specific future choices, not bundled options.
4. Ask for UI style, offering `blue` (清爽蓝色管理台), `compact` (紧凑中性管理台), `spacious` (宽松简洁工作台). Themes share components; Element Plus is included and the styling is self-contained.
5. Show the final target, stack, baseline and theme, marking defaults. Reuse explicit choices and authorization already supplied; ask only for consequential missing choices. Present a preview before a style decision when helpful.

Include the Vue UI dependency profile from [ui-workflow.md](ui-workflow.md) in authorized application setup. Bundled themes are starting candidates; for combined SDD setup, maintain the chosen reusable style in configured UI contracts and use existing Gate B for later UI changes, rather than introducing a theme Gate.

Read `scripts/scaffold.py --help` for the generator. Use `--preview` only for a separate disposable review directory: all three links show the same list/search/pagination/confirmation demo. The ordinary application contains only the selected theme and has no theme switcher. Open the preview and inspect desktop/wide-screen layouts before delivery when browser tools are available; include narrow-screen checks only when explicitly required by the target viewport scope in [ui-workflow.md](ui-workflow.md).

The generator reads bundled assets and validates options and the target before writing; it refuses a nonempty target. It does not write SDD configuration. For a combined application + SDD request, preflight both targets first, generate the application, then use `sdd.py init` for SDD writes; report any partial failure accurately. Keep the application root distinct from configured SDD/OpenSpec artifact target directories.

## Verify generated output

Use an isolated environment and the generated README commands. Install backend dependencies, run backend tests and a live health request; install frontend dependencies, run its tests/typecheck/build, and check preview interactions. Report the tested runtimes. Keep npm lockfiles in generated projects once resolved; intentional dependency changes belong in the project's Change tool disclosure where applicable.

Generated AGENTS.md holds the implementation logging/UI rules. Review it as project guidance, not business intent. API internal failures must retain stacks and request IDs; handled-and-continued background failures log at their catch boundary. Normal business rejections use stable codes. Stack traces remain server-side; client errors show one message and preserve caller handling.

Completion: the chosen application runs and its checks pass, or material environmental limitations are explicitly recorded. For SDD-only requests, completion remains the existing SDD criterion and does not require Node or application dependencies.
