"""
MindQuest — Schémas Pydantic
Définit tous les modèles de données utilisés par l'API.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


# ============================================
# Énumérations
# ============================================

class EmotionType(str, Enum):
    """Les 6 émotions détectées par le modèle DistilBERT."""
    SADNESS = "sadness"
    JOY = "joy"
    LOVE = "love"
    ANGER = "anger"
    FEAR = "fear"
    SURPRISE = "surprise"


class QuestDifficulty(str, Enum):
    """Niveaux de difficulté des quêtes thérapeutiques."""
    FACILE = "facile"
    MOYEN = "moyen"
    DIFFICILE = "difficile"


class QuestCategory(str, Enum):
    """Catégories de quêtes thérapeutiques."""
    RESPIRATION = "respiration"
    MEDITATION = "méditation"
    JOURNAL = "journal"
    MOUVEMENT = "mouvement"
    SOCIAL = "social"
    CREATIVITE = "créativité"
    GRATITUDE = "gratitude"
    DEFI_COGNITIF = "défi_cognitif"


# ============================================
# Modèles — Émotions
# ============================================

class EmotionScore(BaseModel):
    """Score individuel pour une émotion."""
    emotion: EmotionType = Field(..., description="Type d'émotion détectée")
    score: float = Field(..., ge=0.0, le=1.0, description="Score de confiance (0-1)")


class EmotionResult(BaseModel):
    """Résultat complet de l'analyse d'émotions."""
    text: str = Field(..., description="Texte analysé")
    dominant_emotion: EmotionType = Field(..., description="Émotion dominante")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance de l'émotion dominante")
    all_emotions: list[EmotionScore] = Field(..., description="Scores de toutes les émotions")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Horodatage de l'analyse")


# ============================================
# Modèles — Quêtes
# ============================================

class QuestStep(BaseModel):
    """Étape individuelle d'une quête thérapeutique."""
    order: int = Field(..., ge=1, description="Numéro de l'étape")
    title: str = Field(..., description="Titre de l'étape")
    description: str = Field(..., description="Description détaillée de l'étape")
    duration_minutes: int = Field(default=5, ge=1, description="Durée estimée en minutes")


class Quest(BaseModel):
    """Quête thérapeutique générée par Gemini."""
    id: str = Field(..., description="Identifiant unique de la quête")
    title: str = Field(..., description="Titre de la quête")
    description: str = Field(..., description="Description narrative de la quête")
    category: QuestCategory = Field(..., description="Catégorie thérapeutique")
    difficulty: QuestDifficulty = Field(..., description="Niveau de difficulté")
    xp_reward: int = Field(default=50, ge=10, description="Points d'expérience gagnés")
    target_emotion: EmotionType = Field(..., description="Émotion ciblée par la quête")
    steps: list[QuestStep] = Field(..., description="Étapes de la quête")
    therapeutic_goal: str = Field(..., description="Objectif thérapeutique visé")
    estimated_duration: int = Field(default=15, ge=5, description="Durée totale estimée en minutes")


class QuestStepV2(BaseModel):
    """Étape de quête (format v2: step_num + instruction + duration_seconds)."""
    step_num: int = Field(..., ge=1, description="Numéro de l'étape")
    instruction: str = Field(..., description="Instruction détaillée")
    duration_seconds: int = Field(default=60, ge=10, description="Durée en secondes")


class QuestReward(BaseModel):
    """Récompense d'une quête terminée."""
    xp: int = Field(default=50, ge=10, description="Points XP gagnés")
    badge: str = Field(default="", description="Badge débloqué")
    message: str = Field(default="", description="Message de félicitation")


class QuestV2(BaseModel):
    """Quête thérapeutique v2 (format étape 4)."""
    id: str = Field(..., description="Identifiant unique")
    title: str = Field(..., description="Titre de la quête")
    description: str = Field(..., description="Description narrative")
    emotion_target: str = Field(..., description="Émotion ciblée")
    steps: list[QuestStepV2] = Field(..., description="Étapes de la quête")
    reward: QuestReward = Field(..., description="Récompense")
    difficulty: int = Field(default=3, ge=1, le=5, description="Difficulté (1-5)")


