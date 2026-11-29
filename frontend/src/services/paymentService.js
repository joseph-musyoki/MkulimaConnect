import api, { results } from "./api";

export const paymentService = {
  initiate: (order_id, phone_number) =>
    api.post("/payments/initiate/", phone_number ? { order_id, phone_number } : { order_id }).then((r) => r.data),
  forOrder: (orderId) => api.get(`/payments/order/${orderId}/`).then((r) => r.data),
  mine: () => api.get("/payments/my-payments/").then(results),
  // admin
  reconciliationList: () => api.get("/payments/reconciliation/").then(results),
  reconcile: (id) => api.post(`/payments/${id}/reconcile/`).then((r) => r.data),
  escrow: (orderId) => api.get(`/payments/escrow/${orderId}/`).then((r) => r.data),
  recordRelease: (orderId, payload) => api.post(`/payments/escrow/${orderId}/record-release/`, payload).then((r) => r.data),
};
