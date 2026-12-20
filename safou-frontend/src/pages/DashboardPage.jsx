import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { adminApi } from "../api/admin";
import ConfusionMatrix from "../components/ConfusionMatrix";
import ErrorMessage from "../components/ErrorMessage";
import { useClasses } from "../hooks/useClasses";
import { useStats } from "../hooks/useStats";
import { COLORS } from "../theme";
import { percent } from "../utils/format";

const MAIN_COLOR = COLORS.orange; // séries principales
const SECOND_COLOR = COLORS.teal;    // séries secondaires (ex. validées)

function Kpi({ label, value, hint }) {
  return (
    <div className="kpi">
      <span className="kpi-value">{value}</span>
      <span className="kpi-label">{label}</span>
      {hint && <span className="kpi-hint">{hint}</span>}
    </div>
  );
}

async function downloadCsv() {
  const blob = await adminApi.exportValidatedCsv();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "predictions_validees.csv";
  a.click();
  URL.revokeObjectURL(url);
}

export default function DashboardPage() {
  const [days, setDays] = useState(30);
  const { data: stats, error, isLoading } = useStats(days);
  const { classes, labelByName } = useClasses();

  if (isLoading) return <p className="muted">Chargement…</p>;
  if (error) return <ErrorMessage error={error} fallback="Impossible de charger les statistiques" />;

  const totalCorrect = stats.models.reduce((s, m) => s + m.correct_count, 0);
  const totalValidated = stats.models.reduce((s, m) => s + m.validated_count, 0);
  const agreement = totalValidated ? totalCorrect / totalValidated : null;

  const daily = stats.daily_volume.map((d) => ({
    jour: new Date(d.day).toLocaleDateString("fr-FR", { day: "2-digit", month: "2-digit" }),
    Prédictions: d.predictions_count,
    Validées: d.validated_count,
  }));
  const distribution = stats.class_distribution.map((c) => ({
    classe: labelByName[c.class_name] ?? c.class_name,
    Prédictions: c.predicted_count,
  }));
  const histogram = stats.confidence_histogram.map((b) => ({
    tranche: `${Math.round(b.lower * 100)}–${Math.round(b.upper * 100)}`,
    Prédictions: b.count,
  }));

  return (
    <div className="stack">
      <div className="row-between">
        <h2>Tableau de bord</h2>
        <div className="actions">
          <select value={days} onChange={(e) => setDays(Number(e.target.value))} aria-label="Période">
            <option value={7}>7 derniers jours</option>
            <option value={30}>30 derniers jours</option>
            <option value={90}>90 derniers jours</option>
          </select>
          <button className="btn btn-secondary" onClick={downloadCsv}>Exporter les validations (CSV)</button>
        </div>
      </div>

      <div className="kpis">
        <Kpi label="Prédictions" value={stats.total_predictions} />
        <Kpi label="Validées" value={stats.validated_count} />
        <Kpi label="Taux de validation" value={percent(stats.validation_rate)} />
        <Kpi label="Concordance modèle / utilisateurs" value={percent(agreement)}
          hint={totalValidated ? `sur ${totalValidated} validations` : "aucune validation"} />
      </div>
      {stats.validation_rate !== null && stats.validation_rate < 0.5 && (
        <div className="alert alert-warn">
          Moins de la moitié des prédictions sont validées : la concordance est à interpréter avec prudence.
        </div>
      )}

      <section className="card">
        <h3>Concordance par version du modèle</h3>
        {stats.models.length === 0 ? <p className="muted">Aucune donnée.</p> : (
          <div className="table-scroll">
            <table className="table">
              <thead><tr><th>Modèle</th><th>Prédictions</th><th>Validées</th><th>Correctes</th><th>Concordance</th></tr></thead>
              <tbody>
                {stats.models.map((m) => (
                  <tr key={m.model_version_id}>
                    <td>{m.model_name}</td><td>{m.total_predictions}</td><td>{m.validated_count}</td>
                    <td>{m.correct_count}</td><td>{percent(m.agreement_rate)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card">
        <h3>Volume quotidien</h3>
        <div className="chart">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={daily}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="jour" /><YAxis allowDecimals={false} /><Tooltip /><Legend />
              <Bar dataKey="Prédictions" fill={MAIN_COLOR} /><Bar dataKey="Validées" fill={SECOND_COLOR} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      <div className="grid-2">
        <section className="card">
          <h3>Répartition des classes prédites</h3>
          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={distribution} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" allowDecimals={false} /><YAxis type="category" dataKey="classe" width={80} /><Tooltip />
                <Bar dataKey="Prédictions" fill={MAIN_COLOR} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="card">
          <h3>Scores de confiance (%)</h3>
          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={histogram}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="tranche" /><YAxis allowDecimals={false} /><Tooltip />
                <Bar dataKey="Prédictions" fill={MAIN_COLOR} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <section className="card">
        <h3>Matrice de confusion</h3>
        <ConfusionMatrix classes={classes} cells={stats.confusion_matrix} />
      </section>
    </div>
  );
}