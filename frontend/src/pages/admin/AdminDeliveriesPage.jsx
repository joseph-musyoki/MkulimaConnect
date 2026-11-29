import { useState } from "react";
import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import DataTable from "../../components/dashboard/DataTable";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { adminService } from "../../services/adminService";
import { logisticsService } from "../../services/logisticsService";

const TABS = [["", "All"], ["unassigned", "Needs transporter"], ["in_transit", "In transit"], ["failed_delivery", "Failed"], ["delivered", "Delivered"]];

export default function AdminDeliveriesPage() {
  const [status, setStatus] = useState("unassigned");
  const { data, loading, error, reload } = useFetch(() => logisticsService.list({ status: status || undefined }), [status]);
  const transporters = useFetch(() => adminService.transporters(), []);
  const [run, busy] = useAction();
  const [pick, setPick] = useState({}); // deliveryId -> transporterId

  return (
    <div>
      <h1>Deliveries</h1>
      <div className="tabs">{TABS.map(([v, l]) => <button key={v} className={`tab${status === v ? " active" : ""}`} onClick={() => setStatus(v)}>{l}</button>)}</div>
      <Alert>{error || transporters.error}</Alert>
      {loading ? <Spinner /> : (
        <DataTable rows={data || []} empty="No deliveries in this view." columns={[
          { key: "order_reference", header: "Order" }, { key: "collection_location", header: "From" }, { key: "destination", header: "To" },
          { key: "transporter_name", header: "Transporter", render: (d) => d.transporter_name || "—" }, { key: "status", header: "Status", render: (d) => <StatusBadge status={d.status} /> },
          { key: "act", header: "Assign", render: (d) => ["unassigned", "assigned"].includes(d.status) && (
            <div className="row">
              <select className="input" style={{ width: 190 }} value={pick[d.id] || ""} onChange={(e) => setPick({ ...pick, [d.id]: e.target.value })}>
                <option value="">Choose transporter…</option>
                {(transporters.data || []).map((t) => <option key={t.id} value={t.id}>{t.full_name}{t.company_name ? ` (${t.company_name})` : ""}</option>)}
              </select>
              <button className="btn btn-primary btn-sm" disabled={busy || !pick[d.id]} onClick={async () => { await run(() => logisticsService.assign(d.id, pick[d.id]), "Transporter assigned"); reload(); }}>Assign</button>
            </div>) }]} />
      )}
    </div>
  );
}
