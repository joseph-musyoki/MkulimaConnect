import { ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";
import { formatDate, ksh } from "../../utils/format";
import StatusBadge from "../common/StatusBadge";

export default function OrderRow({ order, to }) {
  return (
    <Link to={to || `/orders/${order.id}`} className="order-row">
      <div className="order-thumb" aria-hidden>🍅</div>
      <div style={{ flex: 1 }}>
        <b>Order #{order.reference}</b>
        <div className="small muted">{order.items?.map((i) => i.produce_name).join(", ")}</div>
      </div>
      <StatusBadge status={order.status} />
      <span className="muted small" style={{ minWidth: 90 }}>{formatDate(order.created_at)}</span>
      <b>{ksh(order.total_amount)}</b>
      <ChevronRight size={18} />
    </Link>
  );
}
