import { ArrowLeft, Lock, MapPin, Phone, ShoppingCart, User } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Field from "../../components/common/Field";
import NextSteps from "../../components/orders/NextSteps";
import OrderSummary from "../../components/orders/OrderSummary";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";
import { authService } from "../../services/authService";
import { orderService } from "../../services/orderService";
import { COUNTIES } from "../../utils/constants";
import { errorMessage } from "../../utils/format";

/**
 * Checkout = review + delivery details + place order.
 * Backend flow: the order is created as PENDING -> farmer accepts -> buyer pays with M-Pesa
 * on the order page (PaymentPanel). Totals shown here are a preview; the server recalculates them.
 */
export default function CheckoutPage() {
  const { user } = useAuth();
  const cart = useCart();
  const toast = useToast();
  const nav = useNavigate();
  const [f, setF] = useState({ delivery_address: "", delivery_county: "", delivery_instructions: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => { // prefill from the buyer profile
    authService.getProfile("buyer").then((p) => setF((x) => ({ ...x, delivery_county: p.county || "", delivery_address: p.location || "" }))).catch(() => {});
  }, []);

  if (!cart.items.length) return <Navigate to="/cart" replace />;
  const on = (e) => setF({ ...f, [e.target.name]: e.target.value });

  const place = async () => {
    setBusy(true); setError("");
    try {
      const order = await orderService.create({ ...f, items: cart.items.map((i) => ({ listing_id: i.listingId, quantity: String(i.quantity) })) });
      cart.clear();
      toast("Order placed! The farmer has been notified.");
      nav(`/orders/${order.id}`);
    } catch (e) { setError(errorMessage(e)); } finally { setBusy(false); }
  };

  return (
    <div className="stack">
      <Link to="/cart" className="row small"><ArrowLeft size={16} /> Back to Cart</Link>
      <h1 className="page-title"><ShoppingCart /> Checkout</h1>
      <div className="two-col">
        <div className="stack">
          <OrderSummary items={cart.items} subtotal={cart.subtotal} note="Final delivery charge and total are calculated securely by our servers when you place the order." />
          <div className="card">
            <h2>Delivery Details</h2>
            <div className="small muted stack" style={{ marginBottom: "1rem" }}>
              <div className="row"><User size={16} /> {user.full_name}</div><div className="row"><Phone size={16} /> {user.phone_number}</div><div className="row"><MapPin size={16} /> Deliver to:</div>
            </div>
            <Field label="Delivery address" name="delivery_address" value={f.delivery_address} onChange={on} required placeholder="Street, estate, landmark" />
            <Field label="County" as="select" name="delivery_county" value={f.delivery_county} onChange={on}><option value="">Select…</option>{COUNTIES.map((c) => <option key={c}>{c}</option>)}</Field>
            <Field label="Delivery instructions (optional)" as="textarea" rows={2} name="delivery_instructions" value={f.delivery_instructions} onChange={on} />
          </div>
        </div>
        <div className="stack">
          <div className="card mint">
            <h2>Pay with M-Pesa</h2>
            <div className="mpesa-logo"><div className="mpesa-word">M<i>·</i>PESA</div></div>
            <p className="center">Place your order first. Once the farmer accepts, you will pay here with an M-Pesa STK Push.</p>
            <Alert>{error}</Alert>
            <button className="btn btn-primary btn-block btn-lg" onClick={place} disabled={busy || !f.delivery_address}>{busy ? "Placing order…" : "Place Order"}</button>
            <p className="small muted center" style={{ marginTop: ".8rem" }}><Lock size={14} style={{ verticalAlign: "-2px" }} /> Your payment is secure and encrypted.</p>
          </div>
          <NextSteps steps={["The farmer reviews and accepts your order.", "You receive an M-Pesa prompt on your phone to pay.", "Enter your M-Pesa PIN to confirm payment.", "A transporter delivers; confirm with your delivery code."]} />
        </div>
      </div>
    </div>
  );
}
