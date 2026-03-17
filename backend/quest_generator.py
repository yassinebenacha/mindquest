"""
MindQuest — Générateur de Quêtes Thérapeutiques
Utilise l'API Gemini (Google AI) pour créer des quêtes RPG personnalisées
basées sur l'état émotionnel du joueur.

Table d'adaptation émotions → quêtes :
  fear      → "Quête du Souffle"      : respiration 4-7-8        (difficulté 1/5)
  sadness   → "Quête de Lumière"      : gratitude + connexion    (difficulté 2/5)
  anger     → "Quête du Forgeron"     : expression + mouvement   (difficulté 3/5)
  joy       → "Quête de l'Explorateur": défis cognitifs          (difficulté 4/5)
  surprise  → "Quête du Sage"         : introspection            (difficulté 3/5)
  love      → "Quête du Sage"         : introspection            (difficulté 3/5)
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
    QuestV2,
    QuestStepV2,
    QuestReward,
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

# ============================================
# Table d'adaptation émotions → quêtes
# ============================================

QUEST_ADAPTATION = {
    "fear": {
        "template": "Quête du Souffle",
        "theme": "exercices de respiration 4-7-8 et ancrage sensoriel",
        "difficulty": 1,
        "category": QuestCategory.RESPIRATION,
        "badge": "🌬️ Maître du Souffle",
        "reward_msg": "Tu as apprivoisé la tempête intérieure, brave aventurier !",
    },
    "sadness": {
        "template": "Quête de Lumière",
        "theme": "gratitude, connexion sociale et activation comportementale",
        "difficulty": 2,
        "category": QuestCategory.GRATITUDE,
        "badge": "✨ Porteur de Lumière",
        "reward_msg": "Même dans les ténèbres, tu as trouvé la lumière !",
    },
    "anger": {
        "template": "Quête du Forgeron",
        "theme": "expression créative, mouvement physique et relaxation musculaire",
        "difficulty": 3,
        "category": QuestCategory.MOUVEMENT,
        "badge": "🔨 Forgeron de Sérénité",
        "reward_msg": "Tu as transformé le feu en force créatrice !",
    },
    "joy": {
        "template": "Quête de l'Explorateur",
        "theme": "défis cognitifs, exploration et apprentissage",
        "difficulty": 4,
        "category": QuestCategory.DEFI_COGNITIF,
        "badge": "🗺️ Grand Explorateur",
        "reward_msg": "Ta joie est contagieuse, noble aventurier !",
    },
    "surprise": {
        "template": "Quête du Sage",
        "theme": "introspection, pleine conscience et flexibilité cognitive",
        "difficulty": 3,
        "category": QuestCategory.MEDITATION,
        "badge": "🔮 Sage Éveillé",
        "reward_msg": "La surprise est le début de la sagesse !",
    },
    "love": {
        "template": "Quête du Sage",
        "theme": "introspection, auto-compassion et apprentissage émotionnel",
        "difficulty": 3,
        "category": QuestCategory.SOCIAL,
        "badge": "❤️ Champion du Cœur",
        "reward_msg": "L'amour est la plus puissante des magies !",
    },
}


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
            self._model = genai.GenerativeModel("gemini-1.5-flash")
            logger.info("Client Gemini initialisé avec succès")
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de Gemini : {e}")
            raise RuntimeError(f"Impossible d'initialiser Gemini : {e}")

    # --------------------------------------------------
    # Génération v2 — format QuestV2
    # --------------------------------------------------

    async def generate_v2(self, emotion: str, player_level: int = 1) -> dict:
        """
        Génère une quête au format v2 (étape 4).

        Args:
            emotion: L'émotion détectée (fear, sadness, anger, joy, surprise, love).
            player_level: Niveau actuel du joueur.

        Returns:
            dict correspondant au format QuestV2.
        """
        adaptation = QUEST_ADAPTATION.get(emotion, QUEST_ADAPTATION["joy"])

        # Calculer les XP selon difficulté + niveau
        base_xp = adaptation["difficulty"] * 25 + player_level * 10
        quest_id = str(uuid.uuid4())

        # Tenter la génération via Gemini
        if self._api_key:
            gemini_quest = await self._generate_gemini_v2(emotion, player_level, adaptation)
            if gemini_quest:
                # Enrichir avec les métadonnées d'adaptation
                gemini_quest["id"] = quest_id
                gemini_quest["emotion_target"] = emotion
                gemini_quest["difficulty"] = adaptation["difficulty"]
                gemini_quest["reward"] = {
                    "xp": base_xp,
                    "badge": adaptation["badge"],
                    "message": adaptation["reward_msg"],
                }
                return gemini_quest

        # Fallback — quête prédéfinie
        return self._fallback_quest_v2(emotion, player_level, adaptation, quest_id, base_xp)

    async def _generate_gemini_v2(
        self, emotion: str, player_level: int, adaptation: dict
    ) -> Optional[dict]:
        """Génère une quête v2 via Gemini."""
        if self._model is None:
            self._init_gemini()

        if self._model is None:
            return None

        prompt = f"""Crée une quête RPG thérapeutique en JSON pour un joueur de niveau {player_level} 