# ============================================
# Modèles — Chat
# ============================================

class ChatMessage(BaseModel):
    """Message individuel dans la conversation."""
    role: str = Field(..., pattern="^(user|assistant|system)$", description="Rôle de l'émetteur")
    content: str = Field(..., description="Contenu du message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Horodatage")


class ChatRequest(BaseModel):
    """Requête de chat envoyée par le frontend."""
    message: str = Field(..., min_length=1, description="Message du joueur")
    session_id: Optional[str] = Field(default=None, description="ID de session pour le suivi")
    player_state: Optional["PlayerState"] = Field(default=None, description="État actuel du joueur")


class ChatResponse(BaseModel):
    """Réponse du chat avec analyse et quête."""
    reply: str = Field(..., description="Réponse du compagnon IA")
    emotion: EmotionResult = Field(..., description="Analyse d'émotion du message")
    quest: Optional[Quest] = Field(default=None, description="Quête proposée (si applicable)")
    rag_context: list[str] = Field(default_factory=list, description="Contexte RAG utilisé")
    session_id: str = Field(..., description="ID de session")


# ============================================
# Modèles — SHAP (Explicabilité)
# ============================================

class ShapTokenContribution(BaseModel):
    """Contribution d'un token à la prédiction d'émotion."""
    token: str = Field(..., description="Token (mot ou sous-mot)")
    contribution: float = Field(..., description="Valeur SHAP (positive = renforce, négative = affaiblit)")
    emotion: EmotionType = Field(..., description="Émotion associée")


class ShapExplanation(BaseModel):
    """Explication SHAP complète pour une prédiction."""
    text: str = Field(..., description="Texte original analysé")
    predicted_emotion: EmotionType = Field(..., description="Émotion prédite")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Score de confiance")
    token_contributions: list[ShapTokenContribution] = Field(
        ..., description="Contributions de chaque token"
    )
    base_value: float = Field(..., description="Valeur de base SHAP")
    explanation_text: str = Field(..., description="Explication en langage naturel")


# ============================================
# Modèles — État du joueur
# ============================================

class PlayerState(BaseModel):
    """État actuel du joueur dans le RPG."""
    player_name: str = Field(default="Aventurier", description="Nom du joueur")
    level: int = Field(default=1, ge=1, description="Niveau actuel")
    xp: int = Field(default=0, ge=0, description="Points d'expérience")
    completed_quests: int = Field(default=0, ge=0, description="Nombre de quêtes complétées")
    emotion_history: list[EmotionResult] = Field(
        default_factory=list, description="Historique des émotions détectées"
    )
    current_quest: Optional[Quest] = Field(default=None, description="Quête en cours")
    mood_streak: int = Field(default=0, ge=0, description="Jours consécutifs de suivi")


# ============================================
# Modèles — Requêtes API
# ============================================

class AnalyzeRequest(BaseModel):
    """Requête d'analyse d'émotion."""
    text: str = Field(..., min_length=1, description="Texte à analyser")


class QuestRequest(BaseModel):
    """Requête de génération de quête."""
    emotion: EmotionType = Field(..., description="Émotion détectée")
    context: Optional[str] = Field(default=None, description="Contexte additionnel")
    difficulty: QuestDifficulty = Field(default=QuestDifficulty.MOYEN, description="Difficulté souhaitée")
    player_level: int = Field(default=1, ge=1, description="Niveau du joueur")


class HealthResponse(BaseModel):
    """Réponse du health check."""
    status: str = Field(default="ok", description="Statut du service")
    version: str = Field(default="1.0.0", description="Version de l'API")
    services: dict[str, bool] = Field(
        default_factory=dict, description="État des services dépendants"
    )
