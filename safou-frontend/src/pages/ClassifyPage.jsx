import { useEffect, useRef, useState } from "react";
import ErrorMessage from "../components/ErrorMessage";
import ProbabilityBars from "../components/ProbabilityBars";
import { useClasses } from "../hooks/useClasses";
import { useClassify } from "../hooks/useClassify";
import { percent } from "../utils/format";

export default function ClassifyPage() {
  const { classes, labelByName } = useClasses();
  const { prediction, predict, validate, reset } = useClassify();

  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [correcting, setCorrecting] = useState(false);
  const [correctedId, setCorrectedId] = useState("");
  const cameraInput = useRef(null);
  const galleryInput = useRef(null);

  // Aperçu local de la photo choisie (libéré à chaque changement)
  useEffect(() => {
    if (!file) return setPreviewUrl(null);
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const onPick = (event) => {
    const picked = event.target.files?.[0];
    event.target.value = ""; // permet de reprendre la même photo
    if (picked) setFile(picked);
  };

  const newPhoto = () => {
    reset();
    setFile(null);
    setCorrecting(false);
    setCorrectedId("");
  };

  const confirm = () => validate.mutate({ id: prediction.id, classId: prediction.predicted_class.id });
  const saveCorrection = () => validate.mutate({ id: prediction.id, classId: Number(correctedId) });

  // ---------- Étape 1 : choisir une photo
  if (!prediction) {
    return (
      <section className="card">
        <h2>Nouvelle classification</h2>
        {previewUrl ? (
          <img className="preview" src={previewUrl} alt="Aperçu du safou" />
        ) : (
          <div className="preview preview-empty">Aucune photo sélectionnée</div>
        )}

        <div className="actions">
          <input ref={cameraInput} type="file" accept="image/*" capture="environment" hidden onChange={onPick} />
          <input ref={galleryInput} type="file" accept="image/*" hidden onChange={onPick} />
          <button className="btn" onClick={() => cameraInput.current.click()} disabled={predict.isPending}>
            Prendre une photo
          </button>
          <button className="btn btn-secondary" onClick={() => galleryInput.current.click()} disabled={predict.isPending}>
            Choisir dans la galerie
          </button>
        </div>

        <ErrorMessage error={predict.error} fallback="La classification a échoué" />

        <button className="btn btn-primary btn-block" disabled={!file || predict.isPending}
                onClick={() => predict.mutate(file)}>
          {predict.isPending ? "Analyse en cours…" : "Classifier"}
        </button>
      </section>
    );
  }

  // ---------- Étape 2 : résultat et validation
  const { predicted_class: predicted, validated_class: validated } = prediction;
  const otherClasses = classes.filter((c) => c.id !== predicted.id);

  return (
    <section className="card">
      <h2>Résultat</h2>
      {previewUrl && <img className="preview" src={previewUrl} alt="Safou analysé" />}

      <div className="result-main">
        <span className="result-label">{predicted.label_fr}</span>
        <span className="result-conf">Confiance : {percent(prediction.confidence)}</span>
      </div>
      <ProbabilityBars probabilities={prediction.probabilities} labelByName={labelByName} highlight={predicted.name} />

      {prediction.is_validated ? (
        <div className="alert alert-success">
          {prediction.is_correct
            ? "Résultat confirmé. Merci !"
            : `Correction enregistrée : ${validated.label_fr}. Merci !`}
        </div>
      ) : correcting ? (
        <div className="validation">
          <label>
            Quelle est la bonne classe ?
            <select value={correctedId} onChange={(e) => setCorrectedId(e.target.value)}>
              <option value="">— Choisir —</option>
              {otherClasses.map((c) => <option key={c.id} value={c.id}>{c.label_fr}</option>)}
            </select>
          </label>
          <ErrorMessage error={validate.error} fallback="La validation a échoué" />
          <div className="actions">
            <button className="btn btn-primary" disabled={correctedId === "" || validate.isPending} onClick={saveCorrection}>
              Enregistrer la correction
            </button>
            <button className="btn btn-ghost" onClick={() => setCorrecting(false)}>Annuler</button>
          </div>
        </div>
      ) : (
        <div className="validation">
          <p><strong>Ce résultat est-il correct ?</strong></p>
          <ErrorMessage error={validate.error} fallback="La validation a échoué" />
          <div className="actions">
            <button className="btn btn-primary" disabled={validate.isPending} onClick={confirm}>Oui, correct</button>
            <button className="btn btn-secondary" disabled={validate.isPending} onClick={() => setCorrecting(true)}>
              Non, corriger
            </button>
          </div>
        </div>
      )}

      <button className="btn btn-block" onClick={newPhoto}>Nouvelle photo</button>
    </section>
  );
}
