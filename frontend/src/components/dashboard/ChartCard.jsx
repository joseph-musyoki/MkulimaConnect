/** Titled card wrapper for charts and tables. */
export default function ChartCard({ title, subtitle, action, children }) {
  return (
    <div className="card">
      <div className="row between wrap" style={{ marginBottom: ".6rem" }}>
        <div><h3 style={{ marginBottom: 0 }}>{title}</h3>{subtitle && <div className="small muted">{subtitle}</div>}</div>
        {action}
      </div>
      {children}
    </div>
  );
}
