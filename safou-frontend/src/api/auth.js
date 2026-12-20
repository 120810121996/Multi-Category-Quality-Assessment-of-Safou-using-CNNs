import { api } from "./client";

export const authApi = {
  // L'API attend un formulaire OAuth2 : `username` contient l'e-mail
  login: async (email, password) =>
    (await api.post("/auth/login", new URLSearchParams({ username: email, password }))).data,
  me: async () => (await api.get("/auth/me")).data,
};
