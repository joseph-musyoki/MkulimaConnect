import { ArrowRight } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import Spinner from "../../components/common/Spinner";
import Alert from "../../components/common/Alert";
import CategorySidebar from "../../components/marketplace/CategorySidebar";
import HeroBanner from "../../components/marketplace/HeroBanner";
import ListingGrid from "../../components/marketplace/ListingGrid";
import SearchBar from "../../components/marketplace/SearchBar";
import TrustStrip from "../../components/marketplace/TrustStrip";
import OrderRow from "../../components/orders/OrderRow";
import { useAuth } from "../../context/AuthContext";
import useDebounce from "../../hooks/useDebounce";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";
import { orderService } from "../../services/orderService";
import { HOME_BY_ROLE } from "../../utils/constants";
import { Navigate } from "react-router-dom";

export default function HomePage() {
  const { user } = useAuth();
  const [search, setSearch] = useState("");
  const [county, setCounty] = useState("");
  const [category, setCategory] = useState("");
  const q = useDebounce(search);

  const cats = useFetch(() => marketplaceService.categories(), []);
  const list = useFetch(() => marketplaceService.listings({ search: q || undefined, county: county || undefined, category: category || undefined, page_size: 6 }), [q, county, category]);
  const orders = useFetch(() => orderService.mine({ page_size: 3 }), [user?.id], { skip: user?.role !== "buyer" });

  // Farmers / transporters / admins land on their own dashboards.
  if (user && user.role !== "buyer") return <Navigate to={HOME_BY_ROLE[user.role]} replace />;
 
  return (
    <div>
      <HeroBanner />
      <SearchBar search={search} county={county} onSearch={setSearch} onCounty={setCounty} />
      <div className="market-grid">
        <div><h3>Categories</h3><CategorySidebar categories={cats.data || []} active={category} onSelect={setCategory} /></div>
        <div>
          <div className="row between"><h2>Featured Products</h2><Link to="/marketplace" className="row small" style={{ color: "var(--green-800)", fontWeight: 700 }}>View All <ArrowRight size={16} /></Link></div>
          <Alert>{list.error}</Alert>
          {list.loading ? <Spinner /> : <ListingGrid listings={list.data?.results || []} />}
        </div>
      </div>
      <TrustStrip />
      {user?.role === "buyer" && (
        <section>
          <div className="row between"><h2>Your Orders</h2><Link to="/orders" className="row small" style={{ color: "var(--green-800)", fontWeight: 700 }}>View All <ArrowRight size={16} /></Link></div>
          <div className="card">{(orders.data || []).length ? orders.data.map((o) => <OrderRow key={o.id} order={o} />) : <p className="muted">No orders yet — your first one is a tap away.</p>}</div>
        </section>
      )}
    </div>
  );
}
