"""
MindQuest — Moteur RAG (Retrieval-Augmented Generation)
Utilise LangChain + Qdrant pour enrichir les réponses avec
des ressources thérapeutiques basées sur les TCC (Thérapies Cognitivo-Comportementales).

Charge cbt_knowledge.json et therapeutic_resources.json,
vectorise dans Qdrant (ou fallback local),
et génère des réponses contextualisées via Gemini.
"""

import os
import json
import logging
from typing import Optional
from pathlib import Path

from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration du logger
logger = logging.getLogger(__name__)

# Configuration Qdrant
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "mindquest_therapeutic")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Chemin vers les données thérapeutiques
DATA_DIR = Path(__file__).parent / "data"

# ============================================
# Prompt système pour le mentor Sage
# ============================================

SAGE_SYSTEM_PROMPT = """Tu es Sage, un mentor bienveillant dans un jeu RPG thérapeutique.
Tu utilises des techniques de thérapie cognitive (CBT) pour aider le joueur.
L'état émotionnel actuel du joueur est : {emotion}.
Voici des connaissances pertinentes : {context}
Réponds en français, de façon chaleureuse, courte (max 3 phrases), et dans le style d'un mentor de jeu RPG.
Ne mentionne JAMAIS que tu es une IA ou que c'est de la thérapie."""


