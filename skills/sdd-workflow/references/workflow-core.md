# Workflow core

## Keep ownership singular

- PRD owns problem, users, scope, Requirements, Acceptance Criteria, and critical scenarios.
- Feature Rule owns current normative behavior and business boundaries.
- Specialized Contract owns precise API, data, UI, event, deployment, or other domain structure.
- Delivery Change owns delivery scope, contract impact, design, Tasks, Evidence, and delivery references.
- Git and archived Changes own history; current contracts describe only the present.

Use stable references across owners. Keep approved PRD normative content immutable; create a successor PRD when product intent or Acceptance Criteria change.

Keep source documents complete, concise, and human-readable: state each fact once in its owner, reference it elsewhere, and remove unused optional template sections. Human approval uses a derived decision-focused review; source documents remain available for inspection.

## Enforce lifecycle gates

| Gate | Required result | Record owner |
|---|---|---|
| A Product Approval | Product intent is complete and explicitly approved | PRD `approval` |
| B Delivery Planning Approval | Contract impacts, Design, dependencies and Tasks are reviewed and approved together | `contract-impact.md` `review` |
| C Verification/Archive | Delivery and Evidence are complete; local verification gaps have online manual evidence and explicit human acceptance | `evidence.md` `archive_review` |

An agent may draft and check each Gate; it never supplies a human decision.

Gates protect transitions, not drafting. Gate A protects creation of a product Change, Gate B protects both contract application and implementation, and configured Gate C protects archive. Draft Design and Tasks may be prepared while Gate B is pending so reviewers can assess the complete plan before one approval.

Legacy `workflow.implementation_authorization` is accepted for configuration compatibility but creates no separate Gate. Preserve old contract/implementation approvals as history; recognize their combined scope when both applicable decisions are already satisfied. An old contract-only approval does not authorize an unreviewed implementation plan. Legacy Gate D means archive; recover by its `archive_review` owner, never interpret an old implementation Gate C as archive approval.

Use [gate-review.md](gate-review.md) before requesting a human Gate decision and when checking whether a review still matches its sources. Reviews are disposable derived views; approval records remain in the owners above.

## Preserve invariants

1. Maintain one current source for each normative fact.
2. Require an approved PRD before adding or changing business intent or Acceptance Criteria. Restore existing required behavior through a bugfix Change; classify routine maintenance using [maintenance.md](maintenance.md).
3. Mark unknown historical origin as legacy; do not invent a PRD.
4. Approve contract impact, then update current contracts before implementation.
5. Return to PRD when implementation reveals product-scope or Acceptance-Criteria changes.
6. Keep PRD, REQ, AC, Rule, Decision, and Change IDs stable and unique.
7. Archive only with Evidence coverage for critical ACs and Rules.
8. Derive recoverable state from artifacts, never chat history.
9. Generate snapshots and reports from stable contracts in one direction.

Use `blocked` as an execution condition with reason, release condition, and owner; do not add it as a lifecycle state.
