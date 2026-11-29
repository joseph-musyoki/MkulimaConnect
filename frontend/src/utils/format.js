export const ksh = (v) => `KSh ${Number(v || 0).toLocaleString("en-KE", { maximumFractionDigits: 2 })}`;

export const formatDate = (iso) =>
  iso ? new Date(iso).toLocaleDateString("en-KE", { day: "numeric", month: "short", year: "numeric" }) : "—";

export const formatDateTime = (iso) =>
  iso ? new Date(iso).toLocaleString("en-KE", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "—";

export const label = (s) => (s || "").replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());

// Turns any API / network error into a readable sentence.
export function errorMessage(err) {
  const e = err?.response?.data?.error;
  if (e) {
    const d = e.details;
    if (d && typeof d === "object" && !Array.isArray(d) && !d.detail) {
      const first = Object.entries(d)[0];
      if (first) return `${first[0] === "non_field_errors" ? "" : first[0].replace(/_/g, " ") + ": "}${[].concat(first[1]).join(" ")}`;
    }
    return e.message;
  }
  if (err?.response?.data?.detail) return err.response.data.detail;
  if (err?.code === "ERR_NETWORK") return "Cannot reach the server. Is the backend running?";
  return err?.message || "Something went wrong.";
}

export const mediaUrl = (path) => (!path ? null : path.startsWith("http") ? path : path);
