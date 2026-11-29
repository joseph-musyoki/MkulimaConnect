import { label as pretty } from "../../utils/format";

const COLORS = ["#137a44", "#7ed321", "#2b7bd1", "#e0a21b", "#c0392b", "#8e6bbf", "#5d6d64", "#17a2a2"];

/** Donut chart + legend from an object like {pending: 3, paid: 7}. */
export default function DonutChart({ data = {}, centerLabel = "Total" }) {
  const entries = Object.entries(data).filter(([, v]) => Number(v) > 0);
  const total = entries.reduce((s, [, v]) => s + Number(v), 0);
  if (!total) return <p className="muted small center" style={{ padding: "2rem 0" }}>No data for this period.</p>;

  const r = 42, c = 2 * Math.PI * r;
  let offset = 0;
  return (
    <div className="row wrap" style={{ gap: "1.2rem" }}>
      <svg viewBox="0 0 120 120" width="150" height="150" role="img" aria-label="Donut chart">
        <g transform="rotate(-90 60 60)">
          {entries.map(([k, v], i) => {
            const len = (Number(v) / total) * c;
            const el = <circle key={k} cx="60" cy="60" r={r} fill="none" stroke={COLORS[i % COLORS.length]} strokeWidth="16" strokeDasharray={`${len} ${c - len}`} strokeDashoffset={-offset} />;
            offset += len;
            return el;
          })}
        </g>
        <text x="60" y="58" textAnchor="middle" fontSize="18" fontWeight="800" fill="#0f6b3a">{total}</text>
        <text x="60" y="73" textAnchor="middle" fontSize="8" fill="#5d6d64">{centerLabel}</text>
      </svg>
      <ul style={{ listStyle: "none", margin: 0, padding: 0, flex: 1, minWidth: 140 }}>
        {entries.map(([k, v], i) => (
          <li key={k} className="row small" style={{ padding: ".2rem 0" }}>
            <span style={{ width: 11, height: 11, borderRadius: 3, background: COLORS[i % COLORS.length] }} />
            <span style={{ flex: 1 }}>{pretty(k)}</span><b>{v}</b>
            <span className="muted">{Math.round((v / total) * 100)}%</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
