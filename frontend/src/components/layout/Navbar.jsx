import { useEffect, useRef, useState } from "react";
import { Bell, ShoppingCart } from "lucide-react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import { notificationService } from "../../services/notificationService";
import { HOME_BY_ROLE } from "../../utils/constants";
import Logo from "../common/Logo";

export const NAV_BY_ROLE = {
  guest: [["/", "Home"], ["/marketplace", "Marketplace"]],
  buyer: [["/", "Home"], ["/marketplace", "Marketplace"], ["/orders", "Orders"], ["/support", "Messages"]],
  farmer: [["/farmer", "Dashboard"], ["/farmer/listings", "My Produce"], ["/farmer/orders", "Orders"], ["/support", "Messages"]],
  transporter: [["/transporter", "Deliveries"], ["/support", "Messages"]],
  admin: [["/admin", "Dashboard"], ["/admin/payments", "Payments"], ["/admin/deliveries", "Deliveries"], ["/admin/analytics", "Analytics"], ["/support", "Support"]],
};

export function useUnread(user) {
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!user) return setN(0);
    const load = () => notificationService.unread().then((d) => setN(d.count ?? 0)).catch(() => {});
    load();
    const t = setInterval(load, 60000);
    return () => clearInterval(t);
  }, [user]);
  return n;
}

export default function Navbar() {
  const { user, logout } = useAuth();
  const { count } = useCart();
  const unread = useUnread(user);
  const [open, setOpen] = useState(false);
  const ref = useRef();
  const nav = useNavigate();
  const links = NAV_BY_ROLE[user?.role || "guest"];

  useEffect(() => {
    const close = (e) => ref.current && !ref.current.contains(e.target) && setOpen(false);
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Logo to={user ? HOME_BY_ROLE[user.role] : "/"} />
        <nav className="nav-links">
          {links.map(([to, text]) => (
            <NavLink key={to} to={to} end={to === "/" || to.split("/").length === 2} className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>{text}</NavLink>
          ))}
          {user?.role === "buyer" && (
            <Link to="/cart" className="icon-btn" aria-label="Cart"><ShoppingCart size={22} />{count > 0 && <span className="dot">{count}</span>}</Link>
          )}
          {user && (
            <Link to="/notifications" className="icon-btn" aria-label="Notifications"><Bell size={22} />{unread > 0 && <span className="dot">{unread}</span>}</Link>
          )}
          {user ? (
            <div className="menu" ref={ref}>
              <button className="icon-btn" onClick={() => setOpen(!open)} aria-label="Account menu"><span className="avatar">{user.full_name?.[0]?.toUpperCase()}</span></button>
              {open && (
                <div className="menu-pop">
                  <div className="menu-head"><b>{user.full_name}</b><div className="small muted">{user.role}</div></div>
                  <Link to="/profile" onClick={() => setOpen(false)}>My profile</Link>
                  <Link to="/notifications" onClick={() => setOpen(false)}>Notifications</Link>
                  <button onClick={async () => { await logout(); nav("/"); }}>Log out</button>
                </div>
              )}
            </div>
          ) : (
            <>
              <Link to="/login" className="nav-link">Log in</Link>
              <Link to="/register" className="btn btn-lime btn-sm">Sign up</Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
