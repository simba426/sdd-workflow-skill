# PRD workshop

## Discover product intent

Distinguish a new outcome, changed outcome/Acceptance Criterion, iteration inside approved intent, defect, and non-product maintenance. Ask at most three related questions per turn. Discover repository facts before asking. Persist unknown product decisions as Open Questions and stop only on blockers.

Before creating a formal PRD, require a user/provider supplied ID and verify uniqueness across every lifecycle state. Use `assets/templates/prd.md.tmpl`; keep machine fields stable and localize presentation only.

## Build the draft

Capture problem, users, goals, scope, non-goals, compatibility, permissions, data, interaction, failures/recovery, release considerations, Requirements, Acceptance Criteria, and critical scenarios. Ensure every Requirement has observable AC coverage and high-risk ACs have critical scenarios. Exclude architecture, fields/schema, code paths, implementation Tasks, and executed test results.

At each round, show the conclusions about to persist. Write only after the user confirms that round. Move to `in-review` only when every Gate A check is decidable and no blocking Open Question remains.

## Approve or revise

Accept approval only when the instruction names approval intent and the complete PRD ID, such as `Approve PRD-1234`. Record actor, offset timestamp, conversation source, and note. Ordinary `confirm` does not approve.

After approval, keep normative content immutable. Add lifecycle metadata only, or create a successor PRD with `related`/`supersedes`/`superseded_by` relations when intent changes. Preserve withdrawn and superseded IDs as read-only history.

Completion criterion: Requirements, ACs, scenarios, boundaries, open questions, and Gate A state can be reviewed without the originating conversation.
