# Bundled UI design system

Read this reference when generating an application with `scripts/scaffold.py`, drafting or updating a starter-based UI contract (`assets/templates/ui-contract.md.tmpl`), or building screens in a project generated from the bundled Vue 3 + Element Plus starter. Existing non-starter projects keep their own design systems unless the user explicitly adopts these patterns.

## Three structural directions

The starter offers three opinionated design directions. They share one component API and semantic token contract while differing in navigation topology, corner geometry, elevation, and row density:

| Direction (`--theme`) | Signature mode | Navigation & layout topology | Geometry & density | Best fit |
|---|---|---|---|---|
| `mono` (`Mono Console`) | `dark` (supports `light`/`auto`) | 60px left icon rail + 48px command topbar; hairline-divided KPI ledger | 6px sharp corners, zero resting shadow, 36px dense rows, tabular monospace IDs | Developer tools, observability, dense operational consoles |
| `soft` (`Soft Workspace`) | `light` (supports `dark`/`auto`) | 248px collapsible grouped sidebar on stone canvas + 18px rounded inset workspace sheet | 14px soft corners, ambient shadow, 52px spacious rows, pill status tags | Collaborative workspaces, knowledge tools, settings-heavy apps |
| `vivid` (`Vivid Enterprise`) | `light` (supports `dark`/`auto`) | 56px horizontal brand masthead + contextual sub-navigation bar (no permanent desktop sidebar) | 8px structured corners, top-accented panels, 44px zebra-striped tables | Multi-column enterprise suites, financial/governance back-offices |

Legacy theme flags (`compact` → `mono`, `spacious` → `soft`, `blue` → `vivid`) map to their corresponding structural direction.

## Three-tier token architecture

Components consume **only** semantic and geometry custom properties (`--ds-*`), never raw hex values or direction-specific primitives:

1. **Primitive (`--ds-p-*`)**: direction-private palette ramps defined in `assets/application/themes/{mono,soft,vivid}.css`.
2. **Semantic (`--ds-bg-*`, `--ds-text-*`, `--ds-border-*`, `--ds-accent*`, `--ds-success*`, `--ds-warning*`, `--ds-danger*`, `--ds-info*`)**: defined in paired `light` and `dark` blocks on `html[data-direction="<dir>"][data-color-mode="<mode>"]` (plus `auto` media queries). Solid fills (`--ds-accent` with `--ds-on-accent`) are separated from text/link tokens (`--ds-accent-text`, `--ds-*-text`) so both modes maintain ≥ 4.5:1 WCAG AA contrast.
3. **Component & Element Plus bridge (`frontend/src/style.css`)**: maps `--ds-*` tokens into `--el-color-*`, `--el-bg-color*`, `--el-fill-color*`, `--el-text-color*`, and `--el-border-color*` so Element Plus overlays (`el-drawer`, `el-dialog`, `el-message`) match both light and dark surfaces without per-page overrides.

## Component inventory

Build screens by composing these components in `frontend/src/components/` before introducing custom primitives:

| Component | Responsibility |
|---|---|
| `AppShell.vue` | Direction-adaptive shell (`mono` rail, `soft` grouped sidebar + inset sheet, `vivid` masthead + subnav), skip link `#main-content`, and `<768px` accessible drawer |
| `PageHeader.vue` | Breadcrumb, heading, concise description, status badge slot, primary/secondary action slot |
| `Toolbar.vue` | Multi-selection counter and bulk actions on the left; view/navigation actions on the right |
| `FilterBar.vue` | Labelled search input, select filters, active filter count, and one-click reset |
| `DataTable.vue` | Accessible table with built-in `loading` skeleton, `error` (`ErrorState`), `empty` (`EmptyState`), multi-select checkboxes, and horizontal scroll containment |
| `PaginationControls.vue` | Accessible page navigation and page-size selector |
| `StatusTag.vue` | Semantic badge (`success`, `warning`, `danger`, `info`, `neutral`) pairing shape/marker + text (never color alone) |
| `StatCard.vue` | KPI metric item adapting automatically inside `.ds-stat-grid` |
| `DescriptionList.vue` | Responsive 1–3 column metadata grid with optional `mono` formatting for IDs/SHAs |
| `FormDrawer.vue` | Right-side create/edit drawer for in-context editing without losing list state |
| `ReleaseFormFields.vue` | Example reusable field group shared between full-page forms and `FormDrawer` |
| `ConfirmDialog.vue` | Destructive/warning confirmation modal with explicit verb labels |
| `EmptyState.vue` / `ErrorState.vue` | Actionable empty and diagnostic failure states (`code`, `requestId`, `@retry`) |
| `UiIcon.vue` | Crisp stroke SVG icon set (`aria-hidden="true"`, no emoji icons) |

## Sample pages and gallery preview

Every generated application includes six reference routes demonstrating consistent layout and state coverage:

- `/` (`/dashboard`): KPI overview, accessible progress distribution, recent activity table, and live `/api/health` check.
- `/releases`: Search, multi-filter, multi-select batch archive, `FormDrawer` create/edit, and pagination.
- `/releases/:id`: Metadata `DescriptionList`, staged verification log, edit drawer, and rollback `ConfirmDialog`.
- `/create`: Full-page validated form paired with a `FormDrawer` comparison trigger.
- `/settings`: Two-column governance settings with dirty-state badge, reset, and save feedback.
- `/states`: Interactive verifier for `loading`, `empty`, `error` (`requestId`), and `403` permission states.

`scaffold.py --preview` generates a disposable **Theme Gallery** (`/gallery`) with a preview ribbon that switches `mono` / `soft` / `vivid` and `light` / `dark` across all six routes via URL query (`?direction=...&mode=...`). Ordinary generated applications omit `/gallery`, `preview.css`, and all theme/mode switchers.

## Extension and contract rules

- Keep `frontend/src/theme.css` as the single token stylesheet in generated apps, derived from the project's approved UI contract.
- Add new semantic tokens in both `light` and `dark` blocks and verify ≥ 4.5:1 text contrast before Gate B/C acceptance.
- Respect `:focus-visible` outlines and `prefers-reduced-motion: reduce`; never remove focus rings or use emoji as functional icons.
