import api, { results } from "./api";

export const notificationService = {
  list: () => api.get("/notifications/").then(results),
  unread: () => api.get("/notifications/unread/").then((r) => r.data),
  markRead: (id) => api.post(`/notifications/${id}/read/`).then((r) => r.data),
};
