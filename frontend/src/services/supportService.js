import api, { results } from "./api";

export const supportService = {
  list: () => api.get("/support/tickets/").then(results),
  create: (payload) => api.post("/support/tickets/", payload).then((r) => r.data),
  get: (id) => api.get(`/support/tickets/${id}/`).then((r) => r.data),
  reply: (id, message) => api.post(`/support/tickets/${id}/messages/`, { message }).then((r) => r.data),
};
