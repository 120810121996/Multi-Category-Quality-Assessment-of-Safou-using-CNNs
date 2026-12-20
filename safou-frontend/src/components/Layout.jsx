import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Layout() {
  const { user, isAdmin, logout } = useAuth();

  return (
    <div className="app">
      <header className="topbar">
        <span className="brand">Safou Classifier</span>
        <nav className="nav">
          <NavLink to="/" end>Classifier</NavLink>
          <NavLink to="/historique">Historique</NavLink>
          {isAdmin && <NavLink to="/admin" end>Tableau de bord</NavLink>}
          {isAdmin && <NavLink to="/admin/utilisateurs">Utilisateurs</NavLink>}
        </nav>
        <div className="userbox">
          <span className="username">{user.full_name}</span>
          <button className="btn btn-ghost" onClick={logout}>Déconnexion</button>
        </div>
      </header>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
