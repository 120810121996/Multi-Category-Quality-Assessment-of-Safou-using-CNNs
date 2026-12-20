# 🥑 Safou Classifier API

API REST de classification d'images de **safou** (prune africaine) par apprentissage profond.
Elle expose un service d'inférence (ResNet-50) autour duquel s'articulent la gestion des
utilisateurs, la validation humaine des prédictions et un tableau de bord de suivi du modèle.

> Le projet est pensé comme une boucle **MLOps** complète : chaque prédiction peut être validée
> ou corrigée par l'utilisateur, puis exportée pour le réentraînement du modèle.

---

## 📋 Table des matières

- [Fonctionnalités](#-fonctionnalités)
- [Stack technique](#-stack-technique)
- [Architecture du projet](#-architecture-du-projet)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Lancement](#-lancement)
- [Documentation API](#-documentation-api)
- [Endpoints principaux](#-endpoints-principaux)
- [Modèle de données](#-modèle-de-données)
- [Notes sur le modèle ML](#-notes-sur-le-modèle-ml)
- [Sécurité](#-sécurité)
- [Tests](#-tests)
- [Contribuer](#-contribuer)
- [Licence](#-licence)

---

## ✨ Fonctionnalités

- 🔐 **Authentification JWT** (bcrypt + HS256) avec gestion des rôles `user` / `admin`.
- 🖼️ **Prédiction d'image** : upload d'une photo → classe prédite + distribution de probabilités.
- ✅ **Validation humaine** : l'utilisateur confirme ou corrige la classe prédite
  (boucle de *human-in-the-loop*).
- 📊 **Dashboard statistiques** : accord par version de modèle, matrice de confusion,
  volume quotidien, répartition des classes, histogramme de confiance.
- 📤 **Export CSV** des prédictions validées pour réentraînement.
- 🧩 **Multi-versions de modèles** : une version active à la fois, historique conservé.
- 🛡️ **Gestion centralisée des erreurs métier** (codes HTTP cohérents).
- 🔒 **Stockage d'images sécurisé** (anti path-traversal, validation de format).

---

## 🧰 Stack technique

| Composant        | Technologie                                        |
|------------------|----------------------------------------------------|
| Framework web    | **FastAPI** (Python 3.11+)                         |
| ORM              | **SQLAlchemy 2.0** (style déclaratif typé)         |
| Base de données  | **PostgreSQL** (SQLite supporté en dev)            |
| Modèle ML        | **PyTorch + timm** (ResNet-50, 6 classes)          |
| Traitement image | **Pillow**                                         |
| Auth             | **PyJWT** + **bcrypt**                             |
| Validation       | **Pydantic v2**                                    |
| Serveur ASGI     | **Uvicorn**                                        |

---

## 🏗 Architecture du projet

```
app/
├── main.py                    # Point d'entrée FastAPI (lifespan, CORS, exception handlers)
├── config.py                  # Paramètres (Pydantic Settings, chargés depuis .env)
├── database.py                # Engine, SessionLocal, Base déclarative
├── controllers/               # Couche API (routes FastAPI)
│   ├── admin_controller.py    # /admin/* — réservé aux administrateurs
│   ├── auth_controller.py     # /auth/*  — login, profil courant
│   └── prediction_controller.py # /predictions/* et /classes
├── core/                      # Transverse
│   ├── deps.py                # Dépendances FastAPI (user courant, rôle, inférence)
│   ├── exceptions.py          # AppError et dérivées (mapping HTTP)
│   └── security.py            # Hachage bcrypt, JWT
├── models/                    # Couche M — entités SQLAlchemy
│   ├── user.py
│   ├── prediction.py
│   ├── model_version.py
│   └── plum_class.py
├── schemas/                   # Couche DTO — schémas Pydantic
│   ├── auth.py
│   ├── user.py
│   ├── prediction.py
│   └── stats.py
└── services/                  # Couche métier
    ├── user_service.py
    ├── prediction_service.py
    ├── stats_service.py
    ├── inference_service.py   # Chargement et exécution du modèle ResNet-50
    └── storage_service.py     # Validation et persistance des images
```

**Principe** : `controller → service → model`. Les services lèvent des `AppError`,
converties en réponses HTTP par un handler global dans `main.py`. Aucune logique
métier dans les contrôleurs, aucune dépendance FastAPI dans les services.

---

## 🧾 Prérequis

- **Python 3.11+**
- **PostgreSQL 14+** (ou SQLite pour un démarrage rapide)
- Un **checkpoint PyTorch** (`.pt` / `.pth`) du modèle ResNet-50 entraîné
- Un dossier `models/` contenant les checkpoints
- (Optionnel) **Docker** et **Docker Compose**

---

## ⚙️ Installation

```bash
# 1. Cloner le dépôt
git clone <url-du-repo> safou-classifier
cd safou-classifier

# 2. Créer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

# 3. Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

# 4. Copier le fichier d'exemple et l'adapter
cp .env.example .env
```

---

## 🔧 Configuration

Toutes les variables sont chargées par `app/config.py` (Pydantic Settings) depuis
l'environnement ou un fichier `.env`.

| Variable                     | Description                                                | Défaut                    |
|------------------------------|------------------------------------------------------------|---------------------------|
| `SECRET_KEY`                 | Clé de signature des jetons JWT (à changer absolument)     | *(obligatoire)*           |
| `JWT_ALGORITHM`              | Algorithme de signature                                    | `HS256`                   |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| Durée de vie d'un jeton                                    | `60`                      |
| `DATABASE_URL`               | URI SQLAlchemy (ex. `postgresql+psycopg://user:pwd@host/db`)| *(obligatoire)*          |
| `MAX_UPLOAD_MB`              | Taille maximale d'une image                                | `10`                      |
| `UPLOAD_DIR`                 | Dossier de stockage des images                             | `./uploads`               |
| `MODELS_DIR`                 | Dossier des checkpoints                                    | `./models`                |
| `DEVICE`                     | Périphérique d'inférence (`cpu`, `cuda`)                   | `cpu`                     |
| `CORS_ORIGINS`               | Origines autorisées (liste séparée par des virgules)       | `*`                       |

### Exemple de `.env`

```dotenv
SECRET_KEY=change-me-with-openssl-rand-hex-32
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

DATABASE_URL=postgresql+psycopg://safou:safou@localhost:5432/safou
MAX_UPLOAD_MB=10

UPLOAD_DIR=./uploads
MODELS_DIR=./models
DEVICE=cpu

CORS_ORIGINS=http://localhost:5173,https://app.example.com
```

### Base de données

L'application suppose que le schéma (tables `users`, `predictions`, `classes`,
`model_versions`) et les données de référence (les 6 classes + un modèle actif)
sont déjà présents. Fournir un script d'initialisation ou une migration Alembic
(voir `scripts/init_db.sql` si présent).

---

## 🚀 Lancement

### Développement

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

> ⚠️ Chaque worker charge sa propre copie du modèle en mémoire. En CPU, préférer
> **1 worker** ou passer sur GPU. Le service d'inférence sérialise les appels
> (verrou interne) pour éviter la contention.

### Docker (exemple)

```bash
docker compose up --build
```

---

## 📖 Documentation API

Une fois lancé, la documentation interactive est disponible sur :

- **Swagger UI** : <http://localhost:8000/docs>
- **ReDoc** : <http://localhost:8000/redoc>

Authentification : `POST /auth/login` avec un `username` = e-mail et un `password`.
Le jeton retourné doit être envoyé en en-tête `Authorization: Bearer <token>`.

---

## 🔌 Endpoints principaux

### Authentification
| Méthode | Route          | Description                          |
|---------|----------------|--------------------------------------|
| `POST`  | `/auth/login`  | Connexion (form-urlencoded)          |
| `GET`   | `/auth/me`     | Profil de l'utilisateur courant      |

### Prédictions (utilisateur authentifié)
| Méthode | Route                             | Description                                     |
|---------|-----------------------------------|-------------------------------------------------|
| `GET`   | `/classes`                        | Référentiel des 6 classes                       |
| `POST`  | `/predictions`                    | Upload d'une image → classe prédite + probs     |
| `GET`   | `/predictions`                    | Historique paginé (filtre `validated=`)         |
| `GET`   | `/predictions/{id}`               | Détail d'une prédiction                         |
| `PATCH` | `/predictions/{id}/validation`    | Confirmer ou corriger la classe                 |
| `GET`   | `/predictions/{id}/image`         | Récupérer l'image associée                      |

### Administration (rôle `admin`)
| Méthode | Route                          | Description                                    |
|---------|--------------------------------|------------------------------------------------|
| `GET`   | `/admin/users`                 | Lister les utilisateurs                        |
| `POST`  | `/admin/users`                 | Créer un utilisateur                           |
| `PATCH` | `/admin/users/{id}`            | Modifier (rôle, activation, mot de passe)      |
| `GET`   | `/admin/stats`                 | Statistiques du dashboard                      |
| `GET`   | `/admin/export/validated.csv`  | Export CSV des prédictions validées            |

### Santé
| Méthode | Route     | Description                                     |
|---------|-----------|-------------------------------------------------|
| `GET`   | `/health` | Statut de l'API + chargement du modèle          |

### Exemple — prédiction

```bash
# 1. Login
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -d "username=alice@example.com&password=secret123" | jq -r .access_token)

# 2. Prédiction
curl -X POST http://localhost:8000/predictions \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@safou.jpg" | jq

# 3. Validation (confirmer la classe prédite)
curl -X PATCH http://localhost:8000/predictions/<id>/validation \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"class_id": 2}'
```

---

## 🗄 Modèle de données

```
┌──────────┐       ┌───────────────┐       ┌───────────────────┐
│  users   │──────<│  predictions  │>──────│  model_versions   │
└──────────┘       └───────┬───────┘       └───────────────────┘
                           │
                           │ predicted_class_id / validated_class_id
                           ▼
                     ┌───────────┐
                     │  classes  │  (6 lignes de référence, id = indice de sortie)
                     └───────────┘
```

- **`users`** : comptes (rôle `user` ou `admin`, activation, dernier login).
- **`predictions`** : une ligne par prédiction — image, modèle utilisé, classe prédite,
  confiance, distribution (`probs` JSONB), classe validée + horodatage.
- **`model_versions`** : une ligne par checkpoint — nom, fichier, précision de test,
  indicateur `is_active` (une seule version active à la fois).
- **`classes`** : table de référence figée des 6 classes. **`id` = indice de sortie
  du modèle** (0 à N-1), garantie par le service d'inférence.

---

## 🧠 Notes sur le modèle ML

- **Architecture** : ResNet-50 (`timm.create_model("resnet50", pretrained=False, num_classes=6)`).
- **Prétraitement** — reproduit exactement celui du notebook d'entraînement :
  1. `ToTensor()`
  2. `Resize((224, 224), antialias=False)`
  3. `Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])`
- **Chargement** : au démarrage (`lifespan`), la version `is_active=True` est chargée.
  En cas d'échec, l'API démarre quand même mais `/predictions` renvoie **503**
  (`ServiceUnavailableError`) jusqu'à résolution.
- **Concurrence** : un verrou (`threading.Lock`) sérialise les appels au modèle partagé.
- **Classes** : le service vérifie que les `id` de la table `classes` forment
  exactement `0..N-1` — sinon **503** (incohérence référentiel / modèle).

---

## 🔒 Sécurité

- **Mots de passe** : bcrypt (coût par défaut), tronqués à 72 octets (limite bcrypt).
- **Jetons** : JWT HS256, `sub` = UUID utilisateur, expiration configurable.
- **Images** :
  - Validation stricte par Pillow (`verify()` + réouverture) — formats autorisés :
    **JPEG, PNG, WEBP** uniquement.
  - Taille limitée par `MAX_UPLOAD_MB`.
  - Stockage hors du dossier statique, servi via un endpoint authentifié.
  - Protection anti **path traversal** dans `storage_service.resolve_path`.
- **Admin** : un administrateur ne peut pas modifier son propre rôle ni se désactiver
  (évite l'auto-verrouillage).
- **Isolation** : un utilisateur ne peut consulter que ses propres prédictions ;
  un admin voit tout.
- **Erreurs** : les erreurs métier n'exposent jamais de stack trace (handler dédié).

**À faire avant mise en production** :
- Changer `SECRET_KEY` (générer avec `openssl rand -hex 32`).
- Restreindre `CORS_ORIGINS` aux domaines réels.
- Servir derrière un reverse-proxy HTTPS (Nginx, Traefik…).
- Ajouter du rate-limiting sur `/auth/login` et `/predictions`.

---

## 🧪 Tests

> ⚠️ La suite de tests n'est pas encore présente dans ce dépôt. Structure recommandée :

```
tests/
├── conftest.py                  # fixtures : db en mémoire, client TestClient, admin/user
├── test_auth.py
├── test_predictions.py
├── test_admin.py
└── services/
    ├── test_user_service.py
    ├── test_prediction_service.py
    └── test_stats_service.py
```

Lancement (une fois en place) :

```bash
pytest -v --cov=app --cov-report=term-missing
```

---

## 🤝 Contribuer

1. Créer une branche depuis `main` : `git checkout -b feat/ma-fonctionnalite`.
2. Respecter la séparation **controller → service → model**.
3. Ajouter/mettre à jour les schémas Pydantic en cas de changement d'API.
4. Écrire les tests correspondants.
5. Ouvrir une Pull Request avec une description claire.

Style : `ruff` (lint + format), `mypy` (typage) — configuration à ajouter dans
`pyproject.toml`.

---

## 📄 Licence

À définir (MIT, Apache 2.0, propriétaire…). Voir le fichier `LICENSE` s'il existe.
