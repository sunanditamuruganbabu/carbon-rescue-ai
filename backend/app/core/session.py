"""
Lightweight client-session scoping.

This is NOT a real authentication system -- there are no accounts or
passwords, by deliberate hackathon scope (see SECURITY.md). What it
*does* fix is broken object-level authorization (OWASP API1): without
this, any client could read or delete any other client's saved
entries just by guessing/incrementing an integer id.

The frontend generates a random opaque id once (stored in
localStorage) and sends it as `X-Session-Id` on every request. The
backend uses it purely to partition rows -- it proves nothing about
identity and grants no real security boundary against a determined
attacker who copies someone else's id, but it closes the trivial
"just change the URL" enumeration case for an unauthenticated demo
app, which is the realistic threat model here.
"""

from fastapi import Header, HTTPException

MIN_SESSION_ID_LEN = 8
MAX_SESSION_ID_LEN = 128


def get_session_id(x_session_id: str | None = Header(default=None)) -> str:
    """FastAPI dependency: require and validate the X-Session-Id header."""
    if x_session_id is None or not (MIN_SESSION_ID_LEN <= len(x_session_id) <= MAX_SESSION_ID_LEN):
        raise HTTPException(
            status_code=400,
            detail=(
                "Missing or invalid X-Session-Id header "
                f"(expected {MIN_SESSION_ID_LEN}-{MAX_SESSION_ID_LEN} characters)."
            ),
        )
    return x_session_id
