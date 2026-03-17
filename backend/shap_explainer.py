"""
MindQuest — Explicabilité SHAP
Fournit des explications sur les prédictions d'émotion via SHAP (SHapley Additive exPlanations).
Permet au joueur de comprendre POURQUOI une émotion a été détectée.
"""

import logging
from typing import Optional

from models.schemas import (
    ShapExplanation,
    ShapTokenContribution,
    EmotionResult,
    EmotionType,
)

# Configuration du logger
logger = logging.getLogger(__name__)


class ShapExplainer:
    """
    Explique les prédictions du modèle d'émotions en utilisant SHAP.
    Identifie quels mots/tokens ont le plus influencé la prédiction.
    """

    def __init__(self) -> None:
        """Initialise l'explainer SHAP (chargement paresseux)."""
        self._explainer = None
        self._tokenizer = None
        self._model = None
        logger.info("ShapExplainer initialisé")

    def _load_explainer(self) -> None:
        """
        Charge le modèle et crée l'explainer SHAP.
        Utilise shap.Explainer avec le pipeline de classification.
        """
        try:
            import shap
            from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
            import os

            model_name = os.getenv("EMOTION_MODEL", "bhadresh-savani/distilbert-base-uncased-emotion")

            logger.info(f"Chargement du modèle pour SHAP : {model_name}...")

            # Charger le tokenizer et le modèle
            self._tokenizer = AutoTokenizer.from_pretrained(model_name)
            self._model = AutoModelForSequenceClassification.from_pretrained(model_name)

            # Créer le pipeline de classification
            classifier = pipeline(
                "text-classification",
                model=self._model,
                tokenizer=self._tokenizer,
                return_all_scores=True,
                top_k=None,
            )

            # Créer l'explainer SHAP
            self._explainer = shap.Explainer(classifier)
            logger.info("Explainer SHAP chargé avec succès !")

        except Exception as e:
            logger.error(f"Erreur lors du chargement de l'explainer SHAP : {e}")
            raise RuntimeError(f"Impossible de charger l'explainer SHAP : {e}")

    @property
    def is_loaded(self) -> bool:
        """Vérifie si l'explainer est chargé."""
        return self._explainer is not None

    def explain(self, text: str, emotion_result: Optional[EmotionResult] = None) -> ShapExplanation:
        """
        Génère une explication SHAP pour un texte donné.

        Args:
            text: Le texte à expliquer.
            emotion_result: Le résultat d'émotion associé (optionnel).

        Returns:
            ShapExplanation avec les contributions de chaque token.
        """
        if not text or not text.strip():
            raise ValueError("Le texte à expliquer ne peut pas être vide.")

        try:
            # Tenter l'explication SHAP avec le modèle réel
            return self._explain_with_shap(text, emotion_result)
        except Exception as e:
            logger.warning(f"Explication SHAP échouée, utilisation du fallback : {e}")
            return self._explain_fallback(text, emotion_result)

    def _explain_with_shap(self, text: str, emotion_result: Optional[EmotionResult] = None) -> ShapExplanation:
        """
        Explication réelle via SHAP.

        Args:
            text: Le texte à expliquer.
            emotion_result: Résultat d'émotion associé.

        Returns:
            ShapExplanation avec les valeurs SHAP réelles.
        """
        # Charger l'explainer si nécessaire
        if not self.is_loaded:
            self._load_explainer()

        # Tronquer le texte
        truncated_text = text[:256]

        # Calculer les valeurs SHAP
        logger.info(f"Calcul des valeurs SHAP pour : '{truncated_text[:50]}...'")
        shap_values = self._explainer([truncated_text])

        # Déterminer l'émotion prédite
        if emotion_result:
            predicted_emotion = emotion_result.dominant_emotion
            confidence = emotion_result.confidence
        else:
            predicted_emotion = EmotionType.JOY
            confidence = 0.5

        # Mapping des labels du modèle aux indices
        label_map = {
            "sadness": 0, "joy": 1, "love": 2,
            "anger": 3, "fear": 4, "surprise": 5,
        }

        emotion_idx = label_map.get(predicted_emotion.value, 1)

        # Extraire les contributions des tokens
        token_contributions = []
        try:
            # Récupérer les données SHAP
            values = shap_values.values[0]  # Premier (et seul) exemple
            data = shap_values.data[0]  # Tokens

            if len(values.shape) > 1:
                # Multi-classe : prendre la colonne de l'émotion prédite
                emotion_values = values[:, emotion_idx]
            else:
                emotion_values = values

            # Créer les contributions pour chaque token
            for i, (token, value) in enumerate(zip(data, emotion_values)):
                if token.strip():  # Ignorer les tokens vides
                    token_contributions.append(
                        ShapTokenContribution(
                            token=str(token),
                            contribution=round(float(value), 6),
                            emotion=predicted_emotion,
                        )
                    )

            # Trier par valeur absolue de contribution (les plus influents en premier)
            token_contributions.sort(key=lambda x: abs(x.contribution), reverse=True)

            # Garder les 15 tokens les plus influents
            token_contributions = token_contributions[:15]

            # Valeur de base
            base_value = float(shap_values.base_values[0])
            if isinstance(base_value, (list,)):
                base_value = float(base_value[emotion_idx])

        except Exception as e:
            logger.error(f"Erreur lors de l'extraction des valeurs SHAP : {e}")
            return self._explain_fallback(text, emotion_result)

        # Générer l'explication en langage naturel
        explanation_text = self._generate_explanation_text(
            predicted_emotion, confidence, token_contributions
        )

        return ShapExplanation(
            text=truncated_text,
            predicted_emotion=predicted_emotion,
            confidence=confidence,
            token_contributions=token_contributions,
            base_value=round(base_value, 6),
            explanation_text=explanation_text,
        )

    def _explain_fallback(self, text: str, emotion_result: Optional[EmotionResult] = None) -> ShapExplanation:
        """
        Explication de secours basée sur une analyse lexicale simple.
        Utilisée quand SHAP n'est pas disponible.

        Args:
            text: Le texte à analyser.
            emotion_result: Résultat d'émotion associé.

        Returns:
            ShapExplanation basée sur des heuristiques.
        """
        # Dictionnaire de mots-clés émotionnels avec leur poids
        emotion_keywords = {
            EmotionType.SADNESS: {
                "triste": 0.8, "sad": 0.8, "pleure": 0.7, "crying": 0.7,
                "seul": 0.6, "alone": 0.6, "déprimé": 0.9, "depressed": 0.9,
                "malheureux": 0.7, "unhappy": 0.7, "douleur": 0.6, "pain": 0.6,
                "perdu": 0.5, "lost": 0.5, "vide": 0.6, "empty": 0.6,
            },
            EmotionType.JOY: {
                "heureux": 0.8, "happy": 0.8, "joie": 0.9, "joy": 0.9,
                "content": 0.7, "rire": 0.6, "laugh": 0.6, "bien": 0.5,
                "super": 0.6, "great": 0.6, "génial": 0.7, "amazing": 0.7,
                "love": 0.5, "aime": 0.5,
            },
            EmotionType.ANGER: {
                "colère": 0.9, "angry": 0.9, "furieux": 0.8, "furious": 0.8,
                "énervé": 0.7, "agacé": 0.6, "irrité": 0.6, "hate": 0.7,
                "déteste": 0.7, "injuste": 0.6, "unfair": 0.6,
            },
            EmotionType.FEAR: {
                "peur": 0.9, "fear": 0.9, "anxieux": 0.8, "anxious": 0.8,
                "angoisse": 0.8, "effrayé": 0.7, "scared": 0.7, "panique": 0.8,
                "stress": 0.6, "worried": 0.6, "inquiet": 0.6,
            },
            EmotionType.LOVE: {
                "amour": 0.9, "love": 0.9, "aime": 0.8, "coeur": 0.6,
                "tendresse": 0.7, "affection": 0.7, "cher": 0.5,
            },
            EmotionType.SURPRISE: {
                "surprise": 0.9, "surprised": 0.9, "choqué": 0.7, "shocked": 0.7,
                "inattendu": 0.6, "unexpected": 0.6, "wow": 0.8, "incroyable": 0.6,
            },
        }

        predicted_emotion = emotion_result.dominant_emotion if emotion_result else EmotionType.JOY
        confidence = emotion_result.confidence if emotion_result else 0.5

        # Analyser les tokens du texte
        tokens = text.lower().split()
        token_contributions = []

        for token in tokens:
            # Chercher dans les mots-clés de l'émotion prédite
            keywords = emotion_keywords.get(predicted_emotion, {})
            weight = keywords.get(token, 0.0)

            # Si pas trouvé dans l'émotion prédite, chercher dans les autres
            if weight == 0.0:
                for emotion, kw_dict in emotion_keywords.items():
                    if token in kw_dict:
                        # Contribution négative si le mot renforce une autre émotion
                        weight = -kw_dict[token] * 0.3 if emotion != predicted_emotion else kw_dict[token]
                        break

            if weight != 0.0:
                token_contributions.append(
                    ShapTokenContribution(
                        token=token,
                        contribution=round(weight, 4),
                        emotion=predicted_emotion,
                    )
                )

        # Trier par contribution absolue
        token_contributions.sort(key=lambda x: abs(x.contribution), reverse=True)
        token_contributions = token_contributions[:10]

        # Générer l'explication
        explanation_text = self._generate_explanation_text(
            predicted_emotion, confidence, token_contributions
        )

        return ShapExplanation(
            text=text,
            predicted_emotion=predicted_emotion,
            confidence=confidence,
            token_contributions=token_contributions,
            base_value=0.0,
            explanation_text=explanation_text,
        )

    def _generate_explanation_text(
        self,
        emotion: EmotionType,
        confidence: float,
        contributions: list[ShapTokenContribution],
    ) -> str:
        """
        Génère une explication en langage naturel.

        Args:
            emotion: L'émotion prédite.
            confidence: Le score de confiance.
            contributions: Les contributions des tokens.

        Returns:
            Texte d'explication en français.
        """
        # Descriptions des émotions en français
        emotion_names = {
            EmotionType.JOY: "la joie",
            EmotionType.SADNESS: "la tristesse",
            EmotionType.ANGER: "la colère",
            EmotionType.FEAR: "la peur",
            EmotionType.LOVE: "l'amour",
            EmotionType.SURPRISE: "la surprise",
        }

        emotion_name = emotion_names.get(emotion, "cette émotion")

        # Tokens les plus influents (positifs)
        positive_tokens = [t for t in contributions if t.contribution > 0][:3]
        negative_tokens = [t for t in contributions if t.contribution < 0][:2]

        explanation_parts = [
            f"🔍 L'analyse détecte {emotion_name} avec {confidence:.0%} de confiance."
        ]

        if positive_tokens:
            words = ", ".join(f'"{t.token}"' for t in positive_tokens)
            explanation_parts.append(
                f"Les mots {words} ont le plus contribué à cette détection."
            )

        if negative_tokens:
            words = ", ".join(f'"{t.token}"' for t in negative_tokens)
            explanation_parts.append(
                f"En revanche, {words} suggèrent une nuance différente."
            )

        explanation_parts.append(
            "Cette explication t'aide à comprendre comment l'IA interprète tes mots. "
            "N'oublie pas : seul toi sais vraiment ce que tu ressens ! 💬"
        )

        return " ".join(explanation_parts)

    def explain_simple(self, text: str, emotion: str) -> dict:
        """
        Explication simplifiée : retourne les top 5 mots influents.

        Args:
            text: Le texte à expliquer.
            emotion: L'émotion détectée (str, ex: "fear").

        Returns:
            dict: {
                "text": str,
                "emotion": str,
                "top_words": [{"word": str, "weight": float, "direction": "positive"|"negative"}],
                "explanation": str
            }
        """
        try:
            emotion_type = EmotionType(emotion)
        except ValueError:
            emotion_type = EmotionType.JOY

        # Créer un EmotionResult minimal
        emotion_result = EmotionResult(
            text=text,
            dominant_emotion=emotion_type,
            confidence=0.8,
            all_emotions=[],
        )

        # Utiliser la méthode explain existante
        shap_result = self.explain(text, emotion_result)

        # Extraire les top 5 mots
        top_words = []
        for tc in shap_result.token_contributions[:5]:
            top_words.append({
                "word": tc.token,
                "weight": round(abs(tc.contribution), 4),
                "direction": "positive" if tc.contribution > 0 else "negative",
            })

        return {
            "text": text,
            "emotion": emotion,
            "top_words": top_words,
            "explanation": shap_result.explanation_text,
        }


# Instance globale (singleton)
shap_explainer = ShapExplainer()
