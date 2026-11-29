import { Home, Package, ShoppingCart, Sprout, Truck, User, LayoutDashboard, Wallet, MessageCircle, BarChart3 } from "lucide-react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";

const ITEMS = {
  guest: [["/", Home, "Home"], ["/marketplace", Sprout, "Market"], ["/login", User, "Log in"]],
  buyer: [["/", Home, "Home"], ["/cart", ShoppingCart, "Cart"], ["/orders", Package, "Orders"], ["/support", MessageCircle, "Messages"], ["/profile", User, "Profile"]],
  farmer: [["/farmer", Home, "Home"], ["/farmer/listings", Sprout, "Produce"], ["/farmer/orders", Package, "Orders"], ["/profile", User, "Profile"]],
  transporter: [["/transporter", Truck, "Deliveries"], ["/support", MessageCircle, "Messages"], ["/profile", User, "Profile"]],
  admin: [["/admin", LayoutDashboard, "Dashboard"], ["/admin/payments", Wallet, "Payments"], ["/admin/deliveries", Truck, "Deliveries"], ["/admin/analytics", BarChart3, "Analytics"], ["/profile", User, "Profile"]],
};

// Mobile tab bar (the mock-up's bottom navigation); hidden on desktop via CSS.
export default function BottomNav() {
  const { user } = useAuth();
  const { count } = useCart();
  return (
    <nav className="bottom-nav" aria-label="Main">
      {ITEMS[user?.role || "guest"].map(([to, Icon, text]) => (
        <NavLink key={to} to={to} end className={({ isActive }) => (isActive ? "active" : "")}>
          <Icon size={22} />
          {text}
          {to === "/cart" && count > 0 && <span className="dot">{count}</span>}
        </NavLink>
      ))}
    </nav>
  );
}
