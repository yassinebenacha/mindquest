# MindQuest — Référence API

> **Base URL** : `http://localhost:8000` (dev) | `https://mindquest-api.onrender.com` (prod)
>
> **Documentation interactive** : `{BASE_URL}/docs` (Swagger UI) | `{BASE_URL}/redoc` (ReDoc)

---

## 🏥 Système

### `GET /api/health`

Vérifie l'état de l'API et de ses services.

```bash
curl http://localhost:8000/api/health
```

**Réponse** :
```json
{
  "status": "ok",
  "version": "1.0.0",
  "services": {
    "emotion_detector": true,
    "rag_engine": true,
    "quest_generator": true,
    "shap_explainer": true
  }
}
```

---

## 🎭 Émotions

### `POST /api/emotion`

Détecte l'émotion dominante dans un texte (format simplifié, FR).

```bash
curl -X POST http://localhost:8000/api/emotion \
  -H "Content-Type: application/json" \
  -d '{"text": "Je me sens très anxieux"}'
```

**Réponse** :
```json
{
  "emotion": "Peur 😰",
  "confidence": 0.92,
  "emoji": "😰",
  "all_scores": {"fear": 0.92, "sadness": 0.04, "anger": 0.02, "joy": 0.01, "surprise": 0.005, "love": 0.005}
}
```

### `POST /api/analyze`

Analyse d'émotion complète (format EmotionResult Pydantic).

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel happy today"}'
```

---

## ⚔️ Quêtes

### `POST /api/quest/generate`

Génère une quête thérapeutique adaptée à l'émotion (format v2).

```bash
curl -X POST http://localhost:8000/api/quest/generate \
  -H "Content-Type: application/json" \
  -d '{"emotion": "fear", "player_level": 3}'
```

**Réponse** :
```json
{
  "id": "uuid...",
  "title": "🌬️ La Quête du Souffle Sacré",
  "description": "Une brume d'anxiété enveloppe le royaume...",
  "emotion_target": "fear",
  "steps": [
    {"step_num": 1, "instruction": "Assieds-toi confortablement...", "duration_seconds": 30},
    {"step_num": 2, "instruction": "Respiration 4-7-8...", "duration_seconds": 120},
    {"step_num": 3, "instruction": "Ancrage sensoriel...", "duration_seconds": 90}
  ],
  "reward": {"xp": 55, "badge": "🌬️ Maître du Souffle", "message": "Tu as apprivoisé la tempête !"},
  "difficulty": 1
}
```

**Table d'adaptation émotions → quêtes** :

| Émotion | Quête | Difficulté |
|---------|-------|-----------|
| fear | 🌬️ Quête du Souffle | 1/5 |
| sadness | ✨ Quête de Lumière | 2/5 |
| anger | 🔨 Quête du Forgeron | 3/5 |
| joy | 🗺️ Quête de l'Explorateur | 4/5 |
| surprise/love | 🔮 Quête du Sage | 3/5 |

### `POST /api/quest` (legacy v1)

Génère une quête au format Quest Pydantic (ancienne version).

---

## 💬 Chat Mentor

### `POST /api/chat/mentor`

Chat avec le mentor Sage, augmenté par le contexte CBT (RAG).

```bash
curl -X POST http://localhost:8000/api/chat/mentor \
  -H "Content-Type: application/json" \
  -d '{"message": "Je me sens stressé", "emotion": "fear", "history": []}'
```

**Réponse** :
```json
{
  "reply": "🛡️ Brave aventurier, je sens que la tempête gronde en toi...",
  "technique_used": "Respiration 4-7-8"
}
```

**Body** :
| Champ | Type | Description |
|-------|------|-------------|
| `message` | string | Message du joueur |
| `emotion` | string | Émotion détectée (optionnel, défaut: "neutral") |
| `history` | array | Historique `[{role, content}]` |

---

## 🔍 Explicabilité SHAP

### `POST /api/shap/explain`

Retourne les 5 mots les plus influents dans la détection d'émotion.

```bash
curl -X POST http://localhost:8000/api/shap/explain \
  -H "Content-Type: application/json" \
  -d '{"text": "Je suis très triste et seul", "emotion": "sadness"}'
```

**Réponse** :
```json
{
  "text": "Je suis très triste et seul",
  "emotion": "sadness",
  "top_words": [
    {"word": "triste", "weight": 0.8, "direction": "positive"},
    {"word": "seul", "weight": 0.6, "direction": "positive"}
  ],
  "explanation": "🔍 L'analyse détecte la tristesse avec 80% de confiance..."
}
```

### `GET /api/explain/{session_id}`

Explication SHAP complète pour la dernière analyse d'une session (format ShapExplanation).

---

## 📊 Rapport Médecin

### `GET /api/report/{player_id}`

Rapport complet pour le dashboard médecin.

```bash
curl http://localhost:8000/api/report/default
```

**Réponse** :
```json
{
  "player_id": "default",
  "timeline": [
    {"timestamp": "2026-03-15T...", "emotion": "fear", "confidence": 0.92}
  ],
  "shap_insights": [...],
  "wellbeing_score": 65,
  "quests_stats": {"completed": 3, "total": 5},
  "emotion_counts": {"fear": 2, "joy": 3}
}
```

**Calcul wellbeing_score** :
```
raw = joy×20 + love×15 + surprise×10 - fear×10 - sadness×8 - anger×5 + quests_completed×5
score = clamp(50 + raw, 0, 100)
```

### `POST /api/session`

Sauvegarde une entrée de session.

```bash
curl -X POST http://localhost:8000/api/session \
  -H "Content-Type: application/json" \
  -d '{"player_id": "hero1", "text_snippet": "je suis content", "emotion": "joy", "confidence": 0.95, "quest_completed": true}'
```

---

## 🔧 Variables d'Environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `GEMINI_API_KEY` | Clé API Google Gemini | *(requis)* |
| `QDRANT_URL` | URL du serveur Qdrant | `""` (fallback local) |
| `QDRANT_COLLECTION` | Nom de la collection Qdrant | `mindquest` |
| `EMBEDDING_MODEL` | Modèle d'embeddings | `all-MiniLM-L6-v2` |
| `EMOTION_MODEL` | Modèle HuggingFace | `bhadresh-savani/distilbert-base-uncased-emotion` |
| `HOST` | Adresse d'écoute | `0.0.0.0` |
| `PORT` | Port d'écoute | `8000` |
| `FRONTEND_URL` | URL du frontend (CORS) | `http://localhost:5173` |

---

## 🚀 Lancer en local

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev

# Tests
cd backend
pytest tests/ -v
```
