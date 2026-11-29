import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";
import EmptyState from "../common/EmptyState";
import ProductCard from "./ProductCard";

/** Grid of products + the add-to-cart rules (login required, buyers only). */
export default function ListingGrid({ listings }) {
  const { user } = useAuth();
  const cart = useCart();
  const toast = useToast();
  const nav = useNavigate();

  const add = (listing) => {
    if (!user) { toast("Please log in as a buyer to order.", "error"); return nav("/login", { state: { from: "/marketplace" } }); }
    if (user.role !== "buyer") return toast("Only buyer accounts can place orders.", "error");
    const r = cart.add(listing, 1);
    toast(r.ok ? `${listing.name} added to cart` : r.message, r.ok ? "success" : "error");
  };

  if (!listings.length) return <EmptyState emoji="🔎" title="No produce found"><p>Try a different search or county.</p></EmptyState>;
  return <div className="product-grid">{listings.map((l) => <ProductCard key={l.id} listing={l} onAdd={add} />)}</div>;
}
