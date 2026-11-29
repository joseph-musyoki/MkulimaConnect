import { createContext, useContext, useEffect, useMemo, useState } from "react";

const CartContext = createContext(null);
export const useCart = () => useContext(CartContext);

const KEY = "mk_cart";
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };

/**
 * Cart items: { listingId, name, unit, price, quantity, max, farmerId, farmerName, county, image }
 * Backend rule (v1): an order may contain produce from ONE farmer only, so the cart enforces it too.
 */
export function CartProvider({ children }) {
  const [items, setItems] = useState(load);
  useEffect(() => localStorage.setItem(KEY, JSON.stringify(items)), [items]);

  const add = (listing, quantity = 1) => {
    if (items.length && items[0].farmerId !== listing.farmer) {
      return { ok: false, message: "Your cart has produce from another farmer. Checkout or clear it first (one farmer per order)." };
    }
    const max = Number(listing.quantity_free);
    setItems((prev) => {
      const existing = prev.find((i) => i.listingId === listing.id);
      if (existing) return prev.map((i) => (i.listingId === listing.id ? { ...i, quantity: Math.min(max, i.quantity + quantity) } : i));
      return [...prev, {
        listingId: listing.id, name: listing.name, unit: listing.unit, price: Number(listing.price_per_unit),
        quantity: Math.min(max, quantity), max, farmerId: listing.farmer, farmerName: listing.farmer_name,
        county: listing.county, image: listing.image,
      }];
    });
    return { ok: true };
  };
  const setQuantity = (id, q) => setItems((p) => p.map((i) => (i.listingId === id ? { ...i, quantity: Math.max(0.01, Math.min(i.max, q)) } : i)));
  const remove = (id) => setItems((p) => p.filter((i) => i.listingId !== id));
  const clear = () => setItems([]);

  const value = useMemo(() => ({
    items, add, setQuantity, remove, clear,
    count: items.length,
    subtotal: items.reduce((s, i) => s + i.price * i.quantity, 0),
  }), [items]); // eslint-disable-line
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}
