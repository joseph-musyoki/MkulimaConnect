import { label } from "../../utils/format";

/** Horizontal bars from an object like {pending: 3, paid: 7} */
export default function BreakdownBars({ data = {} }) {
  const max = Math.max(1, ...Object.values(data));
  return (
    <div className="stack">
      {Object.entries(data).map(([k, v]) => (
        <div key={k}><div className="row between small"><span>{label(k)}</span><b>{v}</b></div>
          <div className="bar"><div style={{ width: `${(v / max) * 100}%` }} /></div></div>
      ))}
    </div>
  );
}
