import { ksh } from "../../utils/format";

/** Items + totals. `order` (server totals) or `items`+`subtotal` (cart preview). */
export default function OrderSummary({ items, subtotal, deliveryCharge, total, note }) {
  return (
    <div className="card">
      <h2>Order Summary</h2>
      {items.map((i, idx) => (
        <div className="line" key={idx}>
          <div><b>{i.name}</b><div className="small muted">{Number(i.quantity)} {i.unit} @ {ksh(i.price)}</div></div>
          <b>{ksh(i.quantity * i.price)}</b>
        </div>
      ))}
      <div className="line" style={{ borderTop: "1px solid var(--line)", marginTop: ".4rem" }}><span>Subtotal</span><span>{ksh(subtotal)}</span></div>
      <div className="line"><span>Delivery</span><span>{deliveryCharge != null ? ksh(deliveryCharge) : "Calculated on order"}</span></div>
      {total != null && <div className="line total"><span>Total</span><b>{ksh(total)}</b></div>}
      {note && <p className="small muted" style={{ marginTop: ".6rem" }}>{note}</p>}
    </div>
  );
}
