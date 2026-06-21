import { describe, it, expect, vi, beforeEach } from "vitest";
import { api, ApiError } from "../client";

describe("api client error handling", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("throws a network-error ApiError when fetch itself rejects", async () => {
    global.fetch = vi.fn().mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(api.listEntries()).rejects.toThrow(ApiError);
    await expect(api.listEntries()).rejects.toThrow(/reach the server/i);
  });

  it("throws an ApiError with the server-provided detail message on non-2xx", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      json: async () => ({ detail: "Entry 5 not found" }),
    });

    await expect(api.deleteEntry(5)).rejects.toThrow("Entry 5 not found");
  });

  it("falls back to a generic message when error body isn't JSON", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 500,
      json: async () => {
        throw new Error("not json");
      },
    });

    await expect(api.listEntries()).rejects.toThrow(/Request failed \(500\)/);
  });

  it("returns null for 204 No Content responses", async () => {
    global.fetch = vi.fn().mockResolvedValue({ ok: true, status: 204 });
    const result = await api.deleteEntry(1);
    expect(result).toBeNull();
  });

  it("returns parsed JSON body on success", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ total_kg_co2_year: 4200 }),
    });
    const result = await api.calculate({});
    expect(result.total_kg_co2_year).toBe(4200);
  });

  it("attaches an X-Session-Id header so entries are scoped per client", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => [],
    });
    await api.listEntries();
    const [, options] = global.fetch.mock.calls[0];
    expect(options.headers["X-Session-Id"]).toBeTruthy();
    expect(typeof options.headers["X-Session-Id"]).toBe("string");
  });
});
