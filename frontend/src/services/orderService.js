import api, { results } from "./api";

export const orderService = {
  create: (payload) => api.post("/orders/", payload).then((r) => r.data),
  list: (params) => api.get("/orders/", { params }).then(results),
  mine: (params) => api.get("/orders/my-orders/", { params }).then(results),
  get: (id) => api.get(`/orders/${id}/`).then((r) => r.data),
  accept: (id) => api.post(`/orders/${id}/accept/`).then((r) => r.data),
  reject: (id, reason) => api.post(`/orders/${id}/reject/`, { reason }).then((r) => r.data),
  cancel: (id, reason) => api.post(`/orders/${id}/cancel/`, { reason }).then((r) => r.data),
  process: (id) => api.post(`/orders/${id}/process/`).then((r) => r.data),
  readyForPickup: (id) => api.post(`/orders/${id}/ready-for-pickup/`).then((r) => r.data),
};
