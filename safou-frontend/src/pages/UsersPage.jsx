import { useState } from "react";
import { useAuth } from "../auth/AuthContext";
import ErrorMessage from "../components/ErrorMessage";
import { useUsers } from "../hooks/useUsers";
import { formatDate } from "../utils/format";

const EMPTY = { full_name: "", email: "", password: "", role: "user" };

export default function UsersPage() {
  const { user: me } = useAuth();
  const { users, createUser, updateUser } = useUsers();
  const [form, setForm] = useState(EMPTY);

  const set = (field) => (event) => setForm({ ...form, [field]: event.target.value });

  const onSubmit = (event) => {
    event.preventDefault();
    createUser.mutate(form, { onSuccess: () => setForm(EMPTY) });
  };

  return (
    <div className="stack">
      <h2>Utilisateurs</h2>

      <form className="card form-grid" onSubmit={onSubmit}>
        <h3>Nouvel utilisateur</h3>
        <label>Nom complet<input value={form.full_name} onChange={set("full_name")} required /></label>
        <label>E-mail<input type="email" value={form.email} onChange={set("email")} required /></label>
        <label>Mot de passe (8 caractères min.)
          <input type="password" minLength={8} maxLength={72} value={form.password} onChange={set("password")}
                 autoComplete="new-password" required />
        </label>
        <label>Rôle
          <select value={form.role} onChange={set("role")}>
            <option value="user">Utilisateur</option>
            <option value="admin">Administrateur</option>
          </select>
        </label>
        <ErrorMessage error={createUser.error} fallback="Création impossible" />
        <button className="btn btn-primary" disabled={createUser.isPending}>Créer le compte</button>
      </form>

      <section className="card">
        <ErrorMessage error={users.error} fallback="Impossible de charger les utilisateurs" />
        <ErrorMessage error={updateUser.error} fallback="Modification impossible" />
        {users.isLoading ? <p className="muted">Chargement…</p> : (
          <div className="table-scroll">
            <table className="table">
              <thead><tr><th>Nom</th><th>E-mail</th><th>Rôle</th><th>Actif</th><th>Dernière connexion</th></tr></thead>
              <tbody>
                {users.data?.map((u) => {
                  const isMe = u.id === me.id;
                  return (
                    <tr key={u.id} className={u.is_active ? "" : "row-inactive"}>
                      <td>{u.full_name}{isMe && <span className="badge badge-pending">vous</span>}</td>
                      <td>{u.email}</td>
                      <td>
                        <select value={u.role} disabled={isMe} aria-label={`Rôle de ${u.full_name}`}
                                onChange={(e) => updateUser.mutate({ id: u.id, role: e.target.value })}>
                          <option value="user">Utilisateur</option>
                          <option value="admin">Administrateur</option>
                        </select>
                      </td>
                      <td>
                        <input type="checkbox" checked={u.is_active} disabled={isMe}
                               aria-label={`Compte actif : ${u.full_name}`}
                               onChange={(e) => updateUser.mutate({ id: u.id, is_active: e.target.checked })} />
                      </td>
                      <td>{formatDate(u.last_login_at) || "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
