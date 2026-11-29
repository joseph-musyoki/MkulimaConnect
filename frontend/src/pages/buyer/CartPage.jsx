import { ArrowLeft, Trash2 } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import EmptyState from "../../components/common/EmptyState";
import QuantityInput from "../../components/common/QuantityInput";
import { useCart } from "../../context/CartContext";
import { ksh } from "../../utils/format";

export default function CartPage() {
  const cart = useCart();
  const nav = useNavigate();
  if (!cart.items.length) return <EmptyState emoji="🛒" title="Your cart is empty"><Link to="/marketplace" className="btn btn-primary">Browse produce</Link></EmptyState>;
  return (
    <div className="stack">
      <Link to="/marketplace" className="row small"><ArrowLeft size={16} /> Continue shopping</Link>
      <h1>Your Cart</h1>
      <div className="two-col">
        <div className="card">
          {cart.items.map((i) => (
            <div className="order-row" key={i.listingId}>
              <div style={{ flex: 1 }}><b>{i.name}</b><div className="small muted">{ksh(i.price)}/{i.unit} · {i.farmerName} · {i.county}</div></div>
              <QuantityInput value={i.quantity} min={1} max={i.max} onChange={(q) => cart.setQuantity(i.listingId, q)} />
              <b style={{ minWidth: 90, textAlign: "right" }}>{ksh(i.price * i.quantity)}</b>
              <button className="icon-btn" style={{ color: "var(--red)" }} onClick={() => cart.remove(i.listingId)} aria-label="Remove"><Trash2 size={18} /></button>
            </div>
          ))}
        </div>
        <div className="card">
          <h2>Summary</h2>
          <div className="line"><span>Subtotal</span><b>{ksh(cart.subtotal)}</b></div>
          <p className="small muted">Delivery is added when the order is placed. One farmer per order.</p>
          <button className="btn btn-primary btn-block btn-lg" onClick={() => nav("/checkout")}>Proceed to Checkout</button>
          <button className="btn btn-ghost btn-block" onClick={cart.clear}>Clear cart</button>
        </div>
      </div>
    </div>
  );
}
