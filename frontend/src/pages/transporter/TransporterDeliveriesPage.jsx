import { MapPin } from "lucide-react";
import { useState } from "react";
import Alert from "../../components/common/Alert";
import EmptyState from "../../components/common/EmptyState";
import Modal from "../../components/common/Modal";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import Timeline from "../../components/orders/Timeline";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { logisticsService } from "../../services/logisticsService";
import { getPosition } from "../../utils/geo";

const TABS = [["active", "Active"], ["done", "Completed"]];
const DONE = ["delivered", "returned"];

export default function TransporterDeliveriesPage() {
  const { data, loading, error, reload } = useFetch(() => logisticsService.list(), []);
  const [tab, setTab] = useState("active");
  const [run, busy] = useAction();
  const [confirmFor, setConfirmFor] = useState(null);
  const [code, setCode] = useState("");
  const [track, setTrack] = useState(null);

  const go = async (fn, msg) => { if (await run(fn, msg)) { reload(); return true; } };
  // Status updates attach a GPS point when the phone allows it (event-based tracking).
  const update = async (d, status, extra = {}) => { const pos = await getPosition(); return go(() => logisticsService.updateStatus(d.id, { status, ...(pos || {}), ...extra }), "Status updated"); };

  const rows = (data || []).filter((d) => (tab === "done") === DONE.includes(d.status));
  const actions = (d) => ({
    assigned: <button className="btn btn-primary btn-sm" disabled={busy} onClick={() => go(() => logisticsService.accept(d.id), "Delivery accepted")}>Accept job</button>,
    accepted: <button className="btn btn-primary btn-sm" disabled={busy} onClick={() => update(d, "pickup_confirmed", { location_note: "Collected from farm" })}>Confirm pickup</button>,
    pickup_confirmed: <button className="btn btn-primary btn-sm" disabled={busy} onClick={() => update(d, "in_transit")}>Start trip</button>,
    in_transit: <div className="row wrap"><button className="btn btn-primary btn-sm" onClick={() => setConfirmFor(d)}>Confirm delivery</button>
      <button className="btn btn-danger btn-sm" onClick={() => { const n = window.prompt("Why could the delivery not be completed?"); if (n) update(d, "failed_delivery", { notes: n }); }}>Failed</button></div>,
    failed_delivery: <button className="btn btn-outline btn-sm" onClick={() => update(d, "in_transit")}>Retry delivery</button>,
  }[d.status]);

  return (
    <div>
      <h1>My Deliveries</h1>
      <div className="tabs">{TABS.map(([v, l]) => <button key={v} className={`tab${tab === v ? " active" : ""}`} onClick={() => setTab(v)}>{l}</button>)}</div>
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : !rows.length ? <EmptyState emoji="🚚" title="No deliveries here" /> : (
        <div className="stack">
          {rows.map((d) => (
            <div className="card" key={d.id}>
              <div className="row between wrap"><b>Order {d.order_reference}</b><StatusBadge status={d.status} /></div>
              <div className="stack small" style={{ margin: ".6rem 0" }}>
                <div className="row"><MapPin size={16} color="#0f6b3a" /> <span><b>Pick up:</b> {d.collection_location}</span></div>
                <div className="row"><MapPin size={16} color="#c0392b" /> <span><b>Deliver to:</b> {d.destination}</span></div>
                {d.delivery_instructions && <div className="muted">Note: {d.delivery_instructions}</div>}
              </div>
              <div className="row wrap">{actions(d)}<button className="btn btn-ghost btn-sm" onClick={async () => setTrack({ d, events: await logisticsService.tracking(d.id) })}>Timeline</button></div>
            </div>
          ))}
        </div>
      )}
      {confirmFor && (
        <Modal title="Confirm delivery" onClose={() => setConfirmFor(null)}>
          <p className="small muted">Ask the buyer for their 6-digit delivery code.</p>
          <input className="input" inputMode="numeric" maxLength={6} value={code} onChange={(e) => setCode(e.target.value)} placeholder="000000" />
          <button className="btn btn-primary btn-block" style={{ marginTop: ".8rem" }} disabled={busy || code.length < 6} onClick={async () => { if (await go(() => logisticsService.confirm(confirmFor.id, code), "Delivery confirmed!")) { setConfirmFor(null); setCode(""); } }}>Confirm</button>
        </Modal>
      )}
      {track && <Modal title={`Order ${track.d.order_reference}`} onClose={() => setTrack(null)}><Timeline events={track.events} /></Modal>}
    </div>
  );
}
