import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "./AuthContext";

/** Redirige vers /login si non connecté ; vers / si le rôle requis n'est pas le bon. */
export default function ProtectedRoute({ role, children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <div className="center-screen">Chargement…</div>;
  if (!user) return <Navigate to="/login" replace state={{ from: location }} />;
  if (role && user.role !== role) return <Navigate to="/" replace />;
  return children;
}
