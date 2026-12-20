import { COLORS } from "../theme";

/**
 * Matrice de confusion : lignes = classe validée (vérité terrain), colonnes = classe prédite.
 * L'intensité de la couleur représente la part de la ligne.
 */
export default function ConfusionMatrix({ classes, cells }) {
  const count = new Map(cells.map((c) => [`${c.true_class}|${c.predicted_class}`, c.n]));
  const rowTotal = (name) => classes.reduce((sum, c) => sum + (count.get(`${name}|${c.name}`) ?? 0), 0);

  if (cells.length === 0) return <p className="muted">Aucune prédiction validée pour le moment.</p>;

  return (
    <div className="table-scroll">
      <table className="confusion">
        <thead>
          <tr>
            <th className="corner">Réel ↓ / Prédit →</th>
            {classes.map((c) => <th key={c.id}>{c.label_fr}</th>)}
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {classes.map((row) => {
            const total = rowTotal(row.name);
            return (
              <tr key={row.id}>
                <th>{row.label_fr}</th>
                {classes.map((col) => {
                  const n = count.get(`${row.name}|${col.name}`) ?? 0;
                  const alpha = total ? (n / total) * 0.85 : 0;
                  return (
                    <td
                      key={col.id}
                      className={row.id === col.id ? "diag" : ""}
                      style={{
                        backgroundColor: n ? `rgba(${COLORS.tealRgb}, ${alpha.toFixed(2)})` : undefined,
                        color: alpha > 0.45 ? "#fff" : undefined
                      }}
                    >
                      {n || ""}
                    </td>
                  );
                })}
                <td className="total">{total || ""}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}