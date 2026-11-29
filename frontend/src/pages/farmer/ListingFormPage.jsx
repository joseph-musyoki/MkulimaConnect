import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import Alert from "../../components/common/Alert";
import Field from "../../components/common/Field";
import Spinner from "../../components/common/Spinner";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { marketplaceService } from "../../services/marketplaceService";
import { COUNTIES, UNITS } from "../../utils/constants";
import { errorMessage } from "../../utils/format";

const EMPTY = { name: "", category: "", description: "", quantity_available: "", unit: "kg", price_per_unit: "", available_from: new Date().toISOString().slice(0, 10), expires_on: "", county: "", collection_location: "" };

export default function ListingFormPage() {
  const { id } = useParams();
  const nav = useNavigate();
  const toast = useToast();
  const [f, setF] = useState(EMPTY);
  const [image, setImage] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const cats = useFetch(() => marketplaceService.categories(), []);
  const existing = useFetch(() => marketplaceService.listing(id), [id], { skip: !id });

  useEffect(() => { if (existing.data) { const d = existing.data; setF({ ...EMPTY, ...Object.fromEntries(Object.keys(EMPTY).map((k) => [k, d[k] ?? ""])) }); } }, [existing.data]);
  const on = (e) => setF({ ...f, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const payload = { ...f, ...(image ? { image } : {}) };
      if (!payload.expires_on) delete payload.expires_on;
      if (id) await marketplaceService.update(id, payload); else await marketplaceService.create(payload);
      toast(id ? "Listing updated" : "Listing published");
      nav("/farmer/listings");
    } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  };

  if (cats.loading || existing.loading) return <Spinner />;
  return (
    <form className="card" style={{ maxWidth: 720, margin: "0 auto" }} onSubmit={submit}>
      <h1>{id ? "Edit listing" : "List new produce"}</h1>
      <Alert>{error}</Alert>
      <div className="form-grid">
        <Field label="Produce name" name="name" value={f.name} onChange={on} required />
        <Field label="Category" as="select" name="category" value={f.category} onChange={on} required><option value="">Select…</option>{(cats.data || []).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</Field>
        <Field label="Quantity available" name="quantity_available" type="number" min="0" step="0.01" value={f.quantity_available} onChange={on} required />
        <Field label="Unit" as="select" name="unit" value={f.unit} onChange={on}>{UNITS.map((u) => <option key={u.value} value={u.value}>{u.label}</option>)}</Field>
        <Field label="Price per unit (KSh)" name="price_per_unit" type="number" min="1" step="0.01" value={f.price_per_unit} onChange={on} required />
        <Field label="Available from" name="available_from" type="date" value={f.available_from} onChange={on} />
        <Field label="Expires on (optional)" name="expires_on" type="date" value={f.expires_on} onChange={on} />
        <Field label="County" as="select" name="county" value={f.county} onChange={on}><option value="">Use my profile</option>{COUNTIES.map((c) => <option key={c}>{c}</option>)}</Field>
      </div>
      <Field label="Collection location" name="collection_location" value={f.collection_location} onChange={on} placeholder="Leave blank to use your farm location" />
      <Field label="Description" as="textarea" rows={3} name="description" value={f.description} onChange={on} />
      <div className="field"><label>Photo (optional)</label><input type="file" accept="image/*" onChange={(e) => setImage(e.target.files[0])} /></div>
      <div className="row"><button className="btn btn-primary" disabled={busy}>{busy ? "Saving…" : id ? "Save changes" : "Publish listing"}</button><button type="button" className="btn btn-ghost" onClick={() => nav(-1)}>Cancel</button></div>
    </form>
  );
}
