import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import BreakdownBars from "../../components/dashboard/BreakdownBars";
import DataTable from "../../components/dashboard/DataTable";
import StatCard from "../../components/dashboard/StatCard";
import useFetch from "../../hooks/useFetch";
import { Link } from "react-router-dom";
import { analyticsService } from "../../services/analyticsService";
import { ksh } from "../../utils/format";

export default function AdminDashboard() {
  const { data: d, loading, error, reload } = useFetch(() => analyticsService.dashboard(), []);
  if (loading) return <Spinner />;
  if (error) return <Alert>{error}</Alert>;
  const m = d.marketplace, o = d.orders, p = d.payments, l = d.logistics;
  return (
    <div className="stack">
      <div className="row between"><h1>Operations dashboard</h1><div className="row"><Link to="/admin/analytics" className="btn btn-lime btn-sm">Detailed analytics</Link><button className="btn btn-outline btn-sm" onClick={reload}>Refresh</button></div></div>
      <div className="stat-grid">
        <StatCard label="Farmers" value={m.registered_farmers} /><StatCard label="Buyers" value={m.buyers} /><StatCard label="Transporters" value={m.transporters} /><StatCard label="Active listings" value={m.active_listings} />
        <StatCard label="Total orders" value={o.total_orders} /><StatCard label="Completed value" value={ksh(o.completed_value)} /><StatCard label="Payments collected" value={ksh(p.total_collected)} /><StatCard label="Active deliveries" value={l.active_deliveries} />
      </div>
      <div className="form-grid" style={{ gap: "1rem" }}>
        <div className="card"><h3>Orders by status</h3><BreakdownBars data={o.by_status} /></div>
        <div className="card"><h3>Payments by status</h3><BreakdownBars data={p.by_status} /></div>
        <div className="card"><h3>Deliveries by status</h3><BreakdownBars data={l.by_status} /></div>
        <div className="card"><h3>Listings by status</h3><BreakdownBars data={m.listings_by_status} /></div>
      </div>
      <h2>Produce</h2>
      <div className="two-col" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <DataTable rows={d.produce.listings_by_category} columns={[{ key: "category_name", header: "Category" }, { key: "n", header: "Listings" }]} />
        <DataTable rows={d.produce.orders_by_category} columns={[{ key: "category_name", header: "Ordered category" }, { key: "orders", header: "Orders" }, { key: "quantity", header: "Quantity" }]} />
      </div>
    </div>
  );
}
