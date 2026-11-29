import { Lock, Smartphone } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { paymentService } from "../../services/paymentService";
import { useAuth } from "../../context/AuthContext";
import { errorMessage } from "../../utils/format";
import Alert from "../common/Alert";

const FINAL = ["successful", "failed", "cancelled"];

/**
 * "Pay with M-Pesa" card. Starts an STK push, then polls the order's payment status
 * until the M-Pesa callback has been processed (or ~2 minutes pass).
 */
export default function PaymentPanel({ order, onPaid }) {
  const { user } = useAuth();
  const [phone, setPhone] = useState(user?.phone_number ? `0${user.phone_number.slice(3)}` : "");
  const [state, setState] = useState("idle"); // idle | sending | waiting | done
  const [msg, setMsg] = useState({ type: "", text: "" });
  const timer = useRef();

  useEffect(() => () => clearInterval(timer.current), []);

  const poll = () => {
    let tries = 0;
    timer.current = setInterval(async () => {
      tries += 1;
      try {
        const { payment } = await paymentService.forOrder(order.id);
        if (payment && FINAL.includes(payment.status)) {
          clearInterval(timer.current);
          setState("done");
          if (payment.status === "successful") { setMsg({ type: "success", text: `Payment received. Receipt: ${payment.mpesa_receipt_number || "pending"}` }); onPaid?.(); }
          else { setMsg({ type: "error", text: payment.status === "cancelled" ? "You cancelled the M-Pesa prompt. You can try again." : "Payment failed. Please try again." }); setState("idle"); }
        }
      } catch { /* keep polling */ }
      if (tries >= 30) { clearInterval(timer.current); setState("idle"); setMsg({ type: "info", text: "Still waiting for confirmation. Refresh this page in a moment — if you paid, it will update." }); }
    }, 4000);
  };

  const pay = async () => {
    setMsg({ type: "", text: "" });
    setState("sending");
    try {
      await paymentService.initiate(order.id, phone);
      setState("waiting");
      setMsg({ type: "info", text: "Check your phone and enter your M-Pesa PIN to complete the payment…" });
      poll();
    } catch (e) { setState("idle"); setMsg({ type: "error", text: errorMessage(e) }); }
  };

  return (
    <div className="card mint">
      <h2>Pay with M-Pesa</h2>
      <div className="mpesa-logo"><div className="mpesa-word">M<i>·</i>PESA</div></div>
      <p className="center">Click below to initiate payment<br />via M-Pesa STK Push.</p>
      <div className="field"><label htmlFor="mpesa-phone">M-Pesa phone number</label>
        <input id="mpesa-phone" className="input" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="0712 345 678" inputMode="tel" /></div>
      <Alert type={msg.type}>{msg.text}</Alert>
      <button className="btn btn-primary btn-block btn-lg" onClick={pay} disabled={state === "sending" || state === "waiting" || !phone}>
        <Smartphone size={20} /> {state === "sending" ? "Sending request…" : state === "waiting" ? "Waiting for PIN…" : `Pay KSh ${Math.ceil(Number(order.total_amount)).toLocaleString()} with M-Pesa`}
      </button>
      <p className="small muted center" style={{ marginTop: ".8rem" }}><Lock size={14} style={{ verticalAlign: "-2px" }} /> Your payment is secure and encrypted.</p>
    </div>
  );
}
