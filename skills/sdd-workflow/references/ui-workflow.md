# UI design within SDD

Read this reference for UI setup, new pages, visual/interaction changes, UI review, or framework implementation. Pure backend work records `impact: none` in a UI-enabled project's Change Design; it does not load design Skills or generate previews. Maintenance follows its existing policy; a shared style or interaction contract change uses a Change.

## Prepare capabilities during setup

Inventory frontend manifests, existing components, design specifications and the host's available Skills. Resolve the project's UI profile (`none`, `design`, `vue`, `react`) before installation. `design` enables design Skills without assuming a framework; use it for other frameworks or a not-yet-selected stack. Mixed Vue/React projects need an explicit scope/profile; repeat checks for each frontend scope rather than arbitrarily selecting one.

Use `scripts/ui.py --help`. Before SDD config exists, run:

```text
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack auto check
```

The helper searches the host's Codex skill directory (`$CODEX_HOME/skills` or `~/.codex/skills`) and `~/.agents/skills`. It does not search Cursor skill directories unless they are passed explicitly. Repeat `--skills-root <directory>` before the `check` or `install` subcommand; explicit roots replace those defaults, and each path is resolved from the process working directory. On Cursor, pass absolute paths or run from the repository root:

```text
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack <stack> --skills-root .cursor/skills --skills-root ~/.cursor/skills check
```

`--dest` is the install directory (`install --dest <host-skills-dir>`), not a substitute for `--skills-root`. A flag placed after `check` or `install` is rejected. Host catalog and plugin cache locations outside these directories should be passed explicitly or mapped as extras. Plugin install does not prove that a skill exists in another host or account.

Present missing dependencies, their upstream sources, host installation destination and purpose in the existing initialization/migration recommendation. Initialization authorization covering these dependencies permits their installation without another Gate or repeated confirmation. An explicitly SDD-only/artifact-only request does not authorize host Skill installation. For an authorized setup run:

```text
python <skill-dir>/scripts/ui.py --root <repo> --ui-stack <confirmed-stack> install --dest <host-skills-dir>
python <skill-dir>/scripts/sdd.py --root <repo> init --openspec-version <version> --ui-stack <confirmed-stack>
```

Preflight SDD/OpenSpec targets before any install or project write. The initializer writes the profile under `extensions.ui`, registers a `ui` contract kind when enabled, and does not install host dependencies itself. Run `ui.py check` again after initialization. Report partial failure faithfully. Existing projects without the extension keep their current protocol; add a profile and map existing UI contract locations only as authorized setup/configuration work, preserving existing specs and active Change decisions.

