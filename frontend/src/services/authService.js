import api, { tokens } from "./api";

const profilePath = {
  farmer: "auth/profile/farmer",
  buyer: "auth/profile/buyer",
  transporter: "auth/profile/transporter",
};

export const authService = {
  async login(email, password) {
    const { data } = await api.post("/auth/login/", { email, password });
    tokens.set(data.access, data.refresh);
    return data.user;
  },
  register: (payload) => api.post("/auth/register/", payload).then((r) => r.data),
  async logout() {
    try { await api.post("/auth/logout/", { refresh: tokens.refresh }); } catch { /* ignore */ }
    tokens.clear();
  },
  me: () => api.get("/auth/me/").then((r) => r.data),
  getProfile: (role) => api.get(`/${profilePath[role]}/`).then((r) => r.data),
  updateProfile: (role, payload) => api.patch(`/${profilePath[role]}/`, payload).then((r) => r.data),
};
