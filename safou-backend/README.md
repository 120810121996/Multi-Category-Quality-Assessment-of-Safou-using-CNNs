# Safou Classifier : backend (FastAPI, MVC)

## Organisation MVC

| Couche | Dossier | Rôle |
|---|---|---|
| **Model (M)** | `app/models/` | Tables SQLAlchemy : `users`, `classes`, `model_versions`, `predictions` |
| **View (V)** | `app/schemas/` | Représentation JSON des données (Pydantic). L'interface utilisateur est l'application React. |
| **Controller (C)** | `app/controllers/` | Routes HTTP : lisent la requête, appellent un service, renvoient une vue |
| Services | `app/services/` | Logique métier (inférence, stockage des images, statistiques, utilisateurs) |

Flux d'une requête : `React → Controller → Service → Model (PostgreSQL) → Schema (JSON) → React`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # puis renseigner DATABASE_URL et SECRET_KEY
```

La base `safou_db` est créée avec `safou_db.sql` (pgAdmin). L'API ne crée aucune table.

## Modèle

Copier le checkpoint dans `models_store/` avec exactement le nom inscrit dans
`model_versions.checkpoint_file` (par défaut `plums_resnet_model_resnet50_best_model.pth`).
Sans checkpoint, l'API démarre mais `POST /predictions` répond 503.

## Premier administrateur

```bash
python -m scripts.create_admin --email admin@exemple.com --name "Nom Prénom"
```

## Lancement

```bash
uvicorn app.main:app --reload
```

Documentation interactive : http://localhost:8000/docs

## Tests

```bash
pytest
```

## Endpoints

| Méthode | Route | Accès |
|---|---|---|
| POST | `/auth/login` | public (champ `username` = e-mail) |
| GET | `/auth/me` | connecté |
| GET | `/classes` | connecté |
| POST | `/predictions` | connecté (multipart, champ `file`) |
| GET | `/predictions` | connecté (historique personnel) |
| GET | `/predictions/{id}` · `/predictions/{id}/image` | propriétaire ou admin |
| PATCH | `/predictions/{id}/validation` | propriétaire ou admin |
| GET/POST/PATCH | `/admin/users` | admin |
| GET | `/admin/stats` | admin |
| GET | `/admin/export/validated.csv` | admin |
