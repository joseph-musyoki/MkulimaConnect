import { useState } from "react";
import Alert from "../../components/common/Alert";
import Spinner from "../../components/common/Spinner";
import CategorySidebar from "../../components/marketplace/CategorySidebar";
import ListingGrid from "../../components/marketplace/ListingGrid";
import SearchBar from "../../components/marketplace/SearchBar";
import useDebounce from "../../hooks/useDebounce";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";

export default function MarketplacePage() {
  const [f, setF] = useState({ search: "", county: "", category: "", min_price: "", max_price: "", ordering: "-created_at", page: 1 });
  const set = (patch) => setF((p) => ({ ...p, page: 1, ...patch }));
  const q = useDebounce(f.search);
  const minP = useDebounce(f.min_price), maxP = useDebounce(f.max_price);

  const cats = useFetch(() => marketplaceService.categories(), []);
  const { data, loading, error } = useFetch(() => marketplaceService.listings({
    search: q || undefined, county: f.county || undefined, category: f.category || undefined,
    min_price: minP || undefined, max_price: maxP || undefined, ordering: f.ordering, page: f.page,
  }), [q, f.county, f.category, minP, maxP, f.ordering, f.page]);

  const pages = Math.max(1, Math.ceil((data?.count || 0) / 20));
  return (
    <div>
      <h1>Marketplace</h1>
      <SearchBar search={f.search} county={f.county} onSearch={(v) => set({ search: v })} onCounty={(v) => set({ county: v })} />
      <div className="row wrap" style={{ marginBottom: "1rem" }}>
        <input className="input" style={{ width: 130 }} type="number" min="0" placeholder="Min price" value={f.min_price} onChange={(e) => set({ min_price: e.target.value })} />
        <input className="input" style={{ width: 130 }} type="number" min="0" placeholder="Max price" value={f.max_price} onChange={(e) => set({ max_price: e.target.value })} />
        <select className="input" style={{ width: 200 }} value={f.ordering} onChange={(e) => set({ ordering: e.target.value })}>
          <option value="-created_at">Newest first</option><option value="price_per_unit">Price: low to high</option>
          <option value="-price_per_unit">Price: high to low</option><option value="-quantity_available">Most stock</option>
        </select>
        <span className="muted small">{data?.count ?? 0} results</span>
      </div>
      <div className="market-grid">
        <CategorySidebar categories={cats.data || []} active={f.category} onSelect={(v) => set({ category: v })} />
        <div>
          <Alert>{error}</Alert>
          {loading ? <Spinner /> : <ListingGrid listings={data?.results || []} />}
          {pages > 1 && (
            <div className="row" style={{ justifyContent: "center", marginTop: "1.2rem" }}>
              <button className="btn btn-outline btn-sm" disabled={f.page <= 1} onClick={() => setF({ ...f, page: f.page - 1 })}>Previous</button>
              <span className="small">Page {f.page} of {pages}</span>
              <button className="btn btn-outline btn-sm" disabled={f.page >= pages} onClick={() => setF({ ...f, page: f.page + 1 })}>Next</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
