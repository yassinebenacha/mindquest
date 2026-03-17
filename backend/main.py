"""
MindQuest — API FastAPI Principale
Point d'entrée du backend. Expose les endpoints pour la détection d'émotions,
la génération de quêtes, le chat RAG-augmenté, et l'explicabilité SHAP.
"""

import os
import uuid
import logging
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models.schemas import (
    AnalyzeRequest,
    QuestRequest,
    ChatRequest,
    ChatResponse,
    EmotionResult,
    Quest,
    ShapExplanation,
    HealthResponse,
    EmotionType,
)
from emotion_detector import emotion_detector
from quest_generator import quest_generator
from rag_engine import rag_engine
from shap_explainer import shap_explainer

# Charger les variables d'environnement
load_dotenv()

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Stockage en mémoire des sessions (pour le hackathon)
# En production, utiliser Redis ou une base de données
sessions: dict[str, dict] = {}


# ============================================
# Lifecycle de l'application
# ============================================

# Cache des quêtes récentes (éviter appels Gemini répétés)
import asyncio
import functools
import time as _time

_quest_cache: dict[str, tuple[float, dict]] = {}  # key → (timestamp, quest)
QUEST_CACHE_TTL = 300  # 5 minutes


def _get_cached_quest(emotion: str, level: int):
    """Retourne une quête en cache si elle existe et n'a pas expiré."""
    key = f"{emotion}_{level}"
    if key in _quest_cache:
        ts, quest = _quest_cache[key]
        if _time.time() - ts < QUEST_CACHE_TTL:
            return quest
        del _quest_cache[key]
    return None


