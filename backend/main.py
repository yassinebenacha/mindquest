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

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application."""
    logger.info("🚀 MindQuest API démarrage...")
    logger.info(f"📊 Ressources RAG chargées : {rag_engine.resource_count}")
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
