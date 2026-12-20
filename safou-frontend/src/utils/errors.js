/** Extrait un message lisible d'une erreur axios (format d'erreur FastAPI). */
export function errorMessage(error, fallback = "Une erreur est survenue") {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((e) => e.msg).join(" ; ");
  if (error?.code === "ERR_NETWORK") return "Impossible de joindre le serveur";
  return fallback;
}
