"""
MindQuest — Moteur RAG (Retrieval-Augmented Generation)
Utilise LangChain + Qdrant pour enrichir les réponses avec
des ressources thérapeutiques basées sur les TCC (Thérapies Cognitivo-Comportementales).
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

# Chemin vers les données thérapeutiques
DATA_DIR = Path(__file__).parent / "data"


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
        self._fallback_resources: list[dict] = []
        self._load_fallback_resources()
        logger.info("RAGEngine initialisé (mode fallback prêt)")

    def _load_fallback_resources(self) -> None:
        """
        Charge les ressources thérapeutiques locales comme fallback.
        Utilisé quand Qdrant n'est pas disponible.
        """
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
                logger.warning(f"Fichier de ressources non trouvé : {resources_path}")
                self._fallback_resources = []
        except Exception as e:
            logger.error(f"Erreur lors du chargement des ressources de secours : {e}")
            self._fallback_resources = []

    def _init_vectorstore(self) -> bool:
        """
        Initialise la connexion à Qdrant et les embeddings.

        Returns:
            True si l'initialisation a réussi, False sinon.
        """
        try:
            from langchain_community.vectorstores import Qdrant
            from langchain_community.embeddings import HuggingFaceEmbeddings

            # Initialiser les embeddings
            logger.info(f"Chargement du modèle d'embeddings : {EMBEDDING_MODEL}...")
            self._embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={"device": "cpu"},
            )

            # Connexion à Qdrant
            logger.info(f"Connexion à Qdrant : {QDRANT_URL}...")
            from qdrant_client import QdrantClient

            client = QdrantClient(url=QDRANT_URL, timeout=5)

            # Vérifier si la collection existe
            collections = client.get_collections().collections
            collection_names = [c.name for c in collections]

            if QDRANT_COLLECTION not in collection_names:
                # Créer la collection et indexer les documents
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
        """
        Indexe les ressources thérapeutiques dans Qdrant.

        Args:
            client: Client Qdrant connecté.
        """
        try:
            from langchain.schema import Document
            from langchain_community.vectorstores import Qdrant

            # Préparer les documents LangChain
            documents = []
            for resource in self._fallback_resources:
                content = f"{resource.get('title', '')}\n\n{resource.get('content', '')}"
                metadata = {
                    "category": resource.get("category", "general"),
                    "emotion": resource.get("target_emotion", "all"),
                    "technique": resource.get("technique", ""),
                    "title": resource.get("title", ""),
                }
                documents.append(Document(page_content=content, metadata=metadata))

            if documents:
                # Créer la collection et indexer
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

    def _search_local(self, query: str, emotion: Optional[str] = None, top_k: int = 3) -> list[str]:
        """
        Recherche locale dans les ressources de secours (sans Qdrant).
        Utilise une correspondance simple basée sur les mots-clés.

        Args:
            query: La requête de recherche.
            emotion: L'émotion détectée (filtre optionnel).
            top_k: Nombre maximum de résultats.

        Returns:
            Liste de passages pertinents.
        """
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        for resource in self._fallback_resources:
            # Score de pertinence basé sur les mots-clés
            score = 0
            content = resource.get("content", "").lower()
            title = resource.get("title", "").lower()
            target_emotion = resource.get("target_emotion", "").lower()

            # Bonus si l'émotion correspond
            if emotion and target_emotion in (emotion.lower(), "all"):
                score += 5

            # Compter les mots-clés correspondants
            for word in query_words:
                if len(word) > 3:  # Ignorer les mots courts
                    if word in content:
                        score += 2
                    if word in title:
                        score += 3

            if score > 0:
                results.append((score, resource))

        # Trier par score et retourner le contenu
        results.sort(key=lambda x: x[0], reverse=True)
        return [
            f"📖 {r[1].get('title', 'Ressource')}: {r[1].get('content', '')}"
            for r in results[:top_k]
        ]

    async def query(
        self,
        query: str,
        emotion: Optional[str] = None,
        top_k: int = 3,
    ) -> list[str]:
        """
        Recherche des ressources thérapeutiques pertinentes.

        Args:
            query: Le texte de recherche (message du joueur ou émotion).
            emotion: L'émotion détectée pour filtrer les résultats.
            top_k: Nombre de résultats à retourner.

        Returns:
            Liste de passages thérapeutiques pertinents.
        """
        try:
            # Tenter la recherche vectorielle avec Qdrant
            if not self._is_initialized:
                self._init_vectorstore()

            if self._vectorstore is not None:
                # Recherche vectorielle
                search_query = f"{query} émotion:{emotion}" if emotion else query
                docs = self._vectorstore.similarity_search(
                    search_query,
                    k=top_k,
                )
                results = [doc.page_content for doc in docs]
                logger.info(f"RAG Qdrant : {len(results)} résultats trouvés")
                return results

        except Exception as e:
            logger.warning(f"Erreur de recherche Qdrant, basculement fallback : {e}")

        # Fallback : recherche locale
        results = self._search_local(query, emotion, top_k)
        logger.info(f"RAG fallback : {len(results)} résultats trouvés")
        return results

    @property
    def is_available(self) -> bool:
        """Vérifie si le moteur RAG (Qdrant) est disponible."""
        return self._is_initialized and self._vectorstore is not None

    @property
    def resource_count(self) -> int:
        """Nombre de ressources thérapeutiques chargées (mode fallback)."""
        return len(self._fallback_resources)


# Instance globale (singleton) du moteur RAG
rag_engine = RAGEngine()
