# Safou Classifier : frontend (React + Vite)

## Organisation (même logique MVC que le backend)

| Couche | Dossier | Rôle |
|---|---|---|
| **Model** | `src/api/` | Accès aux données : un module par ressource de l'API (auth, prédictions, admin) |
| **Controller** | `src/hooks/`, `src/auth/` | État et actions : mutations, requêtes, session, routes protégées |
| **View** | `src/pages/`, `src/components/` | Écrans et composants d'affichage, sans appel réseau direct |

## Démarrage

```bash
npm install
cp .env.example .env     # VITE_API_URL = adresse de l'API FastAPI
npm run dev              # http://localhost:5173
```

Le backend doit tourner (`uvicorn app.main:app --reload`) et autoriser l'origine du frontend
dans `CORS_ORIGINS` (valeur par défaut : `http://localhost:5173`).

## Écrans

| Route | Accès | Contenu |
|---|---|---|
| `/login` | public | Connexion |
| `/` | connecté | Photo → résultat → validation / correction |
| `/historique` | connecté | Historique personnel, filtre validées / à valider |
| `/admin` | admin | Tableau de bord du modèle, export CSV |
| `/admin/utilisateurs` | admin | Création, rôle, activation des comptes |

## Production

```bash
npm run build            # génère dist/
```

La caméra n'est accessible qu'en HTTPS (sauf sur `localhost`).
