import { formatDateTime, label } from "../../utils/format";

export default function Timeline({ events }) {
  return (
    <ul className="timeline">
      {events.map((e, i) => (
        <li key={i}><b>{label(e.status || e.to_status)}</b>
          <div className="small muted">{formatDateTime(e.created_at)}{(e.note || e.notes || e.location_note) ? ` · ${e.note || e.notes || e.location_note}` : ""}</div></li>
      ))}
    </ul>
  );
}
