# PRD workshop

## Discover product intent

Distinguish new/changed business intent or Acceptance Criteria from iteration inside approved intent, restoration of already required behavior, and non-product maintenance. Use [maintenance.md](maintenance.md) for routing before requiring a PRD. Discover repository facts before asking. Ask only about unresolved product decisions whose answers would materially change scope, behavior, Acceptance Criteria, or risk acceptance. Ask at most three related questions in one turn, with no minimum number of turns. When the request already makes the product intent reviewable, ask no discovery questions.

Before creating a formal PRD, require a user/provider supplied ID and verify uniqueness across every lifecycle state. Use `assets/templates/prd.md.tmpl`; keep machine fields stable and localize presentation only.

## Build the draft

Capture problem, users, goals, scope, non-goals, compatibility, permissions, data, interaction, failures/recovery, release considerations, Requirements, Acceptance Criteria, and critical scenarios. Ensure every Requirement has observable AC coverage and high-risk ACs have critical scenarios. Exclude architecture, fields/schema, code paths, implementation Tasks, and executed test results.

For user interfaces, capture primary tasks, target device/context and observable UX outcomes at A; follow [ui-workflow.md](ui-workflow.md) for visual/interaction planning and confirmation at B.

When the user authorizes PRD creation or revision, synthesize and persist the complete reviewable draft in the same interaction once the supplied intent and repository facts are sufficient. Do not require section-by-section confirmation or extra dialogue turns. Record non-blocking uncertainty as explicit assumptions or Open Questions; ask before writing only when a missing decision prevents a coherent draft.

Move to `in-review` when every Gate A check is decidable and no blocking Open Question remains. Prepare the Gate A decision using [gate-review.md](gate-review.md). Human review may revise the draft before explicit approval.

## Approve or revise

Accept approval only when the instruction names approval intent and the complete PRD ID, such as `Approve PRD-1234`. Record actor, offset timestamp, conversation source, and note. Ordinary `confirm` does not approve.

After approval, keep normative content immutable. Add lifecycle metadata only, or create a successor PRD with `related`/`supersedes`/`superseded_by` relations when intent changes. Preserve withdrawn and superseded IDs as read-only history.

Completion criterion: Requirements, ACs, scenarios, boundaries, open questions, and Gate A state can be reviewed without the originating conversation.
