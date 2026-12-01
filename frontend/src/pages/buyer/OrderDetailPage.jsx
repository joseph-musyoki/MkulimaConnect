import { useState } from "react";
import { useParams } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Modal from "../../components/common/Modal";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import NextSteps from "../../components/orders/NextSteps";
import OrderSummary from "../../components/orders/OrderSummary";
import PaymentPanel from "../../components/orders/PaymentPanel";
import Timeline from "../../components/orders/Timeline";
import { useAuth } from "../../context/AuthContext";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { logisticsService } from "../../services/logisticsService";
import { orderService } from "../../services/orderService";
import { formatDate } from "../../utils/format";

// Mirrors the backend rules in orders/state_machine.py
const BUYER_CAN_CANCEL = ["pending", "accepted", "awaiting_payment"];

export default function OrderDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const { data: order, loading, error, reload } = useFetch(() => orderService.get(id), [id]);
  const delivery = useFetch(async () => (await logisticsService.list()).find((d) => d.order === Number(id)) || null, [id, order?.status]);
  const tracking = useFetch(() => logisticsService.tracking(delivery.data.id), [delivery.data?.id], { skip: !delivery.data });
  const [run, busy] = useAction();
  const [modal, setModal] = useState(null); // 'cancel' | 'reject'
  const [reason, setReason] = useState("");
  const [code, setCode] = useState("");

  if (loading) return <Spinner />;
  if (error) return <Alert>{error}</Alert>;
  const isBuyer = user.role === "buyer", isFarmer = user.role === "farmer";

  const act = async (fn, msg) => { if (await run(fn, msg)) { setModal(null); setReason(""); reload(); } };
  const items = order.items.map((i) => ({ name: i.produce_name, unit: i.unit, quantity: i.quantity, price: i.unit_price }));
  const d = delivery.data;

  return (
    <div className="stack">
      <div className="row between wrap"><h1>Order #{order.reference}</h1><StatusBadge status={order.status} /></div>
      <p className="muted small">Placed {formatDate(order.created_at)} · {isBuyer ? `Farmer: ${order.farmer_name}` : `Buyer: ${order.buyer_name}`}</p>
      <div className="two-col">
        <div className="stack">
          <OrderSummary items={items} subtotal={order.subtotal} deliveryCharge={order.delivery_charge} total={order.total_amount} />
          <div className="card"><h3>Delivery address</h3><p>{order.delivery_address}{order.delivery_county ? `, ${order.delivery_county}` : ""}</p>{order.delivery_instructions && <p className="muted small">{order.delivery_instructions}</p>}</div>
          {order.rejection_reason && <Alert>Rejected: {order.rejection_reason}</Alert>}
          {order.cancellation_reason && <Alert>Cancelled: {order.cancellation_reason}</Alert>}
          <div className="card"><h3>Progress</h3><Timeline events={order.history} /></div>
        </div>
        <div className="stack">
          {isBuyer && order.status === "awaiting_payment" && <PaymentPanel order={order} onPaid={reload} />}
          {isBuyer && order.status === "pending" && <NextSteps steps={["The farmer has been notified.", "You will be asked to pay as soon as they accept.", "Pay with M-Pesa on this page."]} />}
          {isBuyer && ["paid", "processing", "ready_for_pickup"].includes(order.status) && <Alert type="success">Payment received. The farmer is preparing your produce. Your delivery code is in your Notifications — share it only when the produce arrives.</Alert>}

          {isFarmer && order.status === "pending" && (
            <div className="card"><h3>Respond to this order</h3><div className="row">
              <button className="btn btn-primary" disabled={busy} onClick={() => act(() => orderService.accept(id), "Order accepted")}>Accept</button>
              <button className="btn btn-danger" onClick={() => setModal("reject")}>Reject</button></div></div>
          )}
          {isFarmer && order.status === "paid" && <div className="card"><h3>Payment received</h3><button className="btn btn-primary" disabled={busy} onClick={() => act(() => orderService.process(id), "Marked as processing")}>Start preparing order</button></div>}
          {isFarmer && order.status === "processing" && <div className="card"><h3>Order preparation</h3><p>Package the produce before marking it ready for the transporter.</p><button className="btn btn-primary" disabled={busy} onClick={() => act(() => orderService.readyForPickup(id), "Marked ready for pickup")}>Mark ready for pickup</button></div>}

          {d && (
            <div className="card"><h3>Delivery</h3>
              <div className="row between"><span className="muted small">{d.transporter_name ? `Transporter: ${d.transporter_name}` : "Awaiting transporter"}</span><StatusBadge status={d.status} /></div>
              {tracking.data && <div style={{ marginTop: ".8rem" }}><Timeline events={tracking.data} /></div>}
              {isBuyer && d.status === "in_transit" && (
                <div className="stack" style={{ marginTop: ".8rem" }}>
                  <div className="field"><label>Delivery code (from your notifications)</label><input className="input" inputMode="numeric" maxLength={6} value={code} onChange={(e) => setCode(e.target.value)} /></div>
                  <button className="btn btn-primary" disabled={busy || code.length < 6} onClick={() => act(() => logisticsService.confirm(d.id, code), "Delivery confirmed — thank you!")}>Confirm I received my produce</button>
                </div>
              )}
            </div>
          )}

          {((isBuyer && BUYER_CAN_CANCEL.includes(order.status)) || (isFarmer && ["accepted", "awaiting_payment"].includes(order.status))) && (
            <button className="btn btn-danger" onClick={() => setModal("cancel")}>Cancel order</button>
          )}
        </div>
      </div>

      {modal && (
        <Modal title={modal === "cancel" ? "Cancel this order?" : "Reject this order?"} onClose={() => setModal(null)}>
          <div className="field"><label>Reason (optional)</label><textarea className="input" rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></div>
          <button className="btn btn-danger btn-block" disabled={busy} onClick={() => act(() => (modal === "cancel" ? orderService.cancel(id, reason) : orderService.reject(id, reason)), modal === "cancel" ? "Order cancelled" : "Order rejected")}>Confirm</button>
        </Modal>
      )}
    </div>
  );
}
