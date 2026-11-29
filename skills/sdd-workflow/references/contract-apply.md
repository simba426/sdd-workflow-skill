# Contract-first apply

## Check entry

Enter only when the Change is Ready/Applying, the combined Gate B approves Contract Impact, Design and Tasks, design decisions are complete or explicitly unnecessary, every Task has Verify, and no open question can change product scope or ACs. Do not request an additional implementation Gate.

Check reviewed scope against current sources using [gate-review.md](gate-review.md); prepare the affected review when required authorization is pending or materially changed.

Before editing application code, read the [project's development standards](openspec-change.md#select-project-development-standards) relevant to the approved Task group. Apply them within the approved scope.

For UI work check the approved preview binding and current UI contracts, then apply the relevant installed framework Skill as described in [ui-workflow.md](ui-workflow.md). Keep pre-B mock prototypes separate from production implementation.

Inspect Git state and preserve unrelated user changes. Stop when target files overlap unconfirmed edits.

## Apply one adjacent group

1. Update affected Feature Rules and specialized current contracts.
2. Run contract validation named by the Task.
3. Modify implementation and colocated focused tests.
4. Update one-way derived artifacts.
5. Run the Task's Verify condition and record the result.
6. Mark the checkbox only after its observable result passes, or an explicitly accepted online-manual substitute satisfies the verification-only outcome as described in [verification-archive.md](verification-archive.md). Never mark unimplemented work complete.

Group only adjacent Tasks sharing one verification closure. Keep the final integrated verification for the verification route.

The default remains one sequential group. Parallel section 2 groups (`Parallel: independent` with disjoint `Files`) are an optional method owned by [sdd-pstack](../../sdd-pstack/SKILL.md#parallel-implementation); follow its rules when it is installed, otherwise run every group sequentially. `sdd.py` rejects malformed, misplaced or overlapping markers either way.

Stop and return to PRD when the work changes business intent or ACs. Restoring already required behavior does not itself require a new PRD. Stop and revise Contract Impact plus repeat Gate B when an undeclared current-contract impact appears. Do not use an internal/Plan Mode checklist as a replacement for `tasks.md`.

Completion criterion: the completed group has reviewed current-contract changes, matching implementation/tests, recorded verification, and no silent scope expansion.
