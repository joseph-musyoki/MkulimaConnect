import { MapPin, Search } from "lucide-react";
import { COUNTIES } from "../../utils/constants";

export default function SearchBar({ search, county, onSearch, onCounty }) {
  return (
    <div className="search-row">
      <div className="input-icon"><Search size={18} /><input className="input" placeholder="Search for produce..." value={search} onChange={(e) => onSearch(e.target.value)} aria-label="Search produce" /></div>
      <div className="input-icon"><MapPin size={18} />
        <select className="input" value={county} onChange={(e) => onCounty(e.target.value)} aria-label="County">
          <option value="">All counties</option>
          {COUNTIES.map((c) => <option key={c}>{c}</option>)}
        </select>
      </div>
    </div>
  );
}
