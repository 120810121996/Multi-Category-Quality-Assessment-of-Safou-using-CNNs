import { api } from "./client";

export const adminApi = {
  listUsers: async () => (await api.get("/admin/users")).data,
  createUser: async (payload) => (await api.post("/admin/users", payload)).data,
  updateUser: async (id, payload) => (await api.patch(`/admin/users/${id}`, payload)).data,
  stats: async ({ days = 30 } = {}) => (await api.get("/admin/stats", { params: { days } })).data,
  exportValidatedCsv: async () =>
    (await api.get("/admin/export/validated.csv", { responseType: "blob" })).data,
};
