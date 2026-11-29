import api, { results } from "./api";

export const logisticsService = {
  list: (params) => api.get("/logistics/deliveries/", { params }).then(results),
  get: (id) => api.get(`/logistics/deliveries/${id}/`).then((r) => r.data),
  assign: (id, transporter_id) => api.post(`/logistics/deliveries/${id}/assign/`, { transporter_id }).then((r) => r.data),
  accept: (id) => api.post(`/logistics/deliveries/${id}/accept/`).then((r) => r.data),
  updateStatus: (id, payload) => api.post(`/logistics/deliveries/${id}/update-status/`, payload).then((r) => r.data),
  confirm: (id, verification_code) => api.post(`/logistics/deliveries/${id}/confirm/`, { verification_code }).then((r) => r.data),
  tracking: (id) => api.get(`/logistics/deliveries/${id}/tracking/`).then((r) => r.data),
};
