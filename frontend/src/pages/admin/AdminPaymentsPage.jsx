import { useState } from "react";
import { Link } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Modal from "../../components/common/Modal";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import DataTable from "../../components/dashboard/DataTable";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { orderService } from "../../services/orderService";
import { paymentService } from "../../services/paymentService";
import { formatDateTime, ksh } from "../../utils/format";

export default function AdminPaymentsPage() {
  const rec = useFetch(() => paymentService.reconciliationList(), []);
  const due = useFetch(() => orderService.list({ status: "delivered" }), []);
  const [run, busy] = useAction();
  const [pay, setPay] = useState(null);
  const [ref, setRef] = useState("");

  return (
    <div className="stack">
      <h1>Payments</h1>
      <Alert type="info">Payout recording is a workflow record only — MkulimaConnect does not hold or move M-Pesa funds.</Alert>
      <h2>Needs reconciliation</h2>
      <Alert>{rec.error}</Alert>
      {rec.loading ? <Spinner /> : (
        <DataTable rows={rec.data || []} empty="All payments are settled 🎉" columns={[
          { key: "id", header: "#" }, { key: "order_reference", header: "Order", render: (p) => <Link to={`/orders/${p.order}`}>{p.order_reference}</Link> },
          { key: "amount", header: "Amount", render: (p) => ksh(p.amount) }, { key: "phone_number", header: "Phone" },
          { key: "status", header: "Status", render: (p) => <StatusBadge status={p.status} /> }, { key: "initiated_at", header: "Started", render: (p) => formatDateTime(p.initiated_at) },
          { key: "act", header: "", render: (p) => <button className="btn btn-outline btn-sm" disabled={busy} onClick={async () => { await run(() => paymentService.reconcile(p.id), "Checked with M-Pesa"); rec.reload(); }}>Check with M-Pesa</button> }]} />
      )}
      <h2>Delivered — farmer payout due</h2>
      {due.loading ? <Spinner /> : (
        <DataTable rows={due.data || []} empty="No payouts waiting." columns={[
          { key: "reference", header: "Order", render: (o) => <Link to={`/orders/${o.id}`}>{o.reference}</Link> }, { key: "farmer_name", header: "Farmer" },
          { key: "subtotal", header: "Produce value", render: (o) => ksh(o.subtotal) },
          { key: "act", header: "", render: (o) => <button className="btn btn-primary btn-sm" onClick={() => setPay(o)}>Record payout</button> }]} />
      )}
      {pay && (
        <Modal title={`Record payout — ${pay.reference}`} onClose={() => setPay(null)}>
          <div className="field"><label>Payout reference (e.g. M-Pesa B2C / bank ref)</label><input className="input" value={ref} onChange={(e) => setRef(e.target.value)} /></div>
          <button className="btn btn-primary btn-block" disabled={busy || !ref} onClick={async () => { if (await run(() => paymentService.recordRelease(pay.id, { release_reference: ref }), "Payout recorded; order completed")) { setPay(null); setRef(""); due.reload(); } }}>Save</button>
        </Modal>
      )}
    </div>
  );
}
