import { useEffect, useState } from "react";
import Alert from "../../components/common/Alert";
import Field from "../../components/common/Field";
import Spinner from "../../components/common/Spinner";
import { useAuth } from "../../context/AuthContext";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { authService } from "../../services/authService";

// Editable profile fields per role (mirrors the backend serializers)
const FIELDS = {
  farmer: [["county", "County"], ["location", "Location"], ["farm_location", "Farm / collection point"], ["preferred_produce", "Preferred produce"], ["alternate_phone", "Alternate phone"]],
  buyer: [["business_name", "Business name"], ["business_type", "Business type"], ["county", "County"], ["location", "Location"], ["contact_phone", "Contact phone"], ["procurement_info", "Procurement information"]],
  transporter: [["company_name", "Company name"], ["contact_phone", "Contact phone"], ["vehicle_type", "Vehicle type"], ["vehicle_registration", "Registration"], ["vehicle_capacity_kg", "Capacity (kg)"], ["service_areas", "Service areas"]],
};

export default function ProfilePage() {
  const { user } = useAuth();
  const fields = FIELDS[user.role];
  const { data, loading, error } = useFetch(() => authService.getProfile(user.role), [], { skip: !fields });
  const [form, setForm] = useState({});
  const [run, busy] = useAction();
  useEffect(() => { if (data) setForm(data); }, [data]);

  return (
    <div style={{ maxWidth: 640, margin: "0 auto" }} className="stack">
      <h1>My profile</h1>
      <div className="card"><b>{user.full_name}</b><div className="muted small">{user.email} · {user.phone_number} · {user.role}</div></div>
      {!fields ? <Alert type="info">Administrator accounts are managed from the admin site.</Alert> : loading ? <Spinner /> : (
        <form className="card" onSubmit={(e) => { e.preventDefault(); const p = Object.fromEntries(fields.map(([k]) => [k, form[k] ?? ""])); if (p.vehicle_capacity_kg === "") delete p.vehicle_capacity_kg; run(() => authService.updateProfile(user.role, p), "Profile saved"); }}>
          <Alert>{error}</Alert>
          <div className="form-grid">{fields.map(([k, l]) => <Field key={k} label={l} name={k} value={form[k] ?? ""} onChange={(e) => setForm({ ...form, [k]: e.target.value })} />)}</div>
          <button className="btn btn-primary" disabled={busy}>Save changes</button>
        </form>
      )}
    </div>
  );
}
