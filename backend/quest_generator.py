"""
MindQuest — Générateur de Quêtes Thérapeutiques
Utilise l'API Gemini (Google AI) pour créer des quêtes RPG personnalisées
basées sur l'état émotionnel du joueur.
"""

import os
import json
import uuid
import logging
from typing import Optional

from dotenv import load_dotenv

from models.schemas import (
    Quest,
    QuestStep,
    QuestCategory,
    QuestDifficulty,
    EmotionType,
    QuestRequest,
)

# Charger les variables d'environnement
load_dotenv()

# Configuration du logger
logger = logging.getLogger(__name__)

# Clé API Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")


class QuestGenerator:
    """
    Générateur de quêtes thérapeutiques utilisant Gemini.
    Crée des quêtes RPG adaptées à l'émotion détectée chez le joueur.
    """

    def __init__(self) -> None:
        """Initialise le générateur avec le client Gemini."""
        self._model = None
        self._api_key = GEMINI_API_KEY
        logger.info("QuestGenerator initialisé")

    def _init_gemini(self) -> None:
        """Initialise le client Gemini avec la clé API."""
        try:
            import google.generativeai as genai

            if not self._api_key:
                raise ValueError("GEMINI_API_KEY non définie dans les variables d'environnement.")

            genai.configure(api_key=self._api_key)
            self._model = genai.GenerativeModel("gemini-pro")
            logger.info("Client Gemini initialisé avec succès")
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de Gemini : {e}")
            raise RuntimeError(f"Impossible d'initialiser Gemini : {e}")

    def _build_prompt(self, request: QuestRequest, rag_context: Optional[list[str]] = None) -> str:
        """
        Construit le prompt pour Gemini afin de générer une quête thérapeutique.

        Args:
            request: Les paramètres de la quête demandée.
            rag_context: Contexte thérapeutique récupéré par le RAG.

        Returns:
            Le prompt formaté pour Gemini.
        """
        # Mapping des émotions vers des stratégies thérapeutiques
        emotion_strategies = {
            EmotionType.SADNESS: "techniques de restructuration cognitive, activités plaisantes, connexion sociale",
            EmotionType.ANGER: "exercices de respiration, techniques de désamorçage, expression créative",
            EmotionType.FEAR: "exposition graduelle, relaxation musculaire, ancrage sensoriel",
            EmotionType.JOY: "renforcement positif, gratitude, partage de bonheur",
            EmotionType.LOVE: "connexion sociale, expression émotionnelle, auto-compassion",
            EmotionType.SURPRISE: "exploration de la nouveauté, adaptation au changement, curiosité",
        }

        strategy = emotion_strategies.get(request.emotion, "bien-être général")

        # Contexte RAG si disponible
        rag_section = ""
        if rag_context:
            rag_text = "\n".join(f"- {ctx}" for ctx in rag_context[:3])
            rag_section = f"""
RESSOURCES THÉRAPEUTIQUES DISPONIBLES :
{rag_text}
Utilise ces ressources pour enrichir la quête.
"""

        prompt = f"""Tu es un game designer spécialisé en jeux thérapeutiques RPG.
Génère une quête thérapeutique RPG en JSON pour un joueur qui ressent : {request.emotion.value}.

CONTEXTE :
- Niveau du joueur : {request.player_level}
- Difficulté souhaitée : {request.difficulty.value}
- Contexte additionnel : {request.context or "Aucun contexte spécifique"}
- Stratégies recommandées : {strategy}
{rag_section}

CONTRAINTES :
- La quête doit être bienveillante et encourageante
- Les étapes doivent être réalisables dans la vie réelle
- Le ton doit être RPG (héroïque, aventurier) tout en restant thérapeutique
- 3 à 5 étapes maximum
- Les récompenses XP doivent être proportionnelles à la difficulté

RÉPONDS UNIQUEMENT EN JSON avec ce format exact :
{{
    "title": "Titre épique de la quête",
    "description": "Description narrative immersive",
    "category": "une parmi: respiration, méditation, journal, mouvement, social, créativité, gratitude, défi_cognitif",
    "difficulty": "{request.difficulty.value}",
    "xp_reward": nombre_entre_20_et_200,
    "therapeutic_goal": "Objectif thérapeutique clair",
    "estimated_duration": durée_en_minutes,
    "steps": [
        {{
            "order": 1,
            "title": "Titre de l'étape",
            "description": "Description détaillée de ce que le joueur doit faire",
            "duration_minutes": durée_en_minutes
        }}
    ]
}}
"""
        return prompt

    def _parse_quest_response(self, response_text: str, emotion: EmotionType) -> Quest:
        """
        Parse la réponse JSON de Gemini en objet Quest.

        Args:
            response_text: Texte brut de la réponse Gemini.
            emotion: L'émotion ciblée par la quête.

        Returns:
            Objet Quest validé.
        """
        try:
            # Nettoyer la réponse (enlever les balises markdown si présentes)
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            # Parser le JSON
            data = json.loads(cleaned)

            # Valider et convertir la catégorie
            try:
                category = QuestCategory(data.get("category", "journal"))
            except ValueError:
                category = QuestCategory.JOURNAL

            # Valider et convertir la difficulté
            try:
                difficulty = QuestDifficulty(data.get("difficulty", "moyen"))
            except ValueError:
                difficulty = QuestDifficulty.MOYEN

            # Construire les étapes
            steps = []
            for step_data in data.get("steps", []):
                steps.append(
                    QuestStep(
                        order=step_data.get("order", len(steps) + 1),
                        title=step_data.get("title", f"Étape {len(steps) + 1}"),
                        description=step_data.get("description", ""),
                        duration_minutes=step_data.get("duration_minutes", 5),
                    )
                )

            # Si pas d'étapes, en créer une par défaut
            if not steps:
                steps = [
                    QuestStep(
                        order=1,
                        title="Première étape",
                        description="Prends un moment pour observer tes sensations.",
                        duration_minutes=5,
                    )
                ]

            # Construire la quête
            quest = Quest(
                id=str(uuid.uuid4()),
                title=data.get("title", "Quête Mystérieuse"),
                description=data.get("description", "Une aventure t'attend..."),
                category=category,
                difficulty=difficulty,
                xp_reward=min(max(int(data.get("xp_reward", 50)), 10), 500),
                target_emotion=emotion,
                steps=steps,
                therapeutic_goal=data.get("therapeutic_goal", "Améliorer le bien-être émotionnel"),
                estimated_duration=max(int(data.get("estimated_duration", 15)), 5),
            )

            return quest

        except json.JSONDecodeError as e:
            logger.error(f"Erreur de parsing JSON de la réponse Gemini : {e}")
            # Retourner une quête par défaut en cas d'erreur
            return self._generate_fallback_quest(emotion)
        except Exception as e:
            logger.error(f"Erreur lors du parsing de la quête : {e}")
            return self._generate_fallback_quest(emotion)

    def _generate_fallback_quest(self, emotion: EmotionType) -> Quest:
        """
        Génère une quête par défaut si Gemini échoue.

        Args:
            emotion: L'émotion ciblée.

        Returns:
            Quête de secours prédéfinie.
        """
        # Quêtes de secours par émotion
        fallback_quests = {
            EmotionType.SADNESS: {
                "title": "🌧️ Le Sentier de la Lumière Intérieure",
                "description": "Même dans les moments sombres, une lumière brille en toi. Cette quête te guide vers elle.",
                "category": QuestCategory.JOURNAL,
                "steps": [
                    QuestStep(order=1, title="Le Miroir de Vérité", description="Écris 3 choses que tu as accomplies récemment, même les plus petites.", duration_minutes=5),
                    QuestStep(order=2, title="Le Souffle du Phoenix", description="Pratique 5 respirations profondes : inspire 4s, retiens 4s, expire 6s.", duration_minutes=3),
                    QuestStep(order=3, title="Le Message de l'Allié", description="Envoie un message bienveillant à quelqu'un que tu apprécies.", duration_minutes=5),
                ],
                "therapeutic_goal": "Activer des ressources positives et briser le cycle de rumination",
            },
            EmotionType.ANGER: {
                "title": "🔥 L'Épreuve du Dragon Intérieur",
                "description": "Le dragon de la colère rugit en toi. Apprends à le chevaucher plutôt qu'à le combattre.",
                "category": QuestCategory.RESPIRATION,
                "steps": [
                    QuestStep(order=1, title="L'Ancrage du Guerrier", description="Pose tes pieds au sol, sens leur contact. Nomme 5 choses que tu vois.", duration_minutes=3),
                    QuestStep(order=2, title="Le Souffle du Dragon", description="Expire fort par la bouche 3 fois, comme un dragon crachant du feu, puis calme ta respiration.", duration_minutes=5),
                    QuestStep(order=3, title="La Lettre non Envoyée", description="Écris ce que tu ressens sans filtre sur un papier. Tu n'as pas besoin de l'envoyer.", duration_minutes=7),
                ],
                "therapeutic_goal": "Canaliser la colère de manière constructive et sécuritaire",
            },
            EmotionType.FEAR: {
                "title": "🛡️ Le Bouclier du Courage",
                "description": "La peur est un signal, pas une prison. Forge ton bouclier de courage intérieur.",
                "category": QuestCategory.MEDITATION,
                "steps": [
                    QuestStep(order=1, title="La Cartographie des Ombres", description="Écris précisément ce qui te fait peur en ce moment. Nomme-le.", duration_minutes=5),
                    QuestStep(order=2, title="Le Scan du Héros", description="Fais un scan corporel de la tête aux pieds, relâche chaque tension.", duration_minutes=5),
                    QuestStep(order=3, title="Le Pas Courageux", description="Identifie une toute petite action que tu peux faire malgré ta peur.", duration_minutes=5),
                ],
                "therapeutic_goal": "Réduire l'anxiété par l'exposition graduelle et l'ancrage",
            },
        }

        # Quête par défaut pour les émotions positives
        default_quest = {
            "title": "✨ Le Rituel de la Gratitude",
            "description": "Célèbre ce moment positif et ancre-le profondément en toi.",
            "category": QuestCategory.GRATITUDE,
            "steps": [
                QuestStep(order=1, title="Le Cristal de Mémoire", description="Note 3 moments positifs de ta journée.", duration_minutes=5),
                QuestStep(order=2, title="Le Souffle Doré", description="Ferme les yeux et revois un beau souvenir en détail pendant 2 minutes.", duration_minutes=3),
                QuestStep(order=3, title="Le Don du Héros", description="Fais un compliment sincère à quelqu'un aujourd'hui.", duration_minutes=5),
            ],
            "therapeutic_goal": "Renforcer les émotions positives et la résilience",
        }

        quest_data = fallback_quests.get(emotion, default_quest)

        return Quest(
            id=str(uuid.uuid4()),
            title=quest_data["title"],
            description=quest_data["description"],
            category=quest_data["category"],
            difficulty=QuestDifficulty.MOYEN,
            xp_reward=50,
            target_emotion=emotion,
            steps=quest_data["steps"],
            therapeutic_goal=quest_data["therapeutic_goal"],
            estimated_duration=15,
        )

    async def generate(
        self,
        request: QuestRequest,
        rag_context: Optional[list[str]] = None,
    ) -> Quest:
        """
        Génère une quête thérapeutique via Gemini.

        Args:
            request: Les paramètres de la quête.
            rag_context: Contexte thérapeutique du RAG (optionnel).

        Returns:
            Quête thérapeutique générée.
        """
        # Vérifier si Gemini est configuré
        if not self._api_key:
            logger.warning("GEMINI_API_KEY non configurée, utilisation des quêtes de secours")
            return self._generate_fallback_quest(request.emotion)

        # Initialiser Gemini si nécessaire
        if self._model is None:
            self._init_gemini()

        try:
            # Construire le prompt
            prompt = self._build_prompt(request, rag_context)

            # Appeler Gemini
            logger.info(f"Génération de quête pour émotion: {request.emotion.value}")
            response = self._model.generate_content(prompt)

            # Parser la réponse
            quest = self._parse_quest_response(response.text, request.emotion)

            logger.info(f"Quête générée : {quest.title} ({quest.xp_reward} XP)")
            return quest

        except Exception as e:
            logger.error(f"Erreur lors de la génération de quête via Gemini : {e}")
            logger.info("Utilisation de la quête de secours")
            return self._generate_fallback_quest(request.emotion)

    async def generate_companion_response(
        self,
        player_message: str,
        emotion: EmotionType,
        rag_context: Optional[list[str]] = None,
    ) -> str:
        """
        Génère une réponse de compagnon IA dans le style RPG.

        Args:
            player_message: Le message du joueur.
            emotion: L'émotion détectée dans le message.
            rag_context: Contexte thérapeutique du RAG.

        Returns:
            Réponse du compagnon IA.
        """
        if not self._api_key:
            return self._generate_fallback_response(emotion)

        if self._model is None:
            self._init_gemini()

        try:
            rag_section = ""
            if rag_context:
                rag_text = "\n".join(f"- {ctx}" for ctx in rag_context[:3])
                rag_section = f"\nRessources thérapeutiques : {rag_text}"

            prompt = f"""Tu es Sage, un compagnon bienveillant dans MindQuest, un RPG thérapeutique.
Tu parles comme un mentor sage et chaleureux dans un jeu de rôle fantastique.

Le joueur dit : "{player_message}"
Émotion détectée : {emotion.value}
{rag_section}

RÈGLES :
- Réponds en 2-3 phrases maximum
- Utilise un ton RPG bienveillant (ex: "Brave aventurier...", "Noble héros...")
- Valide l'émotion du joueur sans la minimiser
- Propose subtilement un pas vers le mieux-être
- Utilise des emojis RPG (⚔️, 🛡️, ✨, 🗡️, 🌟)

Réponse :"""

            response = self._model.generate_content(prompt)
            return response.text.strip()

        except Exception as e:
            logger.error(f"Erreur lors de la génération de réponse compagnon : {e}")
            return self._generate_fallback_response(emotion)

    def _generate_fallback_response(self, emotion: EmotionType) -> str:
        """Réponse de secours si Gemini n'est pas disponible."""
        responses = {
            EmotionType.SADNESS: "🛡️ Brave aventurier, je vois que le chemin est sombre en ce moment. Mais rappelle-toi : même la nuit la plus longue finit par céder devant l'aube. ✨ Que dirais-tu d'une quête pour retrouver un peu de lumière ?",
            EmotionType.ANGER: "⚔️ Noble guerrier, le feu qui brûle en toi est puissant ! Canalisons cette énergie ensemble. 🌟 J'ai une quête qui pourrait transformer cette flamme en force.",
            EmotionType.FEAR: "🛡️ Courageux héros, la peur n'est pas ton ennemie — c'est un signal d'alerte. Ensemble, nous pouvons traverser cette épreuve. ✨ Es-tu prêt pour une quête de courage ?",
            EmotionType.JOY: "🌟 Quel éclat dans tes yeux, aventurier ! Ta joie illumine tout le royaume. ✨ Profitons de cette énergie pour une quête qui renforcera cette belle lumière !",
            EmotionType.LOVE: "❤️ L'amour est la magie la plus puissante du royaume, noble héros. ✨ Nourrissons cette chaleur avec une quête spéciale !",
            EmotionType.SURPRISE: "😮 Oh ! L'inattendu frappe à ta porte, aventurier ! ✨ La surprise est le signe que de nouvelles aventures t'attendent. Explorons ensemble !",
        }
        return responses.get(
            emotion,
            "✨ Bienvenue, aventurier ! Parle-moi de ton voyage, je suis là pour t'accompagner. 🛡️",
        )


# Instance globale (singleton) du générateur
quest_generator = QuestGenerator()
