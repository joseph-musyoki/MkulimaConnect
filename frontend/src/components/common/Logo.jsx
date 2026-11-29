import { Link } from "react-router-dom";

export function LeafIcon({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <path d="M8 50C6 26 24 8 56 8c2 30-14 48-38 46" fill="#7ed321" />
      <path d="M12 56c8-18 18-28 32-36" stroke="#0e4d34" strokeWidth="3" fill="none" strokeLinecap="round" />
      <path d="M4 40c10-2 18 2 22 10-10 2-18-2-22-10z" fill="#4fae3c" />
    </svg>
  );
}

export default function Logo({ to = "/", tagline = "Buy Fresh • Support Farmers" }) {
  return (
    <Link to={to} className="brand">
      <LeafIcon />
      <div>
        <div className="brand-name">Mkulima<span>Connect</span></div>
        {tagline && <div className="brand-tag">{tagline}</div>}
      </div>
    </Link>
  );
}
