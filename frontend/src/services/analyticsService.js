import api from "./api";

// Every call accepts an optional { date_from, date_to } (YYYY-MM-DD) range.
const get = (path, range = {}) =>
  api.get(`/analytics/${path}/`, { params: { date_from: range.date_from || undefined, date_to: range.date_to || undefined } }).then((r) => r.data);

export const analyticsService = {
  dashboard: (range) => get("dashboard", range),
  orders: (range) => get("orders", range),
  payments: (range) => get("payments", range),
  logistics: (range) => get("logistics", range),
  marketplace: (range) => get("marketplace", range),
};
