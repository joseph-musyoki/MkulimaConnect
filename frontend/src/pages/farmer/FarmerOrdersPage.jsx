import { useState } from "react";
import Alert from "../../components/common/Alert";
import EmptyState from "../../components/common/EmptyState";
import Spinner from "../../components/common/Spinner";
import OrderRow from "../../components/orders/OrderRow";
import useFetch from "../../hooks/useFetch";
import { orderService } from "../../services/orderService";

const TABS = [["", "All"], ["pending", "Needs response"], ["awaiting_payment", "Awaiting payment"], ["paid", "Paid"], ["processing", "Processing"], ["ready_for_pickup", "Ready for pickup"], ["completed", "Completed"]];

export default function FarmerOrdersPage() {
  const [status, setStatus] = useState("pending");
  const { data, loading, error } = useFetch(() => orderService.mine({ status: status || undefined }), [status]);
  return (
    <div>
      <h1>Orders</h1>
      <div className="tabs">{TABS.map(([v, l]) => <button key={v} className={`tab${status === v ? " active" : ""}`} onClick={() => setStatus(v)}>{l}</button>)}</div>
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : !data?.length ? <EmptyState emoji="📭" title="No orders in this view" /> : <div className="card">{data.map((o) => <OrderRow key={o.id} order={o} />)}</div>}
    </div>
  );
}