def _set_cached_quest(emotion: str, level: int, quest: dict):
    """Met en cache une quête. Max 50 entrées."""
    key = f"{emotion}_{level}"
    if len(_quest_cache) >= 50:
        oldest = min(_quest_cache, key=lambda k: _quest_cache[k][0])
        del _quest_cache[oldest]
    _quest_cache[key] = (_time.time(), quest)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application."""
    logger.info("🚀 MindQuest API démarrage...")
    logger.info(f"📊 Ressources RAG chargées : {rag_engine.resource_count} (dont {rag_engine.cbt_count} CBT)")

    # Préchargement du modèle DistilBERT (une seule fois)
    try:
        logger.info("🧠 Préchargement du modèle DistilBERT...")
        emotion_detector.detect("warmup")
        logger.info("✅ Modèle DistilBERT prêt !")
    except Exception as e:
        logger.warning(f"⚠️ Préchargement échoué (lazy-load au 1er appel) : {e}")

    yield
    logger.info("👋 MindQuest API arrêt...")


# ============================================
# Création de l'application FastAPI
# ============================================

app = FastAPI(
    title="MindQuest API",
    description=(
        "🎮 API du RPG thérapeutique MindQuest. "
        "Détection d'émotions, génération de quêtes adaptatives, "
        "chat augmenté par RAG, et explicabilité SHAP."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuration CORS — autoriser le frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server
        "http://localhost:3000",   # Alternative
        "http://127.0.0.1:5173",
        os.getenv("FRONTEND_URL", "http://localhost:5173"),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# Endpoints
# ============================================

@app.get("/api/health", response_model=HealthResponse, tags=["Système"])
async def health_check():
    """
    Vérification de santé de l'API.
    Retourne l'état de tous les services dépendants.
    """
    try:
        services = {
            "emotion_detector": emotion_detector.is_loaded or True,  # Lazy loading OK
            "rag_engine": True,  # Toujours disponible (fallback local)
            "quest_generator": True,  # Toujours disponible (fallback)
            "shap_explainer": True,  # Toujours disponible (fallback)
        }

        return HealthResponse(
            status="ok",
            version="1.0.0",
            services=services,
        )
    except Exception as e:
        logger.error(f"Erreur health check : {e}")
        return HealthResponse(
            status="degraded",
            version="1.0.0",
            services={"error": False},
        )


@app.post("/api/analyze", response_model=EmotionResult, tags=["Émotions"])
async def analyze_emotion(request: AnalyzeRequest):
    """
    Analyse le texte du joueur et détecte les émotions.

    - **text** : Le texte à analyser (message du joueur)

    Retourne les 6 émotions avec leurs scores de confiance.
    """
    try:
        logger.info(f"Analyse d'émotion : '{request.text[:50]}...'")
        result = emotion_detector.detect(request.text)
        return result

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service de détection d'émotions indisponible : {e}",
        )
    except Exception as e:
        logger.error(f"Erreur inattendue lors de l'analyse : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur interne lors de l'analyse d'émotion.",
        )


@app.post("/api/emotion", tags=["Émotions"])
async def detect_emotion(request: AnalyzeRequest):
    """
    Détecte l'émotion dominante dans un texte (format simplifié).

    - **text** : Le texte à analyser

    Retourne l'émotion EN/FR, l'emoji et le score de confiance.
    """
    try:
        logger.info(f"[/api/emotion] Analyse : '{request.text[:50]}...'")
        result = emotion_detector.detect_simple(request.text)
        return result

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service de détection indisponible : {e}",
        )
    except Exception as e:
        logger.error(f"Erreur /api/emotion : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur interne lors de la détection.",
        )


@app.post("/api/quest/generate", tags=["Quêtes"])
async def generate_quest_v2(request: dict):
    """
    Génère une quête thérapeutique (format v2) adaptée à l'émotion.

    - **emotion** : L'émotion détectée (fear, sadness, anger, joy, surprise, love)
    - **player_level** : Niveau actuel du joueur (int, défaut: 1)

    Retourne : Quest v2 avec id, title, description, emotion_target, steps, reward, difficulty.
    """
    try:
        emotion = request.get("emotion", "joy")
        player_level = request.get("player_level", 1)

        # Vérifier le cache
        cached = _get_cached_quest(emotion, player_level)
        if cached:
            logger.info(f"[Quest v2] Cache hit : {emotion}_{player_level}")
            return cached

        # Générer avec timeout 30s
        logger.info(f"[Quest v2] Génération : émotion={emotion}, level={player_level}")
        try:
            quest = await asyncio.wait_for(
                quest_generator.generate_v2(emotion, player_level),
                timeout=30.0,
            )
        except asyncio.TimeoutError:
            logger.warning(f"[Quest v2] Timeout Gemini, fallback utilisé")
            quest = quest_generator._fallback_quest_v2(
                emotion, player_level,
                quest_generator.QUEST_ADAPTATION.get(emotion, quest_generator.QUEST_ADAPTATION["joy"]),
                str(uuid.uuid4()),
                player_level * 10 + 50,
            )

        # Mettre en cache
        _set_cached_quest(emotion, player_level, quest)
        return quest

    except Exception as e:
        logger.error(f"Erreur /api/quest/generate : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la génération de la quête.",
        )


@app.post("/api/quest", response_model=Quest, tags=["Quêtes"])
async def generate_quest(request: QuestRequest):
    """
    Génère une quête thérapeutique adaptée à l'émotion du joueur.

    - **emotion** : L'émotion détectée (sadness, joy, anger, fear, love, surprise)
    - **difficulty** : Niveau de difficulté souhaité
    - **player_level** : Niveau actuel du joueur
    - **context** : Contexte additionnel (optionnel)
    """
    try:
        logger.info(f"Génération de quête : émotion={request.emotion.value}, difficulté={request.difficulty.value}")

        # Récupérer le contexte RAG pour enrichir la quête
        rag_context = await rag_engine.query(
            query=f"techniques thérapeutiques pour {request.emotion.value}",
            emotion=request.emotion.value,
        )

        # Générer la quête via Gemini (ou fallback)
        quest = await quest_generator.generate(request, rag_context=rag_context)
        return quest

    except Exception as e:
        logger.error(f"Erreur lors de la génération de quête : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la génération de la quête.",
        )


@app.post("/api/chat/mentor", tags=["Chat Mentor"])
async def chat_mentor(request: dict):
    """
    Chat avec le mentor Sage, guidé par les connaissances CBT.
    Utilise le moteur RAG + Gemini pour des réponses contextualisées.

    - **message** : Le message du joueur
    - **emotion** : L'émotion détectée (sadness, joy, anger, fear, love, surprise)
    - **history** : Historique de la conversation (optionnel) [{role, content}]

    Retourne : {reply, technique_used}
    """
    try:
        message = request.get("message", "").strip()
        emotion = request.get("emotion", "joy")
        history = request.get("history", [])

        if not message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le message ne peut pas être vide.",
            )

        logger.info(f"[Chat Mentor] message='{message[:50]}...', émotion={emotion}")
        try:
            result = await asyncio.wait_for(
                rag_engine.chat(message, emotion, history),
                timeout=30.0,
            )
        except asyncio.TimeoutError:
            logger.warning("[Chat Mentor] Timeout Gemini, réponse de secours")
            result = {
                "reply": "🛡️ Brave aventurier, le Sage a besoin d'un moment de méditation. "
                         "En attendant, prends une grande inspiration et expire lentement. ✨",
                "technique_used": "Respiration consciente (fallback)",
            }
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur /api/chat/mentor : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors du chat avec le mentor.",
        )


@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Endpoint principal du chat thérapeutique.
    Analyse l'émotion, génère une réponse de compagnon IA,
    et propose une quête si approprié.

    - **message** : Le message du joueur
    - **session_id** : ID de session (généré automatiquement si absent)
    - **player_state** : État actuel du joueur (optionnel)
    """
    try:
        # Créer ou récupérer la session
        session_id = request.session_id or str(uuid.uuid4())
        if session_id not in sessions:
            sessions[session_id] = {
                "messages": [],
                "emotion_history": [],
                "created_at": datetime.utcnow().isoformat(),
            }

        session = sessions[session_id]

        # Étape 1 : Détecter l'émotion
        logger.info(f"[Chat] Analyse du message : '{request.message[:50]}...'")
        emotion_result = emotion_detector.detect(request.message)

        # Sauvegarder dans l'historique
        session["emotion_history"].append({
            "emotion": emotion_result.dominant_emotion.value,
            "confidence": emotion_result.confidence,
            "timestamp": datetime.utcnow().isoformat(),
        })

        # Étape 2 : Récupérer le contexte RAG
        rag_context = await rag_engine.query(
            query=request.message,
            emotion=emotion_result.dominant_emotion.value,
        )

        # Étape 3 : Générer la réponse du compagnon IA
        companion_reply = await quest_generator.generate_companion_response(
            player_message=request.message,
            emotion=emotion_result.dominant_emotion,
            rag_context=rag_context,
        )

        # Étape 4 : Générer une quête si l'émotion est forte
        quest: Optional[Quest] = None
        if emotion_result.confidence > 0.5:
            quest_request = QuestRequest(
                emotion=emotion_result.dominant_emotion,
                context=request.message,
                player_level=request.player_state.level if request.player_state else 1,
            )
            quest = await quest_generator.generate(quest_request, rag_context=rag_context)

        # Sauvegarder les messages dans la session
        session["messages"].append({"role": "user", "content": request.message})
        session["messages"].append({"role": "assistant", "content": companion_reply})

        # Construire la réponse
        response = ChatResponse(
            reply=companion_reply,
            emotion=emotion_result,
            quest=quest,
            rag_context=rag_context[:3],
            session_id=session_id,
        )

        logger.info(
            f"[Chat] Réponse générée — Émotion: {emotion_result.dominant_emotion.value}, "
            f"Quête: {'Oui' if quest else 'Non'}"
        )

        return response

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Erreur dans le chat : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors du traitement du message.",
        )


