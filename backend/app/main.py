"""
Application entrypoint.

Wires together routers, CORS, rate limiting, structured logging, and
a global exception handler so unexpected errors never leak stack
traces to clients (a basic but real security requirement).
"""

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.limiter import limiter
from app.routers import coach, footprint, simulator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("carbon_platform")

settings = get_settings()

# Creates tables on startup if they don't exist. Fine for SQLite/hackathon
# scope; a production deployment would use Alembic migrations instead.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Carbon Footprint Awareness Platform",
    description="Calculate, simulate, and get personalized coaching on your carbon footprint.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """
    Baseline security headers on every response.

    This is a JSON API (no HTML is served by this app, so a content
    Content-Security-Policy isn't meaningful here), but these headers
    are cheap, broadly recommended, and protect against the API
    response ever being embedded/sniffed unexpectedly -- e.g. if a
    client mistakenly renders a JSON error body as HTML.
    """
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Never leak internal error details (stack traces, file paths) to clients."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(footprint.router, prefix="/api")
app.include_router(simulator.router, prefix="/api")
app.include_router(coach.router, prefix="/api")


@app.get("/api/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}
