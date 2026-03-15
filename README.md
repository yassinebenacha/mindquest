# 🏰 MindQuest — RPG Thérapeutique

<div align="center">

![MindQuest Banner](https://img.shields.io/badge/MindQuest-RPG%20Thérapeutique-8040ff?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyTDIgN2wxMCA1IDEwLTV6TTIgMTdsMTAgNSAxMC01TTIgMTJsMTAgNSAxMC01Ii8+PC9zdmc+)

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![Gemini](https://img.shields.io/badge/Gemini%20AI-4285F4?style=flat-square&logo=google&logoColor=white)](https://ai.google.dev)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-FFD21E?style=flat-square&logo=huggingface&logoColor=black)](https://huggingface.co)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)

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
│   ├── main.py                    # API FastAPI (6 endpoints)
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
| `POST` | `/api/analyze` | Analyse d'émotion d'un texte |
| `POST` | `/api/quest` | Génération de quête thérapeutique |
| `POST` | `/api/chat` | Chat complet (émotion + réponse + quête) |
| `GET` | `/api/explain/{session_id}` | Explication SHAP |
| `GET` | `/api/session/{session_id}` | Données de session |

📖 Documentation interactive : `http://localhost:8000/docs`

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

---

<div align="center">

**Construit avec ❤️ pour le bien-être mental**

⚔️ *Que ta quête te mène vers la sérénité* ⚔️

</div>
