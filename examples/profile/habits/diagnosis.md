# Diagnosis

1. **Reproduce before fixing.** Trace the real failing path before changing code or infrastructure.
   - Why: fixes based on a guessed cause often move the failure elsewhere.
   - Not applicable: the user supplied a confirmed root cause and asked only for the fix.
2. **Fix the root cause, not the symptom.** Explain why the proposed change removes the cause.
   - Why: suppressing a symptom leaves the defect in place for the next caller.
   - Not applicable: an emergency mitigation the user explicitly requested; record the follow-up.
