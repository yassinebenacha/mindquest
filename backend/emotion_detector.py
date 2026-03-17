"""
MindQuest — Détecteur d'Émotions
Utilise le modèle DistilBERT fine-tuné pour détecter 6 émotions
dans le texte du joueur : joie, tristesse, colère, peur, amour, surprise.
"""

import os
import logging
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv

from models.schemas import EmotionResult, EmotionScore, EmotionType

# Charger les variables d'environnement
load_dotenv()

# Configuration du logger
logger = logging.getLogger(__name__)

# Nom du modèle HuggingFace
MODEL_NAME = os.getenv("EMOTION_MODEL", "bhadresh-savani/distilbert-base-uncased-emotion")

# Mapping émotions EN → FR avec emojis
EMOTION_MAP_FR = {
    "sadness":  {"label_fr": "Tristesse", "emoji": "😢"},
    "joy":      {"label_fr": "Joie",      "emoji": "😊"},
    "love":     {"label_fr": "Amour",     "emoji": "🥰"},
    "anger":    {"label_fr": "Colère",    "emoji": "😠"},
    "fear":     {"label_fr": "Anxiété",   "emoji": "😰"},
    "surprise": {"label_fr": "Surprise",  "emoji": "😮"},
}


class EmotionDetector:
    """
    Détecteur d'émotions basé sur DistilBERT.
    Utilise une initialisation paresseuse (lazy loading) pour éviter
    de charger le modèle au démarrage si non nécessaire.
    """

    def __init__(self) -> None:
        """Initialise le détecteur sans charger le modèle immédiatement."""
        self._pipeline = None
        self._model_name = MODEL_NAME
        logger.info(f"EmotionDetector initialisé (modèle: {self._model_name})")

    def _load_model(self) -> None:
        """
        Charge le pipeline de classification de texte HuggingFace.
        Cette méthode est appelée automatiquement lors de la première détection.
        """
        try:
            from transformers import pipeline

            logger.info(f"Chargement du modèle {self._model_name}...")
            self._pipeline = pipeline(
                "text-classification",
                model=self._model_name,
                return_all_scores=True,
                top_k=None,
            )
            logger.info("Modèle chargé avec succès !")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle : {e}")
            raise RuntimeError(f"Impossible de charger le modèle d'émotions : {e}")

    @property
    def is_loaded(self) -> bool:
        """Vérifie si le modèle est chargé en mémoire."""
        return self._pipeline is not None

    def detect(self, text: str) -> EmotionResult:
        """
        Analyse le texte et retourne les scores d'émotion.

        Args:
            text: Le texte à analyser (message du joueur).

        Returns:
            EmotionResult avec l'émotion dominante et tous les scores.

        Raises:
            ValueError: Si le texte est vide.
            RuntimeError: Si le modèle ne peut pas être chargé.
        """
        # Validation de l'entrée
        if not text or not text.strip():
            raise ValueError("Le texte à analyser ne peut pas être vide.")

        # Chargement paresseux du modèle
        if not self.is_loaded:
            self._load_model()

        try:
            # Tronquer le texte si trop long (limite du modèle : 512 tokens)
            truncated_text = text[:512]

            # Exécuter la prédiction
            predictions = self._pipeline(truncated_text)

            # Le pipeline retourne une liste de listes de dicts
            # Format : [[{'label': 'joy', 'score': 0.98}, ...]]
            scores = predictions[0] if predictions else []

            # Convertir en objets EmotionScore
            emotion_scores = []
            for pred in scores:
                try:
                    emotion_type = EmotionType(pred["label"].lower())
                    emotion_scores.append(
                        EmotionScore(
                            emotion=emotion_type,
                            score=round(pred["score"], 4),
                        )
                    )
                except ValueError:
                    # Ignorer les labels inconnus
                    logger.warning(f"Label d'émotion inconnu : {pred['label']}")
                    continue

            # Trier par score décroissant
            emotion_scores.sort(key=lambda x: x.score, reverse=True)

            # Déterminer l'émotion dominante
            if emotion_scores:
                dominant = emotion_scores[0]
            else:
                # Fallback si aucune émotion détectée
                dominant = EmotionScore(emotion=EmotionType.JOY, score=0.0)
                emotion_scores = [dominant]

            # Construire le résultat
            result = EmotionResult(
                text=truncated_text,
                dominant_emotion=dominant.emotion,
                confidence=dominant.score,
                all_emotions=emotion_scores,
                timestamp=datetime.utcnow(),
            )

            logger.info(
                f"Émotion détectée : {result.dominant_emotion.value} "
                f"(confiance: {result.confidence:.2%})"
            )

            return result

        except Exception as e:
            logger.error(f"Erreur lors de la détection d'émotion : {e}")
            raise RuntimeError(f"Échec de la détection d'émotion : {e}")

    def detect_simple(self, text: str) -> dict:
        """
        Analyse simplifiée — retourne un dict plat avec l'émotion,
        sa traduction FR, l'emoji et tous les scores.

        Args:
            text: Le texte à analyser.

        Returns:
            dict avec : emotion, emotion_fr, emoji, confidence, all_scores
        """
        result = self.detect(text)

        # Récupérer le mapping FR pour l'émotion dominante
        fr_info = EMOTION_MAP_FR.get(
            result.dominant_emotion.value,
            {"label_fr": "Inconnu", "emoji": "❓"},
        )

        # Construire le dict all_scores {nom_en: score}
        all_scores = {
            e.emotion.value: round(e.score, 4)
            for e in result.all_emotions
        }

        return {
            "emotion": result.dominant_emotion.value,
            "emotion_fr": fr_info["label_fr"],
            "emoji": fr_info["emoji"],
            "confidence": round(result.confidence, 4),
            "all_scores": all_scores,
        }

    def get_emotion_summary(self, result: EmotionResult) -> str:
        """
        Génère un résumé textuel de l'analyse d'émotion.

        Args:
            result: Le résultat de l'analyse d'émotion.

        Returns:
            Résumé en français de l'émotion détectée.
        """
        # Mapping des émotions vers des descriptions en français
        emotion_descriptions = {
            EmotionType.JOY: "de la joie 😊",
            EmotionType.SADNESS: "de la tristesse 😢",
            EmotionType.ANGER: "de la colère 😠",
            EmotionType.FEAR: "de la peur 😰",
            EmotionType.LOVE: "de l'amour ❤️",
            EmotionType.SURPRISE: "de la surprise 😮",
        }

        description = emotion_descriptions.get(
            result.dominant_emotion, "une émotion indéterminée"
        )

        return (
            f"Je détecte principalement {description} dans ton message "
            f"(confiance : {result.confidence:.0%})."
        )


# Instance globale (singleton) du détecteur
emotion_detector = EmotionDetector()
