export default function QuantityInput({ value, onChange, min = 1, max = 999999, step = 1 }) {
  const clamp = (n) => Math.max(min, Math.min(max, Number.isFinite(n) ? n : min));
  return (
    <div className="qty">
      <button type="button" onClick={() => onChange(clamp(value - step))} aria-label="Decrease">−</button>
      <input type="number" value={value} min={min} max={max} step="any" onChange={(e) => onChange(clamp(parseFloat(e.target.value)))} />
      <button type="button" onClick={() => onChange(clamp(value + step))} aria-label="Increase">+</button>
    </div>
  );
}
