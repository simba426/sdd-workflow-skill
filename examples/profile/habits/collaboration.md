# Collaboration

Each rule states why it exists and when it does not apply. Use the reason to judge fit; do not apply rules mechanically.

1. **Commit means a local commit.** Push only when explicitly asked.
   - Why: a push publishes work that others build on.
   - Not applicable: the user asked to push or open a pull request.
2. **Keep to the named scope.** Leave adjacent code, formatting and comments unchanged.
   - Why: unrequested edits make review slower and hide the real change.
   - Not applicable: the requested change cannot work without the adjacent edit; say so.
3. **Report what was verified.** Separate checks you ran from assumptions and from user-reported facts.
   - Why: a plausible claim without evidence is costly to undo.
   - Not applicable: none.
