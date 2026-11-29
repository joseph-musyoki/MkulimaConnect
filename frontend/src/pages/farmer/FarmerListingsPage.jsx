import { Plus } from "lucide-react";
import { Link } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import DataTable from "../../components/dashboard/DataTable";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";
import { ksh } from "../../utils/format";

export default function FarmerListingsPage() {
  const { data, loading, error, reload } = useFetch(() => marketplaceService.myListings(), []);
  const [run, busy] = useAction();
  const go = async (fn, msg) => { if (await run(fn, msg) !== undefined) reload(); };
  return (
    <div>
      <div className="row between wrap"><h1>My Produce</h1><Link to="/farmer/listings/new" className="btn btn-lime"><Plus size={18} /> New listing</Link></div>
      <Alert>{error}</Alert>
      {loading ? <Spinner /> : (
        <DataTable rows={data || []} empty="You have not listed any produce yet." columns={[
          { key: "name", header: "Produce", render: (l) => <b>{l.name}</b> }, { key: "category_name", header: "Category" },
          { key: "stock", header: "Stock (free / total)", render: (l) => `${Number(l.quantity_free)} / ${Number(l.quantity_available)} ${l.unit}` },
          { key: "price", header: "Price", render: (l) => ksh(l.price_per_unit) }, { key: "county", header: "Location" },
          { key: "status", header: "Status", render: (l) => <StatusBadge status={l.status} /> },
          { key: "actions", header: "", render: (l) => l.status === "deactivated" ? null : (
            <div className="row wrap">
              <Link className="btn btn-outline btn-sm" to={`/farmer/listings/${l.id}/edit`}>Edit</Link>
              {l.status === "unavailable" || l.status === "expired" ? <button className="btn btn-outline btn-sm" disabled={busy} onClick={() => go(() => marketplaceService.markAvailable(l.id), "Marked available")}>Relist</button>
                : <button className="btn btn-outline btn-sm" disabled={busy} onClick={() => go(() => marketplaceService.markUnavailable(l.id), "Marked unavailable")}>Pause</button>}
              <button className="btn btn-danger btn-sm" disabled={busy} onClick={() => window.confirm("Remove this listing?") && go(async () => { await marketplaceService.remove(l.id); return true; }, "Listing removed")}>Remove</button>
            </div>) }]} />
      )}
    </div>
  );
}
