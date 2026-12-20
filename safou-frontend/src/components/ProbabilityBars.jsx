import { percent } from "../utils/format";

/** Barres de probabilité des 6 classes, triées de la plus probable à la moins probable. */
export default function ProbabilityBars({ probabilities, labelByName, highlight }) {
  const rows = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);
  return (
    <ul className="probs">
      {rows.map(([name, p]) => (
        <li key={name} className={name === highlight ? "probs-top" : ""}>
          <span className="probs-label">{labelByName[name] ?? name}</span>
          <span className="probs-track">
            <span className="probs-fill" style={{ width: `${p * 100}%` }} />
          </span>
          <span className="probs-value">{percent(p, 1)}</span>
        </li>
      ))}
    </ul>
  );
}
