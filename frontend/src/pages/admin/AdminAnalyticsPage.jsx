import { useState } from "react";
import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import BarChart from "../../components/dashboard/BarChart";
import ChartCard from "../../components/dashboard/ChartCard";
import DataTable from "../../components/dashboard/DataTable";
import DateRangeFilter from "../../components/dashboard/DateRangeFilter";
import DonutChart from "../../components/dashboard/DonutChart";
import ExportCsvButton from "../../components/dashboard/ExportCsvButton";
import StatCard from "../../components/dashboard/StatCard";
import useFetch from "../../hooks/useFetch";
import { analyticsService } from "../../services/analyticsService";
import { ksh, label } from "../../utils/format";

const TABS = [["orders", "Orders"], ["payments", "Payments"], ["logistics", "Deliveries"], ["marketplace", "Marketplace & produce"]];
const toRows = (obj = {}) => Object.entries(obj).map(([status, count]) => ({ status: label(status), count }));

function OrdersTab({ d }) {
  return (
    <>
      <div className="stat-grid">
        <StatCard label="Total orders" value={d.total_orders} /><StatCard label="Pending" value={d.pending_orders} />
        <StatCard label="Accepted / awaiting payment" value={d.accepted_orders} /><StatCard label="Completed" value={d.completed_orders} />
        <StatCard label="Cancelled" value={d.cancelled_orders} /><StatCard label="Completed value" value={ksh(d.completed_value)} />
      </div>
      <div className="two-col" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <ChartCard title="Orders by status" action={<ExportCsvButton rows={toRows(d.by_status)} filename="orders-by-status.csv" />}><BarChart fromObject={d.by_status} /></ChartCard>
        <ChartCard title="Status share"><DonutChart data={d.by_status} centerLabel="orders" /></ChartCard>
      </div>
    </>
  );
}

function PaymentsTab({ d }) {
  const rate = d.payment_records ? Math.round((d.successful_payments / d.payment_records) * 100) : 0;
  return (
    <>
      <div className="stat-grid">
        <StatCard label="Payment records" value={d.payment_records} /><StatCard label="Successful" value={d.successful_payments} />
        <StatCard label="Failed" value={d.failed_payments} /><StatCard label="Pending" value={d.pending_payments} />
        <StatCard label="Success rate" value={`${rate}%`} /><StatCard label="Total collected" value={ksh(d.total_collected)} />
      </div>
      <div className="two-col" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <ChartCard title="Payments by status" action={<ExportCsvButton rows={toRows(d.by_status)} filename="payments-by-status.csv" />}><BarChart fromObject={d.by_status} color="#2b7bd1" /></ChartCard>
        <ChartCard title="Status share"><DonutChart data={d.by_status} centerLabel="payments" /></ChartCard>
      </div>
    </>
  );
}

function LogisticsTab({ d }) {
  return (
    <>
      <div className="stat-grid">
        <StatCard label="Active deliveries" value={d.active_deliveries} /><StatCard label="Completed" value={d.completed_deliveries} /><StatCard label="Failed" value={d.failed_deliveries} />
      </div>
      <div className="two-col" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <ChartCard title="Deliveries by status" action={<ExportCsvButton rows={toRows(d.by_status)} filename="deliveries-by-status.csv" />}><BarChart fromObject={d.by_status} color="#e0a21b" /></ChartCard>
        <ChartCard title="Status share"><DonutChart data={d.by_status} centerLabel="deliveries" /></ChartCard>
      </div>
    </>
  );
}

function MarketplaceTab({ d }) {
  const availabilityByCategory = Array.isArray(d.availability_by_category) ? d.availability_by_category : [];
  const listingsByCategory = Array.isArray(d.listings_by_category) ? d.listings_by_category : [];
  const ordersByCategory = Array.isArray(d.orders_by_category) ? d.orders_by_category : [];
  const hasIncompleteCategoryData = [
    d.availability_by_category,
    d.listings_by_category,
    d.orders_by_category,
  ].some((value) => !Array.isArray(value));

  return (
    <>
      {hasIncompleteCategoryData && <Alert>Some marketplace category data is unavailable. Refresh the report or check the backend response.</Alert>}
      <div className="stat-grid">
        <StatCard label="Farmers" value={d.registered_farmers} /><StatCard label="Buyers" value={d.buyers} />
        <StatCard label="Transporters" value={d.transporters} /><StatCard label="Active listings" value={d.active_listings} />
      </div>
      <div className="two-col" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <ChartCard title="Listings by status"><DonutChart data={d.listings_by_status} centerLabel="listings" /></ChartCard>
        <ChartCard title="Free stock by category" subtitle="Visible listings only">
          <BarChart data={availabilityByCategory.map((r) => ({ label: r.category_name, value: Number(r.total_free) }))} />
        </ChartCard>
        <ChartCard title="Listings by category" action={<ExportCsvButton rows={listingsByCategory} filename="listings-by-category.csv" />}>
          <BarChart data={listingsByCategory.map((r) => ({ label: r.category_name, value: r.n }))} color="#7ed321" />
        </ChartCard>
        <ChartCard title="Orders by produce category" action={<ExportCsvButton rows={ordersByCategory} filename="orders-by-category.csv" />}>
          <DataTable rows={ordersByCategory} empty="No orders yet." columns={[{ key: "category_name", header: "Category" }, { key: "orders", header: "Orders" }, { key: "quantity", header: "Quantity ordered" }]} />
        </ChartCard>
      </div>
    </>
  );
}

const VIEWS = { orders: OrdersTab, payments: PaymentsTab, logistics: LogisticsTab, marketplace: MarketplaceTab };

export default function AdminAnalyticsPage() {
  const [tab, setTab] = useState("orders");
  const [range, setRange] = useState({ date_from: "", date_to: "" });
  const { data, loading, error, reload } = useFetch(() => analyticsService[tab](range), [tab, range.date_from, range.date_to]);
  const View = VIEWS[tab];

  return (
    <div className="stack">
      <div className="row between wrap"><h1>Analytics</h1><button className="btn btn-outline btn-sm" onClick={reload}>Refresh</button></div>
      <div className="tabs" style={{ marginBottom: 0 }}>{TABS.map(([k, l]) => <button key={k} className={`tab${tab === k ? " active" : ""}`} onClick={() => setTab(k)}>{l}</button>)}</div>
      {tab !== "marketplace" && <DateRangeFilter value={range} onChange={setRange} />}
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : data && <View d={data} />}
    </div>
  );
}
