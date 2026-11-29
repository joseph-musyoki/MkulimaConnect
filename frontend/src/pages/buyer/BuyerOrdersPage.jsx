import { useState } from "react";
import Alert from "../../components/common/Alert";
import EmptyState from "../../components/common/EmptyState";
import Spinner from "../../components/common/Spinner";
import OrderRow from "../../components/orders/OrderRow";
import useFetch from "../../hooks/useFetch";
import { orderService } from "../../services/orderService";

const TABS = [["", "All"], ["awaiting_payment", "To pay"], ["pending", "Pending"], ["processing", "Processing"], ["dispatched", "On the way"], ["completed", "Completed"], ["cancelled", "Cancelled"]];

export default function BuyerOrdersPage() {
  const [status, setStatus] = useState("");
  const { data, loading, error } = useFetch(() => orderService.mine({ status: status || undefined }), [status]);
  return (
    <div>
      <h1>My Orders</h1>
      <div className="tabs">{TABS.map(([v, l]) => <button key={v} className={`tab${status === v ? " active" : ""}`} onClick={() => setStatus(v)}>{l}</button>)}</div>
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : !data?.length ? <EmptyState emoji="📦" title="No orders here yet" /> : <div className="card">{data.map((o) => <OrderRow key={o.id} order={o} />)}</div>}
    </div>
  );
}
