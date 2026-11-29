import api, { results } from "./api";

// Sends multipart only when a photo is attached.
const body = (payload) => {
  if (!(payload.image instanceof File)) { const { image, ...rest } = payload; return rest; }
  const fd = new FormData();
  Object.entries(payload).forEach(([k, v]) => v !== undefined && v !== null && v !== "" && fd.append(k, v));
  return fd;
};

export const marketplaceService = {
  categories: () => api.get("/marketplace/categories/").then((r) => r.data),
  listings: (params) => api.get("/marketplace/listings/", { params }).then((r) => r.data), // {count, results}
  listing: (id) => api.get(`/marketplace/listings/${id}/`).then((r) => r.data),
  myListings: (params) => api.get("/marketplace/my-listings/", { params }).then(results),
  create: (payload) => api.post("/marketplace/listings/", body(payload)).then((r) => r.data),
  update: (id, payload) => api.patch(`/marketplace/listings/${id}/`, body(payload)).then((r) => r.data),
  remove: (id) => api.delete(`/marketplace/listings/${id}/`),
  markUnavailable: (id) => api.post(`/marketplace/listings/${id}/mark-unavailable/`).then((r) => r.data),
  markAvailable: (id) => api.post(`/marketplace/listings/${id}/mark-available/`).then((r) => r.data),
};
