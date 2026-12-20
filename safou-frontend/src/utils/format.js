export const formatDate = (iso) =>
  iso ? new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" }) : "";

export const percent = (value, digits = 1) =>
  value === null || value === undefined ? "—" : `${(value * 100).toFixed(digits)} %`;