ressentant de la {emotion}. La quête doit subtilement aider à gérer cette émotion
via une activité concrète ({adaptation['theme']}).
Style : aventure médiévale-fantastique. Langue : français. 
Nom de la quête : {adaptation['template']}.

Retourne UNIQUEMENT le JSON (sans markdown, sans ```), avec ce format :
{{
  "title": "Titre épique",
  "description": "Description narrative immersive en 2-3 phrases",
  "steps": [
    {{"step_num": 1, "instruction": "Instruction détaillée", "duration_seconds": 60}},
    {{"step_num": 2, "instruction": "...", "duration_seconds": 90}},
    {{"step_num": 3, "instruction": "...", "duration_seconds": 60}}
  ]
}}

Contraintes :
- 3 à 5 étapes
- Instructions concrètes et bienveillantes
- Ton RPG (héroïque, aventurier)
- Les durées doivent être réalistes (30 à 300 secondes par étape)"""

        try:
            response = self._model.generate_content(prompt)
            text = response.text.strip()

            # Nettoyer markdown si présent
            if text.startswith("```"):
                text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()

            data = json.loads(text)
            logger.info(f"Quête Gemini v2 générée : {data.get('title', '?')}")
            return data

        except Exception as e:
            logger.error(f"Erreur Gemini v2 : {e}")
            return None

    def _fallback_quest_v2(
        self, emotion: str, player_level: int, adaptation: dict,
        quest_id: str, xp: int
    ) -> dict:
        """Retourne une quête v2 de secours."""
        fallbacks = {
            "fear": {
                "title": "🌬️ La Quête du Souffle Sacré",
                "description": "Une brume d'anxiété enveloppe le royaume. Seul le Souffle Sacré peut la dissiper. Brave aventurier, maîtrise l'art ancien de la respiration pour chasser les ombres.",
                "steps": [
                    {"step_num": 1, "instruction": "Assieds-toi confortablement et ferme les yeux. Pose tes mains sur ton ventre et sens le mouvement de ta respiration.", "duration_seconds": 30},
                    {"step_num": 2, "instruction": "Pratique la respiration 4-7-8 : inspire par le nez pendant 4 secondes, retiens 7 secondes, expire par la bouche pendant 8 secondes. Fais 4 cycles.", "duration_seconds": 120},
                    {"step_num": 3, "instruction": "Ancrage sensoriel : nomme 5 choses que tu vois, 4 que tu peux toucher, 3 que tu entends, 2 que tu sens, 1 que tu peux goûter.", "duration_seconds": 90},
                ],
            },
            "sadness": {
                "title": "✨ La Quête de la Lumière Intérieure",
                "description": "Les ténèbres de la mélancolie ont obscurci le sentier. Mais une flamme brille encore en toi. Cette quête te guide pour la raviver et la partager.",
                "steps": [
                    {"step_num": 1, "instruction": "Écris 3 choses pour lesquelles tu es reconnaissant aujourd'hui, même les plus petites (un bon repas, un rayon de soleil, un sourire).", "duration_seconds": 120},
                    {"step_num": 2, "instruction": "Pense à un souvenir heureux. Ferme les yeux et revis-le avec tous tes sens pendant 2 minutes.", "duration_seconds": 120},
                    {"step_num": 3, "instruction": "Envoie un message bienveillant à quelqu'un que tu apprécies. Un simple 'je pense à toi' peut illuminer deux cœurs.", "duration_seconds": 60},
                ],
            },
            "anger": {
                "title": "🔨 La Quête du Forgeron Intérieur",
                "description": "Le dragon de la colère rugit dans ta forge intérieure ! Au lieu de le combattre, apprends à forger cette énergie brute en quelque chose de puissant.",
                "steps": [
                    {"step_num": 1, "instruction": "Lève-toi et fais 10 mouvements physiques énergiques : sauts, étirements ou marche rapide. Libère l'énergie accumulée.", "duration_seconds": 90},
                    {"step_num": 2, "instruction": "Expire fort par la bouche 5 fois, comme un dragon crachant du feu. Puis ralentis ta respiration progressivement.", "duration_seconds": 60},
                    {"step_num": 3, "instruction": "Écris ce que tu ressens sans filtre sur un papier. Lis-le à voix haute. Puis déchire le papier si tu le souhaites.", "duration_seconds": 120},
                    {"step_num": 4, "instruction": "Relaxation musculaire : contracte fort tes poings pendant 5 secondes, puis relâche. Fais de même avec les épaules, le visage.", "duration_seconds": 90},
                ],
            },
            "joy": {
                "title": "🗺️ La Quête de l'Explorateur Radieux",
                "description": "Ta joie illumine le royaume entier ! Profite de cette énergie pour explorer de nouveaux territoires de l'esprit et renforcer cette lumière.",
                "steps": [
                    {"step_num": 1, "instruction": "Écris un défi cognitif amusant : invente une histoire en 5 phrases avec les mots 'dragon', 'étoile' et 'chocolat'.", "duration_seconds": 180},
                    {"step_num": 2, "instruction": "Note 3 nouvelles choses que tu aimerais apprendre ou essayer cette semaine.", "duration_seconds": 90},
                    {"step_num": 3, "instruction": "Partage ta bonne humeur : fais un compliment sincère à quelqu'un, en personne ou par message.", "duration_seconds": 60},
                ],
            },
            "surprise": {
                "title": "🔮 La Quête du Sage Éveillé",
                "description": "L'inattendu a frappé à ta porte ! Le Sage en toi sait que chaque surprise est une porte vers la connaissance de soi.",
                "steps": [
                    {"step_num": 1, "instruction": "Ferme les yeux et observe tes pensées pendant 2 minutes, sans les juger. Note mentalement chaque pensée comme un 'nuage qui passe'.", "duration_seconds": 120},
                    {"step_num": 2, "instruction": "Écris ce qui t'a surpris et pourquoi. Qu'est-ce que cela révèle sur tes attentes ?", "duration_seconds": 120},
                    {"step_num": 3, "instruction": "Pratique 1 minute de pleine conscience : concentre-toi uniquement sur les sons autour de toi.", "duration_seconds": 60},
                ],
            },
            "love": {
                "title": "❤️ La Quête du Champion du Cœur",
                "description": "L'amour est la magie la plus ancienne du royaume. Nourris cette flamme sacrée et laisse-la rayonner au-delà de toi.",
                "steps": [
                    {"step_num": 1, "instruction": "Pratique l'auto-compassion : pose ta main sur ton cœur et dis-toi 3 phrases bienveillantes que tu dirais à ton meilleur ami.", "duration_seconds": 90},
                    {"step_num": 2, "instruction": "Écris une lettre de gratitude (même courte) à quelqu'un qui compte pour toi.", "duration_seconds": 180},
                    {"step_num": 3, "instruction": "Ferme les yeux et pense à 3 personnes que tu aimes. Envoie-leur mentalement de la lumière et de la chaleur.", "duration_seconds": 60},
                ],
            },
        }

        fallback = fallbacks.get(emotion, fallbacks["joy"])
        return {
            "id": quest_id,
            "title": fallback["title"],
            "description": fallback["description"],
            "emotion_target": emotion,
            "steps": fallback["steps"],
            "reward": {
                "xp": xp,
                "badge": adaptation["badge"],
                "message": adaptation["reward_msg"],
            },
            "difficulty": adaptation["difficulty"],
        }

    # --------------------------------------------------
    # Génération v1 — format Quest legacy (conservé)
    # --------------------------------------------------

    def _build_prompt(self, request: QuestRequest, rag_context: Optional[list[str]] = None) -> str:
        """Construit le prompt Gemini pour une quête v1."""
        emotion_strategies = {
            EmotionType.SADNESS: "techniques de restructuration cognitive, activités plaisantes, connexion sociale",
            EmotionType.ANGER: "exercices de respiration, techniques de désamorçage, expression créative",
            EmotionType.FEAR: "exposition graduelle, relaxation musculaire, ancrage sensoriel",
            EmotionType.JOY: "renforcement positif, gratitude, partage de bonheur",
            EmotionType.LOVE: "connexion sociale, expression émotionnelle, auto-compassion",
            EmotionType.SURPRISE: "exploration de la nouveauté, adaptation au changement, curiosité",
        }

        strategy = emotion_strategies.get(request.emotion, "bien-être général")

        rag_section = ""
        if rag_context:
            rag_text = "\n".join(f"- {ctx}" for ctx in rag_context[:3])
            rag_section = f"""
RESSOURCES THÉRAPEUTIQUES :
{rag_text}
"""

        prompt = f"""Tu es un game designer spécialisé en jeux thérapeutiques RPG.
Génère une quête thérapeutique RPG en JSON pour un joueur qui ressent : {request.emotion.value}.

CONTEXTE :
- Niveau du joueur : {request.player_level}
- Difficulté souhaitée : {request.difficulty.value}
- Contexte : {request.context or "Aucun"}
- Stratégies : {strategy}
{rag_section}

RÉPONDS UNIQUEMENT EN JSON :
{{
    "title": "Titre épique",
    "description": "Description narrative",
    "category": "respiration|méditation|journal|mouvement|social|créativité|gratitude|défi_cognitif",
    "difficulty": "{request.difficulty.value}",
    "xp_reward": 50,
    "therapeutic_goal": "Objectif thérapeutique",
    "estimated_duration": 15,
    "steps": [
        {{"order": 1, "title": "Titre étape", "description": "Description", "duration_minutes": 5}}
    ]
}}"""
        return prompt

    def _parse_quest_response(self, response_text: str, emotion: EmotionType) -> Quest:
        """Parse la réponse JSON de Gemini en objet Quest v1."""
        try:
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            data = json.loads(cleaned)

            try:
                category = QuestCategory(data.get("category", "journal"))
            except ValueError:
                category = QuestCategory.JOURNAL

            try:
                difficulty = QuestDifficulty(data.get("difficulty", "moyen"))
            except ValueError:
                difficulty = QuestDifficulty.MOYEN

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

            if not steps:
                steps = [
                    QuestStep(order=1, title="Première étape", description="Prends un moment pour observer tes sensations.", duration_minutes=5),
                ]

            return Quest(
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

        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Erreur parsing quête v1 : {e}")
            return self._generate_fallback_quest(emotion)

    def _generate_fallback_quest(self, emotion: EmotionType) -> Quest:
        """Quête v1 de secours."""
        adaptation = QUEST_ADAPTATION.get(emotion.value, QUEST_ADAPTATION["joy"])
        return Quest(
            id=str(uuid.uuid4()),
            title=f"{adaptation['template']}",
            description="Le royaume a besoin de toi, brave aventurier. Cette quête te guidera vers la sérénité.",
            category=adaptation["category"],
            difficulty=QuestDifficulty.MOYEN,
            xp_reward=50,
            target_emotion=emotion,
            steps=[
                QuestStep(order=1, title="Préparation", description="Trouve un endroit calme et confortable.", duration_minutes=2),
                QuestStep(order=2, title="Pratique", description="Suis les instructions de ton mentor Sage.", duration_minutes=10),
                QuestStep(order=3, title="Réflexion", description="Note tes observations et ce que tu as ressenti.", duration_minutes=3),
            ],
            therapeutic_goal="Améliorer le bien-être émotionnel à travers l'activité",
            estimated_duration=15,
        )

    async def generate(self, request: QuestRequest, rag_context: Optional[list[str]] = None) -> Quest:
        """Génère une quête v1 via Gemini + fallback."""
        if not self._api_key:
            logger.warning("GEMINI_API_KEY non configurée, quête de secours")
            return self._generate_fallback_quest(request.emotion)

        if self._model is None:
            self._init_gemini()

        try:
            prompt = self._build_prompt(request, rag_context)
            logger.info(f"Génération quête v1 pour {request.emotion.value}")
            response = self._model.generate_content(prompt)
            quest = self._parse_quest_response(response.text, request.emotion)
            logger.info(f"Quête générée : {quest.title} ({quest.xp_reward} XP)")
            return quest

        except Exception as e:
            logger.error(f"Erreur génération quête Gemini : {e}")
            return self._generate_fallback_quest(request.emotion)

    async def generate_companion_response(
        self,
        player_message: str,
        emotion: EmotionType,
        rag_context: Optional[list[str]] = None,
    ) -> str:
        """Génère une réponse du compagnon IA dans le style RPG."""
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
- Utilise un ton RPG bienveillant
- Valide l'émotion du joueur sans la minimiser
- Propose subtilement un pas vers le mieux-être
- Utilise des emojis RPG (⚔️, 🛡️, ✨, 🗡️, 🌟)

Réponse :"""

            response = self._model.generate_content(prompt)
            return response.text.strip()

        except Exception as e:
            logger.error(f"Erreur réponse compagnon : {e}")
            return self._generate_fallback_response(emotion)

    def _generate_fallback_response(self, emotion: EmotionType) -> str:
        """Réponse de secours si Gemini n'est pas disponible."""
        responses = {
            EmotionType.SADNESS: "🛡️ Brave aventurier, même la nuit la plus longue finit par céder devant l'aube. ✨ Que dirais-tu d'une quête pour retrouver un peu de lumière ?",
            EmotionType.ANGER: "⚔️ Noble guerrier, le feu qui brûle en toi est puissant ! Canalisons cette énergie ensemble. 🌟",
            EmotionType.FEAR: "🛡️ Courageux héros, la peur n'est pas ton ennemie — c'est un signal. ✨ Es-tu prêt pour une quête de courage ?",
            EmotionType.JOY: "🌟 Quel éclat, aventurier ! Ta joie illumine tout le royaume. ✨ Profitons-en !",
            EmotionType.LOVE: "❤️ L'amour est la magie la plus puissante, noble héros. ✨",
            EmotionType.SURPRISE: "😮 L'inattendu frappe, aventurier ! ✨ De nouvelles aventures t'attendent !",
        }
        return responses.get(emotion, "✨ Bienvenue, aventurier ! Parle-moi de ton voyage. 🛡️")


# Instance globale (singleton) du générateur
quest_generator = QuestGenerator()
