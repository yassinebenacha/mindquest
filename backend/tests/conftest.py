"""
MindQuest — configuration pytest.

Les tests tournent sans GPU, sans clé Gemini, sans Qdrant et sans télécharger
le modèle DistilBERT : le classifieur est remplacé par un petit stub à mots-clés
et chaque service utilise son mode de secours (fallback). Les sessions
persistantes sont écrites dans un dossier temporaire, jamais dans
backend/data/sessions.json.
"""

import os
import sys

import pytest

# Forcer les modes de secours AVANT d'importer le backend : load_dotenv()
# n'écrase pas une variable déjà définie, donc un .env local n'est jamais lu ici.
os.environ["GEMINI_API_KEY"] = ""

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

import main  # noqa: E402
from emotion_detector import emotion_detector  # noqa: E402
from rag_engine import rag_engine  # noqa: E402
from shap_explainer import shap_explainer  # noqa: E402

EMOTIONS = ["sadness", "joy", "love", "anger", "fear", "surprise"]

KEYWORDS = {
    "fear": ["anxious", "stress", "afraid", "anxieux", "peur"],
    "joy": ["happy", "excited", "heureux", "joie"],
    "sadness": ["sad", "lonely", "triste", "seul"],
    "anger": ["angry", "colère", "colere"],
    "love": ["love", "amour"],
    "surprise": ["wow", "surpris"],
}


def fake_emotion_pipeline(text):
    """Imite la sortie du pipeline HuggingFace : [[{label, score}, ...]]."""
    lowered = text.lower()
    scores = {emotion: 0.02 for emotion in EMOTIONS}
    scores["joy"] = 0.10  # émotion par défaut si aucun mot-clé
    for emotion in EMOTIONS:
        if any(word in lowered for word in KEYWORDS[emotion]):
            scores[emotion] = 0.90
            break
    return [[{"label": label, "score": score} for label, score in scores.items()]]


def _no_vectorstore():
    return False


def _no_shap_model(*args, **kwargs):
    raise RuntimeError("modèle SHAP désactivé pendant les tests")


@pytest.fixture(autouse=True)
def offline_backend(monkeypatch, tmp_path):
    """Isole chaque test : pas de réseau, pas de modèle, pas d'état partagé."""
    monkeypatch.setattr(emotion_detector, "_pipeline", fake_emotion_pipeline)
    monkeypatch.setattr(rag_engine, "_init_vectorstore", _no_vectorstore)
    monkeypatch.setattr(rag_engine, "_vectorstore", None)
    monkeypatch.setattr(shap_explainer, "_explain_with_shap", _no_shap_model)
    monkeypatch.setattr(main, "SESSIONS_FILE", tmp_path / "sessions.json")
    main.sessions.clear()
    main._quest_cache.clear()
    yield
    main.sessions.clear()
    main._quest_cache.clear()
