# Human Gate review

## Prepare the decision

Before asking for a human Gate approval, finish the authorized source drafts and their checks, then use `assets/templates/gate-review.md` to write a temporary review at `<paths.cache>/gate-reviews/<subject-id>/gate-<letter>.md`. Resolve the cache from configuration. Link the file in the response with a short statement of the decision and blockers. Keep reviews outside managed PRD, contract, and OpenSpec artifact locations; retain the existing five-artifact DAG and Gate record owners.

Leave reviews unversioned unless the user requests a retained copy; a retained review remains a derived snapshot.

Generate only the review(s) needed for the next requested decisions. B and C may share one file with separate decision scopes and approval instructions when both are ready for human review. When C or D is not required by policy, introduce no approval request; disclose relevant implementation/dependency or verification information in the current review or response.

Aim for one or two screens of main text, approximately 500–1000 Chinese characters or a comparable reading effort in other languages. This is a target, not a reason to omit material information. Put exact technical definitions in an appendix and link supporting source sections; keep source/version bookkeeping in collapsed details or an end appendix. Present only this delivery's changes and decisions; reference previously approved context briefly. Split independent decisions when complexity warrants it.

State what approval permits, the core behavior or change, recommended choices with reasons and costs, material impacts, unresolved questions, and the exact approval instruction containing the full subject ID. Distinguish blockers from non-blocking assumptions; keep blocked decisions pending. Preserve permissions, destructive data changes, migration, compatibility, cross-module effects, external authority/cost, and other material risks even when they increase length. Summaries and diagrams must be faithful to linked sources.

## Select Gate content

| Gate | Decision-focused content | Primary sources |
|---|---|---|
| A Product | Problem/users; scope and boundaries; core scenarios and business rules; observable acceptance outcomes; product choices and unresolved decisions. Keep technical definitions in the Change. | PRD Requirements, ACs, scenarios, boundaries |
| B Contract | Current → proposed behavior; affected table purposes and exact changed DDL; core API purposes, methods/paths, key inputs/results, authorization and errors; core logic/state transitions, module calls/events/data interactions and failure handling; compatibility and migration. Explain meaningful keys, constraints and indexes. | Contract Impact's proposed changes, referenced current contracts, Design rationale |
| C Implementation | Delivery approach and task outcomes; implementation trade-offs; added/upgraded/replaced libraries, SDKs, tools and services with exact versions, purposes and necessity; configuration/runtime/deployment/permission/cost effects; rollout, rollback and verification. | Design, Tasks, referenced Contract Impact |
| D Verification/Archive | Delivered outcomes; critical AC/Rule evidence and verification limits; failures/blockers or accepted risks; delivery references; what archive approval permits. | Evidence, completed Tasks, validation/drift results |

For Gate B include full proposed DDL for affected tables/alterations in the review appendix, using the project's database dialect; explain table purpose and meaningful design choices in the main text. Show only affected definitions. Use compact API tables and a short flow or diagram for core logic and cross-module interactions. Mark inapplicable categories with a brief reason. Never invent missing definitions to fill a review; first persist a supported proposal or expose the missing decision in its owner.

When a dependency changes a data/interface/behavior/module contract, disclose that impact at B as well as the dependency/version and implementation implications at C. If C is not required, still expose dependency changes in the planning review without adding a Gate.

## Bind review to sources

List exact source paths and section/REQ/AC/Rule references, generation time with the project timezone, and SHA-256 of source files as read. Include relevant configuration/current-contract sources, not just the Gate owner. These fingerprints identify the presented version; the review has no independent normative authority. Persist reviewer feedback in the owning drafts first, then regenerate the review. Apply successor-PRD rules to changes in approved product intent.

Before recording an approval tied to a presented review, compare its sources with the current files. If decision-bearing content changed, show the change and regenerate the affected review before requesting approval; keep that decision pending rather than approving the old review for new content. When a later revision changes already approved contract impact or implementation authorization scope, preserve the prior decision history in its owner and obtain renewed B or configured C approval before applying the changed scope. Revisit only affected Gates. Approval/lifecycle metadata updates alone do not require renewed approval.

Keep decisions in the existing PRD `approval`, Contract Impact `review`, Tasks `implementation_authorization`, or Evidence `archive_review`. Add the reviewed source fingerprints and review reference to the existing record's `note`; do not introduce a new approval schema. A deleted cache review does not invalidate a persisted approval or block recovery. Honor an unambiguous direct approval of the current subject without demanding a prior review file or another confirmation; provide the current review in the same interaction. If the instruction explicitly approves a stale presented version, resolve the source changes before recording it.

Completion criterion: the reviewer can identify the authorized scope, core logic, material technical changes, choices and blockers from the review, and trace each conclusion to its source; all Gate decisions and workflow state remain recoverable from their persisted owners.
