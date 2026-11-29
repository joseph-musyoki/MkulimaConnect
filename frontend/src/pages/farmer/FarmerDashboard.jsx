import { Plus } from "lucide-react";
import { Link } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import DataTable from "../../components/dashboard/DataTable";
import StatCard from "../../components/dashboard/StatCard";
import StatusBadge from "../../components/common/StatusBadge";
import { useAuth } from "../../context/AuthContext";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";
import { orderService } from "../../services/orderService";
import { ksh } from "../../utils/format";

export default function FarmerDashboard() {
  const { user } = useAuth();
  const listings = useFetch(() => marketplaceService.myListings(), []);
  const orders = useFetch(() => orderService.mine(), []);
  if (listings.loading || orders.loading) return <Spinner />;
  const L = listings.data || [], O = orders.data || [];
  const active = L.filter((l) => ["available", "partially_reserved"].includes(l.status)).length;
  const pending = O.filter((o) => o.status === "pending").length;
  const earnings = O.filter((o) => o.status === "completed").reduce((s, o) => s + Number(o.subtotal), 0);
  return (
    <div>
      <div className="row between wrap"><h1>Hello, {user.full_name.split(" ")[0]} </h1><Link to="/farmer/listings/new" className="btn btn-lime"><Plus size={18} /> List produce</Link></div>
      <Alert>{listings.error || orders.error}</Alert>
      <div className="stat-grid">
        <StatCard label="Active listings" value={active} /><StatCard label="Orders awaiting you" value={pending} />
        <StatCard label="Total orders" value={O.length} /><StatCard label="Completed sales" value={ksh(earnings)} />
      </div>
      <h2>Recent orders</h2>
      <DataTable rows={O.slice(0, 5)} empty="No orders yet." columns={[
        { key: "reference", header: "Order", render: (o) => <Link to={`/orders/${o.id}`}><b>{o.reference}</b></Link> },
        { key: "buyer_name", header: "Buyer" }, { key: "total_amount", header: "Total", render: (o) => ksh(o.total_amount) },
        { key: "status", header: "Status", render: (o) => <StatusBadge status={o.status} /> }]} />
    </div>
  );
}
