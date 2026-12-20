import { useState } from "react";
import AuthImage from "../components/AuthImage";
import ErrorMessage from "../components/ErrorMessage";
import { useHistory } from "../hooks/useHistory";
import { formatDate, percent } from "../utils/format";

const FILTERS = [
  { label: "Toutes", value: undefined },
  { label: "Validées", value: true },
  { label: "À valider", value: false },
];

function Status({ p }) {
  if (!p.is_validated) return <span className="badge badge-pending">Non validée</span>;
  return p.is_correct ? (
    <span className="badge badge-ok">Confirmée</span>
  ) : (
    <span className="badge badge-fix">Corrigée : {p.validated_class.label_fr}</span>
  );
}

export default function HistoryPage() {
  const [page, setPage] = useState(1);
  const [filterIndex, setFilterIndex] = useState(0);
  const { data, error, isLoading, isFetching } = useHistory({ page, validated: FILTERS[filterIndex].value });

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1;

  return (
    <section className="card">
      <div className="row-between">
        <h2>Historique</h2>
        <select value={filterIndex} aria-label="Filtrer"
                onChange={(e) => { setFilterIndex(Number(e.target.value)); setPage(1); }}>
          {FILTERS.map((f, i) => <option key={f.label} value={i}>{f.label}</option>)}
        </select>
      </div>

      <ErrorMessage error={error} fallback="Impossible de charger l'historique" />
      {isLoading && <p className="muted">Chargement…</p>}
      {data?.items.length === 0 && <p className="muted">Aucune classification.</p>}

      <ul className="history" style={{ opacity: isFetching ? 0.6 : 1 }}>
        {data?.items.map((p) => (
          <li key={p.id}>
            <AuthImage predictionId={p.id} alt={p.predicted_class.label_fr} className="thumb" />
            <div className="history-info">
              <strong>{p.predicted_class.label_fr}</strong>
              <span className="muted">{percent(p.confidence)} · {formatDate(p.created_at)}</span>
              <Status p={p} />
            </div>
          </li>
        ))}
      </ul>

      {data && data.total > data.page_size && (
        <div className="pager">
          <button className="btn btn-ghost" disabled={page <= 1} onClick={() => setPage(page - 1)}>← Précédent</button>
          <span>Page {page} / {totalPages}</span>
          <button className="btn btn-ghost" disabled={page >= totalPages} onClick={() => setPage(page + 1)}>Suivant →</button>
        </div>
      )}
    </section>
  );
}
