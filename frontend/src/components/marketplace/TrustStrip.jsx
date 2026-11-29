import { Handshake, ShieldCheck, Truck } from "lucide-react";

export default function TrustStrip() {
  const items = [[ShieldCheck, "Secure Payments", "via M-Pesa"], [Truck, "Reliable Delivery", "Across Kenya"], [Handshake, "Support Local", "Farmers"]];
  return (
    <div className="trust">
      {items.map(([Icon, a, b]) => (
        <div className="trust-item" key={a}><Icon size={30} color="#0f6b3a" /><span>{a}<br />{b}</span></div>
      ))}
    </div>
  );
}
