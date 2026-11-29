import { MapPin } from "lucide-react";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import Alert from "../../components/common/Alert";
import QuantityInput from "../../components/common/QuantityInput";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";
import { CATEGORY_EMOJI } from "../../utils/constants";
import { formatDate, ksh } from "../../utils/format";

export default function ListingDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const cart = useCart();
  const toast = useToast();
  const nav = useNavigate();
  const [qty, setQty] = useState(1);
  const { data: l, loading, error } = useFetch(() => marketplaceService.listing(id), [id]);

  if (loading) return <Spinner />;
  if (error) return <Alert>{error}</Alert>;

  const add = () => {
    if (!user) return nav("/login", { state: { from: `/marketplace/${id}` } });
    if (user.role !== "buyer") return toast("Only buyers can order produce.", "error");
    const r = cart.add(l, qty);
    toast(r.ok ? "Added to cart" : r.message, r.ok ? "success" : "error");
    if (r.ok) nav("/cart");
  };
  const orderable = ["available", "partially_reserved"].includes(l.status) && Number(l.quantity_free) > 0;

  return (
    <div className="two-col">
      <div className="product-img" style={{ height: 340, borderRadius: 14 }}>
        {l.image ? <img src={l.image} alt={l.name} /> : <span style={{ fontSize: "6rem" }}>{CATEGORY_EMOJI[l.category_name?.toLowerCase()] || "🥕"}</span>}
      </div>
      <div className="card stack">
        <div><h1>{l.name}</h1><StatusBadge status={l.status} /></div>
        <div className="price" style={{ fontSize: "1.6rem" }}>{ksh(l.price_per_unit)} / {l.unit}</div>
        <div className="loc"><MapPin size={16} /> {l.collection_location}, {l.county}</div>
        <p>{l.description || "Fresh produce direct from the farm."}</p>
        <div className="small muted">Farmer: <b>{l.farmer_name}</b> · Category: {l.category_name}<br />Available from {formatDate(l.available_from)} · {Number(l.quantity_free).toLocaleString()} {l.unit} in stock</div>
        {orderable ? (
          <div className="row wrap"><QuantityInput value={qty} onChange={setQty} min={1} max={Number(l.quantity_free)} /><button className="btn btn-primary btn-lg" onClick={add}>Add to Cart</button></div>
        ) : <Alert type="info">This produce is not currently available for ordering.</Alert>}
      </div>
    </div>
  );
}
