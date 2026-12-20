import { errorMessage } from "../utils/errors";

export default function ErrorMessage({ error, fallback }) {
  if (!error) return null;
  return <div className="alert alert-error" role="alert">{errorMessage(error, fallback)}</div>;
}
