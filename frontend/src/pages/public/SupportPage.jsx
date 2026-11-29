import { useState } from "react";
import Alert from "../../components/common/Alert";
import EmptyState from "../../components/common/EmptyState";
import Field from "../../components/common/Field";
import Spinner from "../../components/common/Spinner";
import StatusBadge from "../../components/common/StatusBadge";
import useAction from "../../hooks/useAction";
import useFetch from "../../hooks/useFetch";
import { supportService } from "../../services/supportService";
import { formatDateTime } from "../../utils/format";

export default function SupportPage() {
  const { data, loading, error, reload } = useFetch(() => supportService.list(), []);
  const [run, busy] = useAction();
  const [form, setForm] = useState({ subject: "", description: "", category: "other" });
  const [open, setOpen] = useState(null);
  const [reply, setReply] = useState("");
  const on = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    if (await run(() => supportService.create(form), "Ticket submitted")) { setForm({ subject: "", description: "", category: "other" }); reload(); }
  };
  const send = async (id) => {
    if (await run(() => supportService.reply(id, reply), "Message sent")) { setReply(""); const t = await supportService.get(id); setOpen(t); reload(); }
  };

  return (
    <div className="two-col">
      <div>
        <h1>Messages & Support</h1>
        <Alert>{error}</Alert>
        {loading ? <Spinner /> : !data?.length ? <EmptyState emoji="💬" title="No conversations yet" /> : (
          <div className="stack">
            {data.map((t) => (
              <div key={t.id} className="card" onClick={() => setOpen(t)} style={{ cursor: "pointer" }}>
                <div className="row between"><b>#{t.id} {t.subject}</b><StatusBadge status={t.status} /></div>
                <div className="small muted">{formatDateTime(t.created_at)}</div>
                {open?.id === t.id && (
                  <div className="stack" style={{ marginTop: ".8rem" }} onClick={(e) => e.stopPropagation()}>
                    {(open.messages || t.messages).map((m) => <div key={m.id} className="card mint"><b className="small">{m.sender_name}</b><p style={{ margin: 0 }}>{m.message}</p></div>)}
                    {t.status !== "closed" && <div className="row"><input className="input" value={reply} onChange={(e) => setReply(e.target.value)} placeholder="Write a reply…" /><button className="btn btn-primary" disabled={busy || !reply} onClick={() => send(t.id)}>Send</button></div>}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
      <form className="card" onSubmit={submit}>
        <h2>New request</h2>
        <Field label="Topic" as="select" name="category" value={form.category} onChange={on}>
          {["order", "payment", "delivery", "account", "other"].map((c) => <option key={c} value={c}>{c[0].toUpperCase() + c.slice(1)}</option>)}
        </Field>
        <Field label="Subject" name="subject" value={form.subject} onChange={on} required maxLength={150} />
        <Field label="How can we help?" as="textarea" name="description" rows={4} value={form.description} onChange={on} required />
        <button className="btn btn-primary btn-block" disabled={busy}>Submit</button>
      </form>
    </div>
  );
}
