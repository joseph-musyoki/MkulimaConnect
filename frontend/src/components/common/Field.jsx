// Labelled form field. <Field label="Email" name="email" value={v} onChange={fn} />
export default function Field({ label, as = "input", children, ...props }) {
  const Tag = as;
  return (
    <div className="field">
      {label && <label htmlFor={props.name}>{label}</label>}
      <Tag id={props.name} className="input" {...props}>{children}</Tag>
    </div>
  );
}
