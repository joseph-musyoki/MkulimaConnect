import { MapPin, ShoppingCart } from "lucide-react";
import { Link } from "react-router-dom";
import { CATEGORY_EMOJI } from "../../utils/constants";
import { ksh } from "../../utils/format";

export default function ProductCard({ listing, onAdd }) {
  const emoji = CATEGORY_EMOJI[listing.category_name?.toLowerCase().replace(/\s+/g, "-")] || "🥕";
  return (
    <div className="product">
      <Link to={`/marketplace/${listing.id}`} className="product-img">
        {listing.image ? <img src={listing.image} alt={listing.name} loading="lazy" /> : <span aria-hidden>{emoji}</span>}
      </Link>
      <div className="product-body">
        <Link to={`/marketplace/${listing.id}`} className="product-name">{listing.name}</Link>
        <div className="price">{ksh(listing.price_per_unit)}/{listing.unit}</div>
        <div className="loc"><MapPin size={14} /> {listing.county}</div>
        <div className="small muted">{Number(listing.quantity_free).toLocaleString()} {listing.unit} available</div>
        <span className="spacer" />
        <button className="btn btn-primary btn-block btn-sm" onClick={() => onAdd(listing)}><ShoppingCart size={16} /> Add to Cart</button>
      </div>
    </div>
  );
}
