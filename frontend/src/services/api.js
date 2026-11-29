// Central axios instance: base URL, JWT header, automatic token refresh on 401.
import axios from "axios";

export const API_URL = import.meta.env.VITE_API_URL || "/api/v1";
export const tokens = {
  get access() { return localStorage.getItem("mk_access"); },
  get refresh() { return localStorage.getItem("mk_refresh"); },
  set(access, refresh) {
    if (access) localStorage.setItem("mk_access", access);
    if (refresh) localStorage.setItem("mk_refresh", refresh);
  },
  clear() {
    localStorage.removeItem("mk_access");
    localStorage.removeItem("mk_refresh");
  },
};

const api = axios.create({ baseURL: API_URL, timeout: 30000 });

api.interceptors.request.use((config) => {
  if (tokens.access) config.headers.Authorization = `Bearer ${tokens.access}`;
  return config;
});

let refreshing = null; // share one refresh call between parallel requests

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    const isAuthCall = original?.url?.includes("/auth/login") || original?.url?.includes("/auth/refresh");
    if (error.response?.status === 401 && !original._retry && !isAuthCall && tokens.refresh) {
      original._retry = true;
      try {
        refreshing = refreshing || axios.post(`${API_URL}/auth/refresh/`, { refresh: tokens.refresh });
        const { data } = await refreshing;
        tokens.set(data.access, data.refresh); // refresh tokens rotate
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch {
        tokens.clear();
        window.dispatchEvent(new Event("mk:logout"));
      } finally {
        refreshing = null;
      }
    }
    return Promise.reject(error);
  }
);

// Lists are paginated ({count, results}); this returns just the array.
export const results = (res) => res.data?.results ?? res.data;

export default api;
