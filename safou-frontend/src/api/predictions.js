import { api } from "./client";

export const classesApi = {
  list: async () => (await api.get("/classes")).data,
};

export const predictionsApi = {
  create: async (file) => {
    const form = new FormData();
    form.append("file", file, file.name || "photo.jpg");
    return (await api.post("/predictions", form)).data;
  },
  list: async ({ page = 1, pageSize = 10, validated } = {}) => {
    const params = { page, page_size: pageSize };
    if (validated !== undefined && validated !== null) params.validated = validated;
    return (await api.get("/predictions", { params })).data;
  },
  validate: async (id, classId) =>
    (await api.patch(`/predictions/${id}/validation`, { class_id: classId })).data,
  imageBlob: async (id) => (await api.get(`/predictions/${id}/image`, { responseType: "blob" })).data,
};
