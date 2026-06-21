# Security

## Reporting

This is a hackathon submission without a dedicated security contact. If you find an issue, please open a GitHub issue on this repository.

## Practices used in this project

- **Secrets management:** the Gemini API key is read from an environment variable (`GEMINI_API_KEY`) via `.env`, never hardcoded. `.env` is git-ignored; only `.env.example` (with no real values) is committed.
- **Input validation:** every API input is validated by Pydantic models with explicit bounds (e.g. `electricity_kwh_month` must be between 0 and 10,000) before it reaches business logic or the database. Out-of-range or malformed input is rejected with a `422` response, not silently clamped or accepted.
- **No raw SQL:** all database access goes through SQLAlchemy's ORM query builder, which parameterizes queries and avoids SQL injection by construction.
- **CORS:** restricted to an explicit allow-list of origins read from configuration (`CORS_ORIGINS`), not a wildcard.
- **Object-level access control:** every saved entry is scoped to an opaque, client-generated `X-Session-Id` header (see `app/core/session.py`). One browser/client can no longer list, read, or delete another client's entries by guessing or incrementing an id (`GET`/`DELETE /entries/{id}` and `/coach` with an `entry_id` all 404 on a session mismatch rather than leaking that the row exists). This is not real authentication -- there are no accounts or passwords -- but it closes the trivial unauthenticated-enumeration case for a single-user demo tool.
- **Rate limiting:** every API endpoint is rate-limited per client IP via `slowapi`, not just `/coach`. Read endpoints get a generous limit (the calculator's live-preview-as-you-type relies on frequent calls); write endpoints (`POST/DELETE /entries`, `/coach`) are limited more tightly, both to bound abuse and to bound cost exposure on the endpoint that may call an external paid API.
- **Security response headers:** every response sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, a restrictive `Permissions-Policy`, and HSTS (see `add_security_headers` in `app/main.py`).
- **Error handling:** a global exception handler ensures unhandled server errors return a generic `500` with no stack trace or internal file paths exposed to the client. Details are logged server-side only.
- **External API failures fail closed to a safe default:** if the Gemini API call fails or returns malformed data, the coach endpoint falls back to deterministic rule-based tips rather than erroring out or exposing the raw failure to the user.
- **Dependency pinning + scanning:** backend dependencies are pinned to specific versions in `requirements.txt`. CI runs `pip-audit` and `npm audit` on every push, and Dependabot (`.github/dependabot.yml`) opens weekly PRs for vulnerable or outdated dependencies.

## Known limitations (hackathon scope)

- No real authentication/authorization -- the `X-Session-Id` scoping above prevents casual cross-client data access but is not a security boundary against a determined attacker (anyone who obtains another client's session id can act as them). A production deployment would need real user accounts, password/OAuth-based auth, and per-user data isolation before storing real personal data.
- SQLite with no encryption at rest. Fine for local/demo use; a production deployment would use a managed database with encryption.
- The Gemini API key, once configured, is held server-side in process memory via `lru_cache`-backed settings -- never sent to the frontend.
