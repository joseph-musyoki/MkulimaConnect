import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Field from "../../components/common/Field";
import Logo from "../../components/common/Logo";
import { useAuth } from "../../context/AuthContext";
import { HOME_BY_ROLE } from "../../utils/constants";
import { errorMessage } from "../../utils/format";

export default function LoginPage() {
  const { login } = useAuth();
  const nav = useNavigate();
  const { state } = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const u = await login(form.email, form.password);
      nav(state?.from && u.role === "buyer" ? state.from : HOME_BY_ROLE[u.role], { replace: true });
    } catch (err) {
      setError(err?.response?.status === 401 ? "Incorrect email or password." : errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <div className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <div style={{ background: "var(--green-900)", borderRadius: 12, padding: ".8rem 1rem", marginBottom: "1.2rem" }}><Logo /></div>
        <h2>Welcome back</h2>
        <Alert>{error}</Alert>
        <Field label="Email" name="email" type="email" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
        <Field label="Password" name="password" type="password" autoComplete="current-password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        <button className="btn btn-primary btn-block btn-lg" disabled={busy}>{busy ? "Signing in…" : "Log in"}</button>
        <p className="center small" style={{ marginTop: "1rem" }}>New here? <Link to="/register" style={{ color: "var(--green-800)", fontWeight: 700 }}>Create an account</Link></p>
        <p className="center small muted">Farmers can also use the USSD menu on any phone.</p>
      </form>
    </div>
  );
}
