import { label as pretty } from "../../utils/format";

/**
 * Simple dependency-free SVG column chart.
 * data: [{ label, value }]   - or pass an object like {pending: 3, paid: 7} via `fromObject`.
 */
export default function BarChart({ data = [], fromObject, height = 200, color = "#137a44", format = (v) => v }) {
  const rows = fromObject ? Object.entries(fromObject).map(([k, v]) => ({ label: pretty(k), value: Number(v) })) : data;
  if (!rows.length || rows.every((r) => !r.value)) return <p className="muted small center" style={{ padding: "2rem 0" }}>No data for this period.</p>;
  const max = Math.max(...rows.map((r) => r.value), 1);
  const w = 100 / rows.length;
  return (
    <div style={{ overflowX: "auto" }}>
      <svg viewBox={`0 0 ${Math.max(rows.length * 70, 300)} ${height + 50}`} style={{ width: "100%", minWidth: rows.length * 56 }} role="img" aria-label="Bar chart">
        {rows.map((r, i) => {
          const bw = 40, gap = 70, x = i * gap + 15;
          const h = (r.value / max) * height;
          return (
            <g key={r.label}>
              <rect x={x} y={height - h + 14} width={bw} height={h} rx="5" fill={color} opacity=".9" />
              <text x={x + bw / 2} y={height - h + 8} fontSize="11" textAnchor="middle" fill="#14231b" fontWeight="700">{format(r.value)}</text>
              <text x={x + bw / 2} y={height + 32} fontSize="9.5" textAnchor="middle" fill="#5d6d64">{r.label.length > 11 ? r.label.slice(0, 10) + "…" : r.label}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