The bundled source registry installs UI UX Pro Max and Anthropic Frontend Design, plus Vue Best Practices for Vue or Vercel React Best Practices for React. Installation resolves a branch/tag to a commit, stages the selected Skill, checks frontmatter/resources and saves `.sdd-source.json` with content hashes. Existing directories are preserved. Structural availability is not semantic or runtime readiness: read installed instructions, inspect source/metadata against the selected provider, and run necessary trusted capability checks (UI UX Pro Max's search `--help` and a relevant query; framework references must be readable). A same-name Skill without provenance is reported as unverified; do not identify it as the requested provider solely by name. Resolve incompatible/customized installations through an explicit project mapping or separate host location, never overwrite them.

Record actual source, commit/version or unverified provenance and capability-check results in the setup report or Change dependency disclosure. Use resolved script paths from the host; translate upstream Claude-specific path examples to the actual installed Skill directory. Newly installed Skills may require the next turn for host discovery; read their saved instructions directly when permitted, otherwise report the remaining activation step. Pure backend setup completes without UI dependencies.

## Configure user-installed Skills

`extensions.ui.skills` selects built-in registry names. `extra_skills` registers already-installed Skills by name, role and path (absolute host path or repository-relative location):

```yaml
extensions:
  ui:
    enabled: true
    stack: vue
    contract_kind: ui
    skills: [ui-ux-pro-max, frontend-design, vue-best-practices]
    extra_skills:
      - name: custom-motion
        role: review
        path: /host/skills/custom-motion
```

Roles are `design-reference`, `visual-baseline`, `implementation`, and `review`. Use extras only for their declared relevant role. The helper reports missing extras; their installation source must be supplied by the user rather than guessed. Changing selected built-ins is an explicit project choice; preserve the two design capabilities and the detected framework capability unless the user chooses equivalent replacements. Do not install Vue guidance for React or React guidance for Vue. When the framework is chosen later, update the profile and check its dependencies before implementation.

Resolve disagreements by current user instructions, project constraints and approved UI contracts, then this Change's approved scope. Skills supply recommendations within those boundaries. Document meaningful departures and reasons in Design; a Skill update alone never changes the project's style.

## Scope UI checks

- Default to desktop or wide-screen viewports. Include narrow-screen layouts and responsive checks when the user, approved requirements or current UI contract explicitly calls for them. Apply external design guidance within that viewport scope.
- Cover relevant loading, empty, error, success and permission states. Verify actual interactions, including keyboard operation, focus, error recovery, required responsive behavior and relevant accessibility checks. Build and lint results alone cannot verify these outcomes. Measure performance when relevant and use the results to support performance claims.

Record the resulting scope in Design and Evidence. Exclude checks outside that scope from Gate B/C blockers and verification gaps.

## Keep UI ownership singular

Register current UI specifications through `contracts.kinds`; honor configured locations. Start with one concise project UI contract using `assets/templates/ui-contract.md.tmpl` (for starter-generated apps, align with [design-system.md](design-system.md)). Map existing design systems instead of creating a parallel specification. Split component/page contracts only when useful.

The current UI contract owns reusable visual tokens, typography, spacing/density, layout/navigation, component and feedback patterns, target viewport scope and required responsive behavior, accessibility, motion, content voice and approved exceptions. Product behavior remains in Feature Rules and PRD ACs. Reference those owners rather than copying their requirements. Reference representative implementations/screenshots with their revision; an unreviewed implementation is not automatically normative.

UI UX Pro Max's `MASTER.md`, page overrides and generated tokens are design candidates until reviewed. Store candidates with this Change or in configured cache. If adopted, assign each fact to the configured UI contract or a clearly declared authoritative component file; generate code/token copies in one direction. Never maintain independent `MASTER.md` and SDD documents defining the same rules. Keep stable UI specs outside OpenSpec `specs/`.

## Design and confirm with existing Gates

Gate A captures users, primary tasks, device/context, navigation or interaction outcomes and observable UX acceptance. Visual implementation details belong in Change planning; do not require a separate style approval during PRD review.

Before Gate B, read current UI contracts and representative components, then query UI UX Pro Max for actual gaps and apply the visual baseline. Reuse the project's palette, typography, interaction patterns and shared components as its development standards and current UI contract define them. Framework Skills guide component/state boundaries and implementation planning; design searches do not choose a new project-wide style each time.

Classify UI impact in `design.md` frontmatter under `extensions.ui`:

```yaml
extensions:
  ui:
    impact: new-page
    contract_refs: [.sdd/contracts/ui/system.md]
    preview_refs:
      - path: .sdd/openspec/changes/<change-slug>/ui-preview/index.html
        sha256: <SHA-256-of-reviewed-file>
```

Impact is `none`, `local`, `new-page`, `interaction`, or `shared`. For `none`, provide a `reason` and omit other UI sections. UI contract paths may refer to proposed additions declared in Contract Impact. For `local`, include applicable contract references and explain in Design when a text/limited diff suffices. New pages, substantial interactions and shared-style changes require viewable previews. Scale previews to the affected surface: screenshots for visual changes; interactive mock-data prototypes when behavior must be judged. Cover the relevant UI states from [Scope UI checks](#scope-ui-checks) within the target viewport scope. List the preview entry and all decision-bearing supporting assets with SHA-256; use repository-relative paths, never an unversioned mutable remote URL as the sole reviewed source.

Store retained previews in the Change's `ui-preview/` directory or another versioned review location. They are supporting assets, not a sixth DAG artifact. Create mock-data prototypes before B as design preparation, keeping them separate from production business implementation. Persist selected direction, alternatives/rationale, state coverage, reuse/new rules/exceptions and verification plan in Design. Persist precise proposed shared-rule changes in Contract Impact; Tasks update the stable contract after B and before production implementation.

Present previews in Gate B's existing three-section review with contract changes, Design and Tasks. One B decision approves the whole plan; there is no UI-only Gate. Bind previews and their supporting assets in the existing approval `note` source fingerprints. An explicit approval of a current review includes its UI scope; a casual preference or feedback is not Gate approval. Run deterministic validation before presenting and after recording B. Approved preview content changes invalidate that review; show the affected revision and renew the same B before applying changed scope. Restore missing retained assets rather than inventing an approved design.

During implementation, use the approved UI contract and framework Skill. Corrections within approved behavior/style proceed; changed shared rules or substantial approved interaction require renewed B, and changed product intent/ACs require A. Do not promote accidental CSS or every page-specific decision into shared rules.

## Verify and accumulate

Plan the applicable UI checks from [Scope UI checks](#scope-ui-checks) in Tasks and record actual results in Evidence. Include target viewport/state screenshots with the application revision and compare with the approved preview and current UI contracts. Browser/tool limitations for required checks remain failed/blocked evidence until resolved or accepted through existing online-manual exception rules.

Gate C assesses UI evidence with all other delivery evidence under existing archive policy; add no extra approval. Keep verified shared rules in the current UI contract, page exceptions narrowly scoped, and iteration history in Git/archived Changes. Each later page starts from that current foundation.

Completion: required capabilities are available and reviewed, B binds a reviewable UI plan, implementation follows the single current UI contract, and C has evidence of the affected UI outcomes.
