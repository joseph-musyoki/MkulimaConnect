import { useState } from "react";

const iso = (d) => d.toISOString().slice(0, 10);
const daysAgo = (n) => { const d = new Date(); d.setDate(d.getDate() - n); return iso(d); };

const PRESETS = [["7d", "Last 7 days", 7], ["30d", "Last 30 days", 30], ["90d", "Last 90 days", 90], ["all", "All time", null]];

/** Calls onChange({ date_from, date_to }) - empty strings mean "no limit". */
export default function DateRangeFilter({ value, onChange }) {
  const [active, setActive] = useState("all");
  const preset = (key, days) => {
    setActive(key);
    onChange({ date_from: days ? daysAgo(days) : "", date_to: "" });
  };
  const custom = (patch) => { setActive("custom"); onChange({ ...value, ...patch }); };

  return (
    <div className="row wrap" style={{ marginBottom: "1rem" }}>
      <div className="tabs" style={{ margin: 0 }}>
        {PRESETS.map(([k, l, d]) => <button key={k} className={`tab${active === k ? " active" : ""}`} onClick={() => preset(k, d)}>{l}</button>)}
      </div>
      <input type="date" className="input" style={{ width: 150 }} value={value.date_from} max={value.date_to || undefined} onChange={(e) => custom({ date_from: e.target.value })} aria-label="From date" />
      <span className="muted small">to</span>
      <input type="date" className="input" style={{ width: 150 }} value={value.date_to} min={value.date_from || undefined} onChange={(e) => custom({ date_to: e.target.value })} aria-label="To date" />
    </div>
  );
}