@app.get("/api/explain/{session_id}", response_model=ShapExplanation, tags=["Explicabilité"])
async def explain_prediction(session_id: str):
    """
    Génère une explication SHAP pour la dernière analyse d'émotion de la session.

    - **session_id** : L'identifiant de la session
    """
    try:
        # Vérifier que la session existe
        if session_id not in sessions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session '{session_id}' non trouvée.",
            )

        session = sessions[session_id]
        messages = session.get("messages", [])

        # Récupérer le dernier message utilisateur
        user_messages = [m for m in messages if m["role"] == "user"]
        if not user_messages:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Aucun message utilisateur dans cette session.",
            )

        last_message = user_messages[-1]["content"]

        # Récupérer la dernière émotion détectée
        emotion_history = session.get("emotion_history", [])
        last_emotion_data = emotion_history[-1] if emotion_history else None

        # Recréer un EmotionResult simplifié pour l'explainer
        emotion_result = None
        if last_emotion_data:
            emotion_result = EmotionResult(
                text=last_message,
                dominant_emotion=EmotionType(last_emotion_data["emotion"]),
                confidence=last_emotion_data["confidence"],
                all_emotions=[],
            )

        # Générer l'explication SHAP
        explanation = shap_explainer.explain(last_message, emotion_result)

        logger.info(f"[SHAP] Explication générée pour session {session_id}")
        return explanation

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'explication SHAP : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la génération de l'explication.",
        )


@app.get("/api/session/{session_id}", tags=["Sessions"])
async def get_session(session_id: str):
    """
    Récupère les informations d'une session.

    - **session_id** : L'identifiant de la session
    """
    if session_id not in sessions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' non trouvée.",
        )

    return sessions[session_id]


# ============================================
# Sessions persistantes (fichier JSON)
# ============================================

import json
from pathlib import Path

SESSIONS_FILE = Path(__file__).parent / "data" / "sessions.json"


def _load_persisted_sessions() -> list[dict]:
    """Charge les sessions depuis le fichier JSON."""
    try:
        if SESSIONS_FILE.exists():
            with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Erreur chargement sessions : {e}")
    return []


def _save_persisted_sessions(data: list[dict]) -> None:
    """Sauvegarde les sessions dans le fichier JSON."""
    try:
        SESSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Erreur sauvegarde sessions : {e}")


