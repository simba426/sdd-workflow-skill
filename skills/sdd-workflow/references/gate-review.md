# Human Gate review

## Prepare the decision

Before asking for a human Gate approval, finish the authorized source drafts and their checks, then use `assets/templates/gate-review.md` to present the review directly in the conversation when its complete content is comfortably readable in one response. Use a file only when extensive definitions/tables/flows would make the response unwieldy or the user requests a saved copy. In that case write `<paths.cache>/gate-reviews/<subject-id>/gate-<letter>.md` using configured cache and provide its link. Keep file reviews outside managed PRD, contract and OpenSpec artifact locations; retain the five-artifact DAG and Gate record owners. A normal inline review creates no review Markdown file.

Leave reviews unversioned unless the user requests a retained copy; a retained review remains a derived snapshot.

Generate only the review needed for the next requested decision. Gate B uses one review covering contract changes, Design and Tasks with one decision; do not create a separate implementation review or decision. Gate C covers archive. When archive confirmation is not required and there are no verification exceptions, introduce no approval request.

Use exactly three content sections: (1) approval scope, (2) core behavior and changes, (3) choices, impacts and questions. Keep section 1 brief and devote most of the review to sections 2 and 3. Explain the whole relevant flow in connected prose, with enough context, causal links, examples and failure/boundary behavior to understand how it works and where problems may occur. Prefer readability and normal information density over compressed bullets or a word/screen budget. Tables and diagrams support the explanation. Present this delivery's changes, briefly recalling approved context when needed.

Identify the full subject ID and what approval permits in section 1. Explain core behavior in section 2; put recommendations, reasons/costs, material technical details, impacts, risks and unresolved questions together in section 3. Distinguish blockers from assumptions. Preserve permissions, destructive data changes, migration, compatibility, cross-module effects and external authority/cost when relevant. The reading view has no approval-command tutorial, source/version table, fingerprint display, metadata footer, separate technical appendix or extra workflow-status list. Decision binding is persisted separately below; human approval still follows the subject/action requirements in SKILL.md.

## Select Gate content

| Gate | Decision-focused content | Primary sources |
|---|---|---|
| A Product | Problem/users; scope and boundaries; core scenarios and business rules; observable acceptance outcomes; product choices and unresolved decisions. Keep technical definitions in the Change. | PRD Requirements, ACs, scenarios, boundaries |
| B Delivery Planning | Current → proposed behavior; table purposes and changed DDL; API inputs/results, authorization and errors; state/module/event/data flows and failure handling; compatibility/migration; delivery approach and task outcomes; dependencies/tools/services with exact versions, purpose and necessity; runtime/deployment/permission/cost impacts; rollout, rollback and verification. | Contract Impact, current contracts, Design and Tasks |
| C Verification/Archive | Delivered outcomes; critical AC/Rule evidence; actual local failures/gaps and corresponding online manual acceptance; explicitly accepted exceptions, residual risk and follow-up; delivery references; what archive approval permits. | Evidence, completed Tasks, validation/drift results |

For Gate B integrate full proposed DDL for affected tables/alterations into section 3 using the project's dialect, alongside an explanation of table purpose and meaningful design choices. Show only affected definitions. Section 2 explains scenarios and the overall flow; section 3 contains exact API definitions, detailed module interactions and other technical definitions together with their rationale and implications. Omit irrelevant categories instead of listing empty boilerplate. Never invent definitions to fill a review; first persist a supported proposal or expose the missing decision in its owner. If the complete three-part view is unwieldy, use the file fallback without truncating essential definitions or splitting the approval.

Disclose dependency changes and their contract/implementation implications together at Gate B; ordinary dependencies add no Gate.

For UI changes, [ui-workflow.md](ui-workflow.md) supplies A's UX outcomes, B's viewable proposal/state coverage and current-style impact, and C's actual UI evidence. Integrate these into the same three sections and one decision. B source bindings include preview entry files and all decision-bearing supporting assets, with their content hashes; validate those bindings before approval or apply.

## Bind review to sources

Before presenting a review, persist its source binding in the Gate owner's existing `note`: subject/Gate, presentation time with project timezone, `inline` or file reference, exact source paths/section or REQ/AC/Rule references, and SHA-256 of the source files as read. Include relevant configuration/current contracts, not just the owner. Preserve prior notes and decision history; use fingerprints of the reviewed content before this metadata update. The binding is internal approval bookkeeping and is not shown in the reading view. The review has no independent normative authority. Persist feedback in owning drafts before presenting a revised review; apply successor-PRD rules when approved intent changes.

Before recording an approval tied to a presented review, compare its sources with the current files. Gate B fingerprints must cover Contract Impact, Design and Tasks as well as relevant configuration/current contracts. If decision-bearing content changed, show the change and regenerate the affected review before requesting approval; keep that decision pending rather than approving the old review for new content. When a later revision changes approved contract or implementation scope, preserve the prior decision history in its owner and obtain renewed combined B approval before applying the changed scope. Revisit only affected Gates. Approval/lifecycle metadata updates alone do not require renewed approval.

Keep the three decisions in PRD `approval`, Contract Impact `review`, and Evidence `archive_review`. On approval retain the reviewed source binding in `note` and record actor/time/source in the existing fields. An inline presentation or deleted cache file does not invalidate a persisted approval or block recovery. Honor an unambiguous direct approval of the current subject without requiring a review file or another confirmation; provide the current three-part view in the same interaction. If the instruction approves a stale presented version, resolve source changes first. Preserve legacy approvals as described in [workflow-core.md](workflow-core.md).

Completion criterion: the reviewer can understand the approval scope, overall flow, technical choices, impacts and possible problems from the three-part view without reopening source documents. The Agent can trace the presented version and recover all decisions and workflow state from the persisted owners.
