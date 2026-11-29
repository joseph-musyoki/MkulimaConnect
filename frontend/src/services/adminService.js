import api from "./api";

export const adminService = {
  transporters: () => api.get("/auth/transporters/").then((r) => r.data),
};