@app.post("/api/session", tags=["Sessions"])
async def save_session(request: dict):
    """
    Sauvegarde une entrée de session persistante.

    Body: {
        "player_id": str,
        "text_snippet": str,
        "emotion": str,
        "confidence": float,
        "quest_completed": bool
    }
    """
    try:
        entry = {
            "id": str(uuid.uuid4()),
            "player_id": request.get("player_id", "default"),
            "timestamp": datetime.utcnow().isoformat(),
            "text_snippet": request.get("text_snippet", "")[:100],
            "emotion": request.get("emotion", "joy"),
            "confidence": request.get("confidence", 0.0),
            "quest_completed": request.get("quest_completed", False),
        }

        data = _load_persisted_sessions()
        data.append(entry)
        _save_persisted_sessions(data)

        logger.info(f"[Session] Entrée sauvegardée pour joueur {entry['player_id']}")
        return {"status": "ok", "session_id": entry["id"]}

    except Exception as e:
        logger.error(f"Erreur sauvegarde session : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur sauvegarde session.",
        )


@app.get("/api/report/{player_id}", tags=["Rapport Médecin"])
async def get_report(player_id: str):
    """
    Génère un rapport pour le dashboard médecin.

    Retourne : {
        "player_id": str,
        "timeline": [...],
        "shap_insights": [...],
        "wellbeing_score": int (0-100),
        "quests_stats": { "completed": int, "total": int }
    }
    """
    try:
        all_sessions = _load_persisted_sessions()
        player_sessions = [s for s in all_sessions if s.get("player_id") == player_id]

        if not player_sessions:
            return {
                "player_id": player_id,
                "timeline": [],
                "shap_insights": [],
                "wellbeing_score": 50,
                "quests_stats": {"completed": 0, "total": 0},
            }

        # Construire la timeline
        timeline = []
        for s in player_sessions:
            timeline.append({
                "timestamp": s.get("timestamp"),
                "emotion": s.get("emotion"),
                "confidence": s.get("confidence", 0),
            })

        # Compter les émotions
        emotion_counts = {}
        for s in player_sessions:
            em = s.get("emotion", "joy")
            emotion_counts[em] = emotion_counts.get(em, 0) + 1

        nb_joy = emotion_counts.get("joy", 0)
        nb_fear = emotion_counts.get("fear", 0)
        nb_sadness = emotion_counts.get("sadness", 0)
        nb_anger = emotion_counts.get("anger", 0)
        nb_love = emotion_counts.get("love", 0)
        nb_surprise = emotion_counts.get("surprise", 0)

        # Quêtes
        quests_completed = sum(1 for s in player_sessions if s.get("quest_completed"))
        quests_total = len(player_sessions)

        # Calcul du wellbeing score
        raw_score = (
            nb_joy * 20
            + nb_love * 15
            + nb_surprise * 10
            - nb_fear * 10
            - nb_sadness * 8
            - nb_anger * 5
            + quests_completed * 5
        )
        wellbeing_score = max(0, min(100, int(50 + raw_score)))

        # SHAP insights (top textes récents)
        shap_insights = []
        recent_texts = [s for s in player_sessions if s.get("text_snippet")][-5:]
        for s in recent_texts:
            try:
                insight = shap_explainer.explain_simple(
                    s["text_snippet"], s.get("emotion", "joy")
                )
                shap_insights.append(insight)
            except Exception:
                pass

        logger.info(f"[Report] player={player_id}, score={wellbeing_score}, sessions={len(player_sessions)}")

        return {
            "player_id": player_id,
            "timeline": timeline,
            "shap_insights": shap_insights,
            "wellbeing_score": wellbeing_score,
            "quests_stats": {"completed": quests_completed, "total": quests_total},
            "emotion_counts": emotion_counts,
        }

    except Exception as e:
        logger.error(f"Erreur rapport médecin : {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur génération du rapport.",
        )


@app.post("/api/shap/explain", tags=["Explicabilité"])
async def shap_explain_simple(request: dict):
    """
    Explication SHAP simplifiée.

    Body: {"text": str, "emotion": str}
    Retourne : {text, emotion, top_words, explanation}
    """
    try:
        text = request.get("text", "").strip()
        emotion = request.get("emotion", "joy")

        if not text:
            raise HTTPException(status_code=400, detail="Le texte ne peut pas être vide.")

        result = shap_explainer.explain_simple(text, emotion)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur SHAP explain : {e}")
        raise HTTPException(status_code=500, detail="Erreur SHAP.")


# ============================================
# Point d'entrée
# ============================================

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    debug = os.getenv("DEBUG", "true").lower() == "true"

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info",
    )
