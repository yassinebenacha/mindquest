# 🏰 MindQuest — RPG Thérapeutique

<div align="center">

![MindQuest Banner](https://img.shields.io/badge/MindQuest-RPG%20Thérapeutique-8040ff?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyTDIgN2wxMCA1IDEwLTV6TTIgMTdsMTAgNSAxMC01TTIgMTJsMTAgNSAxMC01Ii8+PC9zdmc+)

[![CI](https://github.com/yassinebenacha/mindquest/actions/workflows/ci.yml/badge.svg)](https://github.com/yassinebenacha/mindquest/actions/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![Gemini](https://img.shields.io/badge/Gemini%20AI-4285F4?style=flat-square&logo=google&logoColor=white)](https://ai.google.dev)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-FFD21E?style=flat-square&logo=huggingface&logoColor=black)](https://huggingface.co)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue?style=flat-square)](LICENSE)

**Un RPG thérapeutique alimenté par l'IA pour le bien-être mental**

*Hackathon Game4Health — iSMAGi, Rabat 🇲🇦 — 3-4 Avril 2026*

</div>

---

## 🎮 Concept

**MindQuest** transforme le suivi du bien-être émotionnel en une aventure RPG immersive. Le joueur interagit avec **Sage**, un compagnon IA bienveillant, qui :

1. 🎭 **Détecte les émotions** dans les messages du joueur (NLP / DistilBERT)
2. 🗡️ **Génère des quêtes thérapeutiques** personnalisées (Gemini AI)
3. 📚 **S'appuie sur des techniques CBT** validées scientifiquement (RAG / Qdrant)
4. 🔍 **Explique ses décisions** de manière transparente (SHAP)

---

## 🏗️ Architecture

```
mindquest/
├── backend/
│   ├── main.py                    # API FastAPI (7 endpoints)
│   ├── emotion_detector.py        # Détection d'émotions (DistilBERT)
│   ├── quest_generator.py         # Génération de quêtes (Gemini)
│   ├── rag_engine.py              # Moteur RAG (LangChain + Qdrant)
│   ├── shap_explainer.py          # Explicabilité (SHAP)
│   ├── models/schemas.py          # Schémas Pydantic (14 modèles)
│   ├── data/therapeutic_resources.json  # 15 ressources CBT
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx      # Chat RPG avec Sage
│   │   │   ├── EmotionDisplay.jsx     # Affichage émotion FR + emoji
│   │   │   ├── EmotionRadar.jsx       # Radar des 6 émotions
│   │   │   ├── QuestCard.jsx          # Carte de quête interactive
│   │   │   └── ShapExplanation.jsx    # Visualisation SHAP
│   │   ├── pages/
│   │   │   ├── HomePage.jsx           # Landing page RPG
│   │   │   ├── GamePage.jsx           # Interface de jeu
│   │   │   └── DashboardPage.jsx      # Tableau de bord
│   │   ├── services/api.js            # Client API Axios
│   │   ├── App.jsx                    # Router principal
│   │   └── index.css                  # Design system RPG
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## 🚀 Installation & Lancement

### Prérequis

- Python 3.11+
- Node.js 18+
- Docker (optionnel, pour Qdrant)

### 1. Backend

```bash
# Créer l'environnement virtuel
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec ta clé GEMINI_API_KEY

# Lancer le serveur
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. Docker (tout-en-un)

```bash
# Lancer backend + frontend + Qdrant
docker compose up --build
```

---

## 🔌 Endpoints API

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/api/health` | État de santé de l'API |
| `POST` | `/api/analyze` | Analyse d'émotion d'un texte (format complet) |
| `POST` | `/api/emotion` | Détection d'émotion simplifiée (FR + emoji) |
| `POST` | `/api/quest` | Génération de quête thérapeutique |
| `POST` | `/api/chat` | Chat complet (émotion + réponse + quête) |
| `GET` | `/api/explain/{session_id}` | Explication SHAP |
| `GET` | `/api/session/{session_id}` | Données de session |

### Exemple `/api/emotion`

```bash
curl -X POST http://localhost:8000/api/emotion \
  -H "Content-Type: application/json" \
  -d '{"text": "Je me sens très anxieux"}'
```

```json
{
  "emotion": "fear",
  "emotion_fr": "Anxiété",
  "emoji": "😰",
  "confidence": 0.9842,
  "all_scores": {
    "fear": 0.9842, "sadness": 0.0081,
    "anger": 0.0034, "joy": 0.0022,
    "surprise": 0.0012, "love": 0.0009
  }
}
```

📖 Documentation interactive : `http://localhost:8000/docs`

---

## 🧠 Pipeline RAG

Le moteur RAG charge **25 techniques CBT** (Thérapie Cognitivo-Comportementale) et les utilise comme contexte pour le mentor Sage :

```
Message joueur → Détection émotion → Recherche CBT pertinente → Prompt Sage + contexte → Réponse personnalisée
```

**Catégories CBT couvertes** : anxiété, tristesse, colère, pensées négatives, respiration, mindfulness

### Endpoint `/api/chat/mentor`

```bash
curl -X POST http://localhost:8000/api/chat/mentor \
  -H "Content-Type: application/json" \
  -d '{"message": "Je me sens stressé", "emotion": "fear", "history": []}'
```

```json
{
  "reply": "🛡️ Courageux héros, le stress est un signal...",
  "technique_used": "Respiration 4-7-8"
}
```

---

## 🧠 Stack Technique

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **API** | FastAPI + Uvicorn | Backend asynchrone haute performance |
| **NLP** | DistilBERT (HuggingFace) | Détection de 6 émotions |
| **LLM** | Gemini Pro (Google AI) | Génération de quêtes et dialogue |
| **RAG** | LangChain + Qdrant | Recherche de ressources thérapeutiques |
| **XAI** | SHAP | Explicabilité des prédictions |
| **Frontend** | React + Vite | Interface utilisateur réactive |
| **Design** | TailwindCSS + Framer Motion | UI animée thème RPG |
| **Infra** | Docker Compose | Déploiement conteneurisé |

---

## 🎭 Les 6 Émotions

| Émotion | Emoji | Stratégie Thérapeutique |
|---------|-------|------------------------|
| Joie | 😊 | Renforcement positif, gratitude |
| Tristesse | 😢 | Restructuration cognitive, activation |
| Colère | 😠 | Respiration, désamorçage |
| Peur | 😰 | Exposition graduelle, ancrage |
| Amour | ❤️ | Connexion sociale, auto-compassion |
| Surprise | 😮 | Exploration, flexibilité cognitive |

---

## 📄 Licence

Projet open-source développé pour le Hackathon **Game4Health** — iSMAGi, Rabat 🇲🇦

Distribué sous licence [Apache 2.0](LICENSE).

---

<div align="center">

**Construit avec ❤️ pour le bien-être mental**

⚔️ *Que ta quête te mène vers la sérénité* ⚔️

</div>
---

## ⚔️ Game Engine — Adaptation des Quêtes

| Émotion | Quête | Thème | Difficulté |
|---------|-------|-------|-----------|
| Fear | 🌬️ Quête du Souffle | Respiration 4-7-8, ancrage | ⭐ |
| Sadness | ✨ Quête de Lumière | Gratitude, connexion sociale | ⭐⭐ |
| Anger | 🔨 Quête du Forgeron | Expression créative, mouvement | ⭐⭐⭐ |
| Joy | 🗺️ Quête de l'Explorateur | Défis cognitifs | ⭐⭐⭐⭐ |
| Surprise / Love | 🔮 Quête du Sage | Introspection, mindfulness | ⭐⭐⭐ |

---

## 🏥 Dashboard Médecin

Interface professionnelle de suivi avec :
- **Timeline émotionnelle** — graphique Recharts (LineChart)
- **Score de bien-être** (0-100) — gauge SVG animée
- **Répartition des émotions** — PieChart interactif
- **Statistiques quêtes** — complétées, taux, sessions

### Calcul du Score de Bien-être
```
score = 50 + (joy×20 + love×15 + surprise×10 - fear×10 - sadness×8 - anger×5 + quests_completed×5)
clamp(0, 100)
```

---

## 🔍 SHAP Explainability

Chaque prédiction d'émotion est expliquée par les **5 mots les plus influents** (analyse lexicale + SHAP).

| Endpoint | Description |
|----------|-------------|
| `POST /api/shap/explain` | Top 5 mots + explication textuelle |
| `GET /api/report/{player_id}` | Rapport complet (timeline + SHAP + score) |
| `POST /api/session` | Sauvegarder une entrée de session |

---

## 🎨 Design System & UI Immersive

L'interface de jeu a été pensée pour l'immersion avec un thème "Dark Fantasy" :
- **Palette** : Fond `#0a0a1a`, Accents Violet (`#6d28d9`), Émeraude (`#10b981`), Or (`#f59e0b`)
- **Composants** : Cartes style "parchemin médiéval", boutons magiques, barres de vie et XP animées (gradient shimmer).
- **Effets (CSS Only)** : Particules flottantes, étoiles scintillantes, brume dynamique, lueurs (glow) sur les éléments interactifs.
- **Onboarding Cynématique** : Animation d'introduction avec orbes émotionnelles flottantes.

*(Ajouter captures d'écran dans le dossier `screenshots/` après le déploiement)*

---

## 🚀 Déploiement

### Backend (Render)
```bash
# Automatique via render.yaml
# URL: https://mindquest-api.onrender.com
```

### Frontend (Vercel)
```bash
cd frontend
npx vercel --prod
# URL: https://mindquest.vercel.app
```

### Variables d'environnement requises
| Variable | Où | Description |
|----------|-----|-------------|
| `GEMINI_API_KEY` | Backend | Clé API Google Gemini |
| `VITE_API_URL` | Frontend | URL du backend déployé |

---

## 🧪 Tests

Les tests backend tournent hors ligne : pas de GPU, pas de clé Gemini, pas de Qdrant,
et le modèle DistilBERT n'est pas téléchargé (un petit classifieur à mots-clés le
remplace, voir `backend/tests/conftest.py`). Les sessions de test sont écrites dans un
dossier temporaire, jamais dans `backend/data/sessions.json`.

```bash
cd backend
pip install -r requirements-test.txt
pytest tests -v --cov=. --cov-report=term-missing
```

48 tests couvrent tous les endpoints : health, `/api/emotion`, `/api/analyze`
(y compris le 503 quand le modèle est indisponible), `/api/quest` et
`/api/quest/generate` (avec le cache), `/api/chat`, `/api/chat/mentor`,
`/api/session`, `/api/explain`, `/api/shap/explain` et le score du rapport médecin.

La CI GitHub Actions (`.github/workflows/ci.yml`) lance ces tests sur Python 3.11 et
3.12, puis `npm ci` et `npm run build` pour le frontend. `npm run lint` est aussi
lancé mais ne bloque pas encore : le frontend a 35 erreurs ESLint à corriger.

📖 **[Référence API complète](docs/API_REFERENCE.md)**

---

> **Statut** : ✅ Étape 7/8 — Tests, Stabilisation & Déploiement (Fait) — **PRÊT POUR LE HACKATHON** 🎮
