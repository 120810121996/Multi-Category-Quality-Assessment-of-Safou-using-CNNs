-- =====================================================================
-- Base de données : safou_db
-- Application de classification des safous (ResNet-50)
-- =====================================================================
-- ÉTAPE 1 : exécuter UNIQUEMENT la ligne ci-dessous, connecté à la base
--           "postgres" (Query Tool sur postgres), puis passer à l'étape 2.
--
--   CREATE DATABASE safou_db ENCODING 'UTF8';
--
-- ÉTAPE 2 : ouvrir un Query Tool sur la base "safou_db" (clic droit sur
--           safou_db > Query Tool) et exécuter tout ce qui suit.
-- =====================================================================

BEGIN;

-- ---------------------------------------------------------------------
-- Types
-- ---------------------------------------------------------------------
CREATE TYPE user_role AS ENUM ('user', 'admin');

-- ---------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name     TEXT        NOT NULL,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    role          user_role   NOT NULL DEFAULT 'user',
    is_active     BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login_at TIMESTAMPTZ
);

CREATE TABLE classes (
    id       SMALLINT PRIMARY KEY,          -- indice de sortie du modèle (0 à 5)
    name     TEXT NOT NULL UNIQUE,
    label_fr TEXT NOT NULL
);

CREATE TABLE model_versions (
    id              SERIAL PRIMARY KEY,
    name            TEXT        NOT NULL UNIQUE,
    checkpoint_file TEXT        NOT NULL,
    test_accuracy   NUMERIC(5,4),
    is_active       BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Un seul modèle actif à la fois
CREATE UNIQUE INDEX uq_model_versions_one_active
    ON model_versions (is_active) WHERE is_active;

CREATE TABLE predictions (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID         NOT NULL REFERENCES users(id)          ON DELETE RESTRICT,
    model_version_id   INTEGER      NOT NULL REFERENCES model_versions(id) ON DELETE RESTRICT,
    image_path         TEXT         NOT NULL,
    predicted_class_id SMALLINT     NOT NULL REFERENCES classes(id)        ON DELETE RESTRICT,
    confidence         NUMERIC(5,4) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    probs              JSONB        NOT NULL,
    validated_class_id SMALLINT     REFERENCES classes(id)                 ON DELETE RESTRICT,
    validated_at       TIMESTAMPTZ,
    created_at         TIMESTAMPTZ  NOT NULL DEFAULT now(),
    -- validated_class_id et validated_at sont soit tous deux renseignés, soit tous deux nuls
    CONSTRAINT ck_validation_coherente
        CHECK ((validated_class_id IS NULL) = (validated_at IS NULL))
);

-- ---------------------------------------------------------------------
-- Index
-- ---------------------------------------------------------------------
CREATE INDEX idx_predictions_user_date  ON predictions (user_id, created_at DESC);
CREATE INDEX idx_predictions_created_at ON predictions (created_at);
CREATE INDEX idx_predictions_model      ON predictions (model_version_id);
CREATE INDEX idx_predictions_validated  ON predictions (validated_class_id);

-- ---------------------------------------------------------------------
-- Données de référence
-- ---------------------------------------------------------------------
-- Ordre des classes tel qu'affiché par le notebook d'entraînement.
-- À vérifier contre le checkpoint avant la mise en production.
INSERT INTO classes (id, name, label_fr) VALUES
    (0, 'unripe',     'Non mûr'),
    (1, 'rotten',     'Pourri'),
    (2, 'unaffected', 'Sain'),
    (3, 'cracked',    'Fendu'),
    (4, 'bruised',    'Meurtri'),
    (5, 'spotted',    'Tacheté');

INSERT INTO model_versions (name, checkpoint_file, test_accuracy, is_active) VALUES
    ('resnet50-v1', 'plums_resnet_model_resnet50_best_model.pth', 0.9107, TRUE);

-- ---------------------------------------------------------------------
-- Vues pour le dashboard admin
-- ---------------------------------------------------------------------

-- Concordance prédiction / validation par modèle
CREATE VIEW v_model_agreement AS
SELECT
    mv.id   AS model_version_id,
    mv.name AS model_name,
    COUNT(*)                                                        AS total_predictions,
    COUNT(p.validated_class_id)                                     AS validated_count,
    COUNT(*) FILTER (WHERE p.validated_class_id = p.predicted_class_id) AS correct_count,
    ROUND(
        COUNT(*) FILTER (WHERE p.validated_class_id = p.predicted_class_id)::numeric
        / NULLIF(COUNT(p.validated_class_id), 0), 4
    )                                                               AS agreement_rate
FROM predictions p
JOIN model_versions mv ON mv.id = p.model_version_id
GROUP BY mv.id, mv.name;

-- Matrice de confusion (prédictions validées uniquement)
CREATE VIEW v_confusion_matrix AS
SELECT
    p.model_version_id,
    cv.name AS true_class,        -- classe validée (vérité terrain)
    cp.name AS predicted_class,   -- classe prédite par le modèle
    COUNT(*) AS n
FROM predictions p
JOIN classes cp ON cp.id = p.predicted_class_id
JOIN classes cv ON cv.id = p.validated_class_id
GROUP BY p.model_version_id, cv.name, cp.name;

-- Volume de prédictions par jour
CREATE VIEW v_daily_volume AS
SELECT
    date_trunc('day', created_at)::date AS day,
    COUNT(*)                            AS predictions_count,
    COUNT(validated_class_id)           AS validated_count
FROM predictions
GROUP BY 1
ORDER BY 1;

-- Taux de validation global (pour juger la fiabilité des autres indicateurs)
CREATE VIEW v_validation_rate AS
SELECT
    COUNT(*)                    AS total_predictions,
    COUNT(validated_class_id)   AS validated_count,
    ROUND(COUNT(validated_class_id)::numeric / NULLIF(COUNT(*), 0), 4) AS validation_rate
FROM predictions;

COMMIT;
