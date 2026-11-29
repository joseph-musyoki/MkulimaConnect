import { useCallback, useEffect, useRef, useState } from "react";
import { errorMessage } from "../utils/format";

/** const { data, loading, error, reload } = useFetch(() => service.call(), [deps]) */
export default function useFetch(fn, deps = [], { skip = false } = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(!skip);
  const [error, setError] = useState("");
  const fnRef = useRef(fn);
  fnRef.current = fn;

  const run = useCallback(async () => {
    setLoading(true);
    setError("");
    try { setData(await fnRef.current()); } catch (e) { setError(errorMessage(e)); } finally { setLoading(false); }
  }, []);

  useEffect(() => { if (!skip) run(); }, [...deps, skip]); // eslint-disable-line
  return { data, loading, error, reload: run, setData };
}
