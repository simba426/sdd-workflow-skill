# Application development standards

These standards govern this application's code. Before changing code, read the sections for the affected area and apply them within the authorized scope. Replace or extend them through an explicit, reviewed change to this file.

## Backend

### API contract

- Use HTTP status codes for the outcome class: `2xx` success, `4xx` client or business rejection, `5xx` server or upstream failure. Return resources and collections directly in successful responses; do not wrap them in an envelope.
- Return every failure as RFC 9457 Problem Details (`application/problem+json`) through `problem_response`. Include `title`, `status`, the stable machine-readable `code` from `ErrorCode`, the request path as `instance`, and `requestId`. Add new codes to `ErrorCode` rather than inventing ad hoc strings.
- Raise `AppError(ErrorCode.XXX, detail)` for expected rejections. Write `detail` for the end user, without internal identifiers or stack information. Omit `detail` for internal failures.
- Validation failures use `422` with an `errors` list of locations and messages. Never echo submitted input values.
- Accept `page` (1-based) and `pageSize` query parameters for collections and return `Page[T]` (`items`, `total`, `page`, `pageSize`, `totalPages`).

```typescript
interface Problem {
  type: string        // "about:blank" unless a documented problem type exists
  title: string
  status: number
  detail?: string     // end-user explanation for 4xx
  instance?: string
  code: string        // stable ErrorCode value
  requestId?: string
  errors?: { loc: (string | number)[], msg: string, type: string }[]
}

interface Page<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}
```

### Logging and exception handling

- Record the original stack and operation context for internal failures. Log propagating exceptions at the final handling boundary. Log exceptions at the catch site when processing continues, including in background jobs.
- Preserve the cause when translating exceptions. In Python use `logger.exception(...)` or `exc_info=True` with the original exception, `raise ... from exc` for chaining, or `AppError(..., cause=exc)` for an internal failure handled at the API boundary.
- Log expected validation, authorization and business rejections with their stable code and useful context. Reserve stack traces for unexpected faults and keep backend stacks server-side.
- Include the request or task ID and outcome in key logs. Omit tokens, passwords, authorization headers and full request bodies.

## Frontend

### API client and error handling

- Treat any non-`2xx` response as a failure. Use the Problem `code` for branching, show `detail` for expected rejections, and show a localized generic message for `5xx` and network failures.
- Show one notification per API failure and propagate a typed `ApiError` to the caller. Preserve the original stack of frontend runtime errors and unhandled Promise rejections in the diagnostic console.
- Keep transport details inside `src/api/`. Pages and components call the API client and never depend on the wire format of errors.

### Screens and components

- Build screens from the bundled design-system components (`AppShell`, `PageHeader`, `Toolbar`, `FilterBar`, `DataTable`, `PaginationControls`, `StatusTag`, `StatCard`, `DescriptionList`, `FormDrawer`, `ConfirmDialog`, `EmptyState`, `ErrorState`, `UiIcon`) and semantic `--ds-*` tokens. Prefer a suitable component from `src/components/` or Element Plus before building a custom primitive.
- Cover loading, empty, error (with `code`/`requestId` and retry) and permission states on data-bearing views. Never use raw hex colors in page styles or rely on color alone to convey status.
- Reuse the project's palette, typography, interaction patterns and shared components in both light and dark token sets. Maintain theme tokens centrally in `src/theme.css` and follow the current project UI contract for approved values and patterns.

## Tests and dependencies

- Add focused tests for affected business behavior, error handling and contract changes. Run `python -m pytest tests -q` from `backend/` and `npm test` and `npm run build` from `frontend/`, or the replacement commands the project has since configured. The frontend build includes type checking.
- Commit the npm lockfile once dependencies are resolved. Add authentication, database or cloud services when the project needs them.
