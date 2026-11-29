import Alert from "../../components/common/Alert";
import EmptyState from "../../components/common/EmptyState";
import Spinner from "../../components/common/Spinner";
import useFetch from "../../hooks/useFetch";
import { notificationService } from "../../services/notificationService";
import { formatDateTime } from "../../utils/format";

export default function NotificationsPage() {
  const { data, loading, error, reload } = useFetch(() => notificationService.list(), []);
  const read = async (n) => { if (!n.is_read) { await notificationService.markRead(n.id); reload(); } };
  return (
    <div style={{ maxWidth: 760, margin: "0 auto" }}>
      <h1>Notifications</h1>
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : !data?.length ? <EmptyState emoji="🔔" title="You're all caught up" /> : (
        <div className="stack">
          {data.map((n) => (
            <div key={n.id} className="card" style={{ borderLeft: `5px solid ${n.is_read ? "var(--line)" : "var(--lime)"}`, cursor: "pointer" }} onClick={() => read(n)}>
              <div className="row between"><b>{n.title}</b><span className="small muted">{formatDateTime(n.created_at)}</span></div>
              <p style={{ margin: ".3rem 0 0" }}>{n.message}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
