/**
 * Centralized API client. Every call goes through `request`, which
 * normalizes errors into a single shape the UI can render consistently
 * (loading / error / empty states across every page use this).
 */

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

const SESSION_STORAGE_KEY = "ledger_session_id";

/**
 * Opaque per-browser id sent as X-Session-Id on every request so the
 * backend can scope saved entries to this client (see backend's
 * app/core/session.py). Generated once and persisted in localStorage
 * so history survives page reloads, but it's not a real identity --
 * clearing site data starts a fresh, empty history.
 */
function getOrCreateSessionId() {
  try {
    let id = localStorage.getItem(SESSION_STORAGE_KEY);
    if (!id) {
      id =
        typeof crypto !== "undefined" && crypto.randomUUID
          ? crypto.randomUUID()
          : `sid-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      localStorage.setItem(SESSION_STORAGE_KEY, id);
    }
    return id;
  } catch {
    // localStorage unavailable (e.g. private browsing) -- fall back to an
    // in-memory id for this page load only; history just won't persist.
    return `sid-${Date.now()}-${Math.random().toString(36).slice(2)}`;
  }
}

const sessionId = getOrCreateSessionId();

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      headers: {
        "Content-Type": "application/json",
        "X-Session-Id": sessionId,
      },
      ...options,
    });
  } catch {
    throw new ApiError(
      "Can't reach the server. Check that the backend is running.",
      0
    );
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (body?.detail) {
        detail = typeof body.detail === "string" ? body.detail : detail;
      }
    } catch {
      // response wasn't JSON; keep the generic message
    }
    throw new ApiError(detail, response.status);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  calculate: (data) =>
    request("/calculate", { method: "POST", body: JSON.stringify(data) }),

  saveEntry: (data) =>
    request("/entries", { method: "POST", body: JSON.stringify(data) }),

  listEntries: () => request("/entries"),

  deleteEntry: (id) => request(`/entries/${id}`, { method: "DELETE" }),

  simulate: (baseline, adjusted) =>
    request("/simulate", {
      method: "POST",
      body: JSON.stringify({ baseline, adjusted }),
    }),

  coach: (payload) =>
    request("/coach", { method: "POST", body: JSON.stringify(payload) }),
};
