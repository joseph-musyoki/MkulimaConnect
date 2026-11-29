import { Download } from "lucide-react";

// Client-side CSV export. rows: array of flat objects.
export default function ExportCsvButton({ rows = [], filename = "report.csv" }) {
  const download = () => {
    if (!rows.length) return;
    const cols = Object.keys(rows[0]);
    const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
    const csv = [cols.join(","), ...rows.map((r) => cols.map((c) => esc(r[c])).join(","))].join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: filename });
    a.click();
    URL.revokeObjectURL(url);
  };
  return <button className="btn btn-outline btn-sm" onClick={download} disabled={!rows.length}><Download size={15} /> Export CSV</button>;
}
