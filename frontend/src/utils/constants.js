export const ROLES = { FARMER: "farmer", BUYER: "buyer", TRANSPORTER: "transporter", ADMIN: "admin" };

// Where each role lands after login
export const HOME_BY_ROLE = { buyer: "/", farmer: "/farmer", transporter: "/transporter", admin: "/admin" };

export const COUNTIES = ["Machakos", "Nairobi", "Kiambu", "Nakuru", "Meru", "Nyeri", "Kisumu", "Mombasa", "Uasin Gishu", "Kajiado", "Makueni", "Murang'a"];

export const UNITS = [
  { value: "kg", label: "Kilograms" }, { value: "tonne", label: "Tonnes" }, { value: "bag", label: "Bags" },
  { value: "crate", label: "Crates" }, { value: "piece", label: "Pieces" },
];

// Colour tone for each status badge (see index.css .badge-*)
export const STATUS_TONE = {
  pending: "amber", accepted: "blue", awaiting_payment: "amber", paid: "green", processing: "blue", ready_for_pickup: "green",
  dispatched: "blue", delivered: "green", completed: "green", rejected: "red", cancelled: "red",
  available: "green", partially_reserved: "amber", reserved: "amber", unavailable: "grey", expired: "grey", deactivated: "grey",
  unassigned: "amber", assigned: "blue", pickup_confirmed: "blue", in_transit: "blue", failed_delivery: "red", returned: "red",
  initiated: "amber", successful: "green", failed: "red", reconciliation_pending: "amber",
  open: "amber", in_progress: "blue", resolved: "green", closed: "grey",
};
export const CATEGORY_EMOJI = { vegetables: "🥬", fruits: "🍎", cereals: "🌾", grains: "🌾", legumes: "🫘", "other-produce": "🧺" };
