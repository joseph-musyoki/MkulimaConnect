import { useState } from "react";
import { useToast } from "../context/ToastContext";
import { errorMessage } from "../utils/format";

/** Wraps a button action: loading flag + success/error toast. */
export default function useAction() {
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const run = async (fn, successMessage) => {
    setBusy(true);
    try {
      const r = await fn();
      if (successMessage) toast(successMessage);
      return r;
    } catch (e) {
      toast(errorMessage(e), "error");
      return undefined;
    } finally { setBusy(false); }
  };
  return [run, busy];
}
