import { useCallback, useState } from "react";

/**
 * Wraps an async API call with consistent loading/error/data state so
 * every page handles the three UI states (loading, error, success) the
 * same way instead of each page reinventing it.
 */
export function useAsyncAction() {
  const [status, setStatus] = useState("idle"); // idle | loading | error | success
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  const run = useCallback(async (fn) => {
    setStatus("loading");
    setError(null);
    try {
      const result = await fn();
      setData(result);
      setStatus("success");
      return result;
    } catch (err) {
      setError(err.message || "Something went wrong.");
      setStatus("error");
      return null;
    }
  }, []);

  return { status, error, data, run, setData };
}