class RAGEngine:
    """
    Moteur de Retrieval-Augmented Generation pour les ressources thérapeutiques.
    Utilise des embeddings Sentence-Transformers et Qdrant comme base vectorielle.
    Inclut un mode fallback avec recherche locale si Qdrant n'est pas disponible.
    """

    def __init__(self) -> None:
        """Initialise le moteur RAG sans connexion immédiate."""
        self._vectorstore = None
        self._embeddings = None
        self._is_initialized = False
        self._gemini_model = None
        self._cbt_knowledge: list[dict] = []
        self._fallback_resources: list[dict] = []
        self._load_all_resources()
        logger.info("RAGEngine initialisé (mode fallback prêt)")

    # --------------------------------------------------
    # Chargement des données
    # --------------------------------------------------

    def _load_all_resources(self) -> None:
        """Charge toutes les ressources locales (CBT + thérapeutiques)."""
        self._load_cbt_knowledge()
        self._load_fallback_resources()

    def _load_cbt_knowledge(self) -> None:
        """Charge les connaissances CBT depuis cbt_knowledge.json."""
        try:
            cbt_path = DATA_DIR / "cbt_knowledge.json"
            if cbt_path.exists():
                with open(cbt_path, "r", encoding="utf-8") as f:
                    self._cbt_knowledge = json.load(f)
                logger.info(
                    f"Base CBT chargée : {len(self._cbt_knowledge)} entrées"
                )
            else:
                logger.warning(f"cbt_knowledge.json non trouvé : {cbt_path}")
        except Exception as e:
            logger.error(f"Erreur chargement CBT : {e}")

    def _load_fallback_resources(self) -> None:
        """Charge les ressources thérapeutiques depuis therapeutic_resources.json."""
        try:
            resources_path = DATA_DIR / "therapeutic_resources.json"
            if resources_path.exists():
                with open(resources_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._fallback_resources = data.get("resources", [])
                logger.info(
                    f"Ressources de secours chargées : {len(self._fallback_resources)} documents"
                )
            else:
                logger.warning(f"therapeutic_resources.json non trouvé : {resources_path}")
        except Exception as e:
            logger.error(f"Erreur chargement ressources : {e}")

    # --------------------------------------------------
    # Initialisation Qdrant + embeddings
    # --------------------------------------------------

    def initialize(self) -> bool:
        """
        Charge cbt_knowledge.json + therapeutic_resources.json
        et vectorise dans Qdrant (ou reste en mode fallback).

        Returns:
            True si Qdrant est disponible, False si mode fallback.
        """
        return self._init_vectorstore()

    def _init_vectorstore(self) -> bool:
        """
        Initialise la connexion à Qdrant et les embeddings.

        Returns:
            True si l'initialisation a réussi, False sinon.
        """
        try:
            from langchain_community.vectorstores import Qdrant
            from langchain_community.embeddings import HuggingFaceEmbeddings

            logger.info(f"Chargement du modèle d'embeddings : {EMBEDDING_MODEL}...")
            self._embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={"device": "cpu"},
            )

            logger.info(f"Connexion à Qdrant : {QDRANT_URL}...")
            from qdrant_client import QdrantClient

            client = QdrantClient(url=QDRANT_URL, timeout=5)

            # Vérifier si la collection existe
            collections = client.get_collections().collections
            collection_names = [c.name for c in collections]

            if QDRANT_COLLECTION not in collection_names:
                logger.info(f"Création de la collection '{QDRANT_COLLECTION}'...")
                self._index_documents(client)

            # Initialiser le vectorstore LangChain
            self._vectorstore = Qdrant(
                client=client,
                collection_name=QDRANT_COLLECTION,
                embeddings=self._embeddings,
            )

            self._is_initialized = True
            logger.info("Moteur RAG initialisé avec Qdrant ✓")
            return True

        except Exception as e:
            logger.warning(f"Impossible de se connecter à Qdrant : {e}")
            logger.info("Basculement vers le mode de recherche locale (fallback)")
            self._is_initialized = False
            return False

    def _index_documents(self, client) -> None:
        """Indexe les ressources thérapeutiques ET CBT dans Qdrant."""
        try:
            from langchain.schema import Document
            from langchain_community.vectorstores import Qdrant

            documents = []

            # 1) Ressources thérapeutiques
            for resource in self._fallback_resources:
                content = f"{resource.get('title', '')}\n\n{resource.get('content', '')}"
                metadata = {
                    "category": resource.get("category", "general"),
                    "emotion": resource.get("target_emotion", "all"),
                    "technique": resource.get("technique", ""),
                    "title": resource.get("title", ""),
                    "source": "therapeutic_resources",
                }
                documents.append(Document(page_content=content, metadata=metadata))

            # 2) Base CBT
            for entry in self._cbt_knowledge:
                content = (
                    f"Technique : {entry.get('technique', '')}\n"
                    f"Catégorie : {entry.get('category', '')}\n"
                    f"Description : {entry.get('description', '')}\n"
                    f"Exercice : {entry.get('exercise', '')}"
                )
                metadata = {
                    "category": entry.get("category", "general"),
                    "technique": entry.get("technique", ""),
                    "source": "cbt_knowledge",
                    "id": entry.get("id", 0),
                }
                documents.append(Document(page_content=content, metadata=metadata))

            if documents:
                Qdrant.from_documents(
                    documents=documents,
                    embedding=self._embeddings,
                    url=QDRANT_URL,
                    collection_name=QDRANT_COLLECTION,
                    force_recreate=True,
                )
                logger.info(f"{len(documents)} documents indexés dans Qdrant")
            else:
                logger.warning("Aucun document à indexer")

        except Exception as e:
            logger.error(f"Erreur lors de l'indexation : {e}")

    # --------------------------------------------------
    # Recherche (Qdrant ou fallback local)
    # --------------------------------------------------

    def _search_local(
        self, query: str, emotion: Optional[str] = None, top_k: int = 3
    ) -> list[dict]:
        """
        Recherche locale dans les ressources CBT + thérapeutiques (sans Qdrant).
        Retourne les entrées les plus pertinentes avec un score basé sur les mots-clés.

        Returns:
            Liste de dicts {content, technique, category}.
        """
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        # Mapping souple : émotion → catégories CBT
        emotion_category_map = {
            "fear": ["anxiété", "respiration", "mindfulness"],
            "sadness": ["tristesse", "mindfulness", "pensées négatives"],
            "anger": ["colère", "respiration"],
            "joy": ["mindfulness", "gratitude"],
            "love": ["mindfulness"],
            "surprise": ["mindfulness"],
        }
        preferred_cats = emotion_category_map.get(emotion, []) if emotion else []

        # Chercher dans la base CBT
        for entry in self._cbt_knowledge:
            score = 0
            category = entry.get("category", "").lower()
            technique = entry.get("technique", "").lower()
            description = entry.get("description", "").lower()
            exercise = entry.get("exercise", "").lower()

            # Bonus si catégorie CBT correspond à l'émotion
            if category in preferred_cats:
                score += 6

            # Compter les mots-clés
            full_text = f"{technique} {description} {exercise}"
            for word in query_words:
                if len(word) > 3 and word in full_text:
                    score += 2

            if score > 0:
                results.append(
                    (
                        score,
                        {
                            "content": f"{entry['technique']} : {entry['description']}",
                            "technique": entry.get("technique", ""),
                            "category": entry.get("category", ""),
                            "exercise": entry.get("exercise", ""),
                        },
                    )
                )

        # Chercher aussi dans les ressources thérapeutiques
        for resource in self._fallback_resources:
            score = 0
            content = resource.get("content", "").lower()
            title = resource.get("title", "").lower()
            target_emotion = resource.get("target_emotion", "").lower()

            if emotion and target_emotion in (emotion.lower(), "all"):
                score += 5

            for word in query_words:
                if len(word) > 3:
                    if word in content:
                        score += 2
                    if word in title:
                        score += 3

            if score > 0:
                results.append(
                    (
                        score,
                        {
                            "content": f"{resource.get('title', '')}: {resource.get('content', '')}",
                            "technique": resource.get("technique", resource.get("title", "")),
                            "category": resource.get("category", "general"),
                        },
                    )
                )

        # Trier par score
        results.sort(key=lambda x: x[0], reverse=True)
        return [r[1] for r in results[:top_k]]

    async def query(
        self,
        query: str,
        emotion: Optional[str] = None,
        top_k: int = 3,
    ) -> list[str]:
        """
        Recherche des ressources thérapeutiques pertinentes.

        Args:
            query: Le texte de recherche.
            emotion: L'émotion détectée.
            top_k: Nombre de résultats.

        Returns:
            Liste de passages textuels pertinents.
        """
        try:
            if not self._is_initialized:
                self._init_vectorstore()

            if self._vectorstore is not None:
                search_query = f"{query} émotion:{emotion}" if emotion else query
                docs = self._vectorstore.similarity_search(search_query, k=top_k)
                results = [doc.page_content for doc in docs]
                logger.info(f"RAG Qdrant : {len(results)} résultats trouvés")
                return results
        except Exception as e:
            logger.warning(f"Erreur Qdrant, basculement fallback : {e}")

        # Fallback local
        local_results = self._search_local(query, emotion, top_k)
        logger.info(f"RAG fallback : {len(local_results)} résultats trouvés")
        return [r["content"] for r in local_results]

    def _retrieve_cbt_context(
        self, message: str, emotion: str, top_k: int = 3
    ) -> list[dict]:
        """
        Récupère les entrées CBT les plus pertinentes pour le chat.

        Returns:
            Liste de dicts avec content, technique, category.
        """
        # Priorité Qdrant, sinon fallback local
        if self._vectorstore is not None:
            try:
                search_query = f"{message} émotion:{emotion}"
                docs = self._vectorstore.similarity_search(search_query, k=top_k)
                return [
                    {
                        "content": doc.page_content,
                        "technique": doc.metadata.get("technique", ""),
                        "category": doc.metadata.get("category", ""),
                    }
                    for doc in docs
                ]
            except Exception as e:
                logger.warning(f"Erreur Qdrant retrieval : {e}")

        return self._search_local(message, emotion, top_k)

    # --------------------------------------------------
    # Chat avec Gemini + contexte CBT
    # --------------------------------------------------

    def _init_gemini(self) -> None:
        """Initialise le client Gemini pour la génération."""
        try:
            import google.generativeai as genai

            if not GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY non définie")

            genai.configure(api_key=GEMINI_API_KEY)
            self._gemini_model = genai.GenerativeModel("gemini-1.5-flash")
            logger.info("Gemini initialisé dans RAGEngine ✓")
        except Exception as e:
            logger.error(f"Erreur initialisation Gemini dans RAG : {e}")

    async def chat(
        self,
        message: str,
        emotion: str,
        history: Optional[list[dict]] = None,
    ) -> dict:
        """
        Génère une réponse mentor à partir du message, de l'émotion,
        et du contexte CBT récupéré par le RAG.

        Args:
            message: Le message du joueur.
            emotion: L'émotion détectée (ex: "fear", "sadness").
            history: Historique de la conversation [{role, content}].

        Returns:
            dict avec : reply (str), technique_used (str)
        """
        # 1) Récupérer le contexte CBT pertinent
        cbt_entries = self._retrieve_cbt_context(message, emotion, top_k=3)

        # Construire le contexte textuel
        context_lines = []
        technique_used = ""
        for entry in cbt_entries:
            context_lines.append(entry["content"])
            if not technique_used and entry.get("technique"):
                technique_used = entry["technique"]

        context_text = "\n".join(context_lines) if context_lines else "Aucune technique spécifique."

        if not technique_used:
            technique_used = "Écoute active"

        # 2) Construire le prompt
        system_prompt = SAGE_SYSTEM_PROMPT.format(
            emotion=emotion,
            context=context_text,
        )

        # Ajouter l'historique au prompt
        history_text = ""
        if history:
            last_msgs = history[-6:]  # Garder les 6 derniers messages
            for msg in last_msgs:
                role = "Joueur" if msg.get("role") == "user" else "Sage"
                history_text += f"{role} : {msg.get('content', '')}\n"

        full_prompt = f"""{system_prompt}

HISTORIQUE RÉCENT :
{history_text}

MESSAGE DU JOUEUR : {message}

RÉPONSE DE SAGE :"""

        # 3) Générer la réponse via Gemini (ou fallback)
        reply = await self._generate_reply(full_prompt, emotion)

        logger.info(f"[RAG Chat] Émotion={emotion}, Technique={technique_used}")

        return {
            "reply": reply,
            "technique_used": technique_used,
        }

    async def _generate_reply(self, prompt: str, emotion: str) -> str:
        """
        Génère la réponse via Gemini ou retourne une réponse de secours.
        """
        # Tentative Gemini
        if GEMINI_API_KEY:
            if self._gemini_model is None:
                self._init_gemini()

            if self._gemini_model is not None:
                try:
                    response = self._gemini_model.generate_content(prompt)
                    return response.text.strip()
                except Exception as e:
                    logger.error(f"Erreur Gemini dans RAG chat : {e}")

        # Fallback sans Gemini
        return self._fallback_reply(emotion)

    def _fallback_reply(self, emotion: str) -> str:
        """Réponse de secours quand Gemini n'est pas dispo."""
        responses = {
            "sadness": "🛡️ Brave aventurier, même les héros connaissent des jours sombres. La tristesse passera, comme la pluie cède toujours devant le soleil. ✨ Que dirais-tu de noter 3 petites victoires d'aujourd'hui ?",
            "anger": "⚔️ Noble guerrier, le feu intérieur est puissant ! Prenons un instant pour respirer profondément. 🌟 Essaie trois grandes expirations, comme un dragon libérant sa vapeur.",
            "fear": "🛡️ Courageux héros, la peur est le signe que tu fais face à quelque chose d'important. Ancrons-nous ensemble : nomme 5 choses que tu vois autour de toi. ✨",
            "joy": "🌟 Quelle lumière dans tes yeux, aventurier ! Cette joie est une force précieuse. Savoure ce moment et note ce qui l'a déclenché — c'est un trésor pour les jours difficiles ! ✨",
            "love": "❤️ L'amour est la magie la plus puissante du royaume ! Nourris cette chaleur, brave héros. ✨ Pense à quelqu'un que tu apprécies et envoie-lui un petit message de gratitude.",
            "surprise": "😮 L'inattendu frappe à ta porte, aventurier ! La surprise nous rappelle que le monde est plein de mystères. ✨ Prends un instant pour observer ce que tu ressens vraiment.",
        }
        return responses.get(
            emotion,
            "✨ Bienvenue, aventurier ! Je suis Sage, ton mentor. Parle-moi de ton voyage, je suis là pour t'accompagner. 🛡️",
        )

    # --------------------------------------------------
    # Propriétés
    # --------------------------------------------------

    @property
    def is_available(self) -> bool:
        """Vérifie si Qdrant est disponible."""
        return self._is_initialized and self._vectorstore is not None

    @property
    def resource_count(self) -> int:
        """Nombre total de ressources (CBT + thérapeutiques)."""
        return len(self._cbt_knowledge) + len(self._fallback_resources)

    @property
    def cbt_count(self) -> int:
        """Nombre d'entrées CBT chargées."""
        return len(self._cbt_knowledge)


# Instance globale (singleton) du moteur RAG
rag_engine = RAGEngine()
