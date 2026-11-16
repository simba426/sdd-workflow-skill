# Application development

Read `application.json` for the selected starter and theme. Preserve the project's business contracts; routine formatting, local refactoring and diagnostic logging need appropriate verification but no product requirement documents. Major engineering changes use a Change; business intent or Acceptance Criteria changes use PRD and Change when SDD is configured.

## Logs and failures

- Internal failures must have an exception stack and operation context. Use `logger.exception(...)` in a Python exception handler, or `exc_info=True` with the original exception.
- Log a propagating exception at its final handling boundary. Log locally if it is caught and processing continues, including background jobs. Preserve the cause when translating exceptions (`raise ... from exc`); internal failure translations use `BusinessError(..., cause=exc)` so the API boundary records the original stack.
- Expected validation or authorization rejection uses a stable error code and necessary context, without internal-fault stack spam.
- Include the request or task ID and outcome in key logs. Never log tokens, passwords, authorization headers or full request bodies. Keep stack traces server-side.
- Frontend Vue and unhandled Promise errors keep their original stack in the diagnostic console. API error handling displays one notification per failure and propagates a typed error to callers.

## UI and verification

Use the selected theme variables and shared components for list layouts, pagination, messages and confirmation. Change theme tokens centrally rather than overriding individual pages.

Backend: `python -m pytest tests -q` from `backend/`. Frontend: `npm test` and `npm run build` from `frontend/`. Extend tests for business behavior, error handling and contract changes. Do not add authentication, database or cloud services without project need.
