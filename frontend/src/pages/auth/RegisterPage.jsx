import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Field from "../../components/common/Field";
import Logo from "../../components/common/Logo";
import { useAuth } from "../../context/AuthContext";
import { authService } from "../../services/authService";
import { COUNTIES, HOME_BY_ROLE } from "../../utils/constants";
import { errorMessage } from "../../utils/format";

export default function RegisterPage() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [f, setF] = useState({ role: "buyer", full_name: "", email: "", phone_number: "", password: "", password_confirm: "", county: "", location: "", business_name: "", business_type: "", company_name: "", vehicle_type: "", vehicle_registration: "", farm_location: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const on = (e) => setF({ ...f, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const payload = Object.fromEntries(Object.entries(f).filter(([, v]) => v !== ""));
      await authService.register(payload);
      const u = await login(f.email, f.password); // log straight in
      nav(HOME_BY_ROLE[u.role], { replace: true });
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  return (
    <div className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <div style={{ background: "var(--green-900)", borderRadius: 12, padding: ".8rem 1rem", marginBottom: "1.2rem" }}><Logo /></div>
        <h2>Create your account</h2>
        <Alert>{error}</Alert>
        <Field label="I am a…" as="select" name="role" value={f.role} onChange={on}>
          <option value="buyer">Buyer (hotel, retailer, bulk buyer)</option><option value="farmer">Farmer</option><option value="transporter">Transporter</option>
        </Field>
        <div className="form-grid">
          <Field label="Full name" name="full_name" value={f.full_name} onChange={on} required />
          <Field label="Phone (M-Pesa)" name="phone_number" placeholder="0712 345 678" value={f.phone_number} onChange={on} required />
        </div>
        <Field label="Email" name="email" type="email" value={f.email} onChange={on} required />
        <div className="form-grid">
          <Field label="Password" name="password" type="password" autoComplete="new-password" value={f.password} onChange={on} required minLength={8} />
          <Field label="Confirm password" name="password_confirm" type="password" autoComplete="new-password" value={f.password_confirm} onChange={on} required />
        </div>
        {f.role !== "transporter" && (
          <div className="form-grid">
            <Field label="County" as="select" name="county" value={f.county} onChange={on}><option value="">Select…</option>{COUNTIES.map((c) => <option key={c}>{c}</option>)}</Field>
            <Field label="Town / location" name="location" value={f.location} onChange={on} />
          </div>
        )}
        {f.role === "farmer" && <Field label="Farm / collection point" name="farm_location" value={f.farm_location} onChange={on} />}
        {f.role === "buyer" && <div className="form-grid"><Field label="Business name" name="business_name" value={f.business_name} onChange={on} /><Field label="Business type" name="business_type" placeholder="Hotel, supermarket…" value={f.business_type} onChange={on} /></div>}
        {f.role === "transporter" && <div className="form-grid"><Field label="Company name" name="company_name" value={f.company_name} onChange={on} /><Field label="Vehicle type" name="vehicle_type" placeholder="Pickup, lorry…" value={f.vehicle_type} onChange={on} /><Field label="Vehicle registration" name="vehicle_registration" value={f.vehicle_registration} onChange={on} /></div>}
        <button className="btn btn-primary btn-block btn-lg" disabled={busy}>{busy ? "Creating…" : "Sign up"}</button>
        <p className="center small" style={{ marginTop: "1rem" }}>Already registered? <Link to="/login" style={{ color: "var(--green-800)", fontWeight: 700 }}>Log in</Link></p>
      </form>
    </div>
  );
}
