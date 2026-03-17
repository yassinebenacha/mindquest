"""
MindQuest — Tests API (pytest)
Teste tous les endpoints principaux de l'API.
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Ajouter le parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)


# ============================================
# Tests — Health Check
# ============================================

class TestHealthCheck:
    """Tests pour /api/health."""

    def test_health_returns_ok(self):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["version"] == "1.0.0"
        assert "services" in data

    def test_health_has_services(self):
        response = client.get("/api/health")
        data = response.json()
        services = data["services"]
        assert "emotion_detector" in services
        assert "rag_engine" in services


# ============================================
# Tests — Détection d'Émotions
# ============================================

class TestEmotionDetection:
    """Tests pour /api/emotion."""

    def test_emotion_fear(self):
        response = client.post(
            "/api/emotion",
            json={"text": "I feel very anxious and stressed"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "emotion" in data
        assert "confidence" in data
        assert "emoji" in data
        assert isinstance(data["confidence"], (int, float))

    def test_emotion_joy(self):
        response = client.post(
            "/api/emotion",
            json={"text": "I am so happy and excited today!"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["emotion"] in ["joy", "joie", "Joie 😊"]

    def test_emotion_sadness(self):
        response = client.post(
            "/api/emotion",
            json={"text": "I feel sad and lonely"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "emotion" in data

    def test_emotion_empty_text_rejected(self):
        response = client.post(
            "/api/emotion",
            json={"text": ""}
        )
        assert response.status_code == 422  # Validation error

    def test_emotion_missing_text_rejected(self):
        response = client.post(
            "/api/emotion",
            json={}
        )
        assert response.status_code == 422


# ============================================
# Tests — Génération de Quêtes
# ============================================

class TestQuestGeneration:
    """Tests pour /api/quest/generate (format v2)."""

    def test_quest_fear(self):
        response = client.post(
            "/api/quest/generate",
            json={"emotion": "fear", "player_level": 1}
        )
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "title" in data
        assert "steps" in data
        assert "reward" in data
        assert "difficulty" in data
        assert data["emotion_target"] == "fear"
        # Fear → difficulté 1
        assert data["difficulty"] == 1

    def test_quest_joy(self):
        response = client.post(
            "/api/quest/generate",
            json={"emotion": "joy", "player_level": 5}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["emotion_target"] == "joy"
        assert data["difficulty"] == 4
        assert len(data["steps"]) >= 3
        assert data["reward"]["xp"] > 0

    def test_quest_has_valid_steps(self):
        response = client.post(
            "/api/quest/generate",
            json={"emotion": "sadness", "player_level": 2}
        )
        data = response.json()
        for step in data["steps"]:
            assert "step_num" in step
            assert "instruction" in step
            assert "duration_seconds" in step
            assert step["duration_seconds"] > 0


# ============================================
# Tests — Chat Mentor RAG
# ============================================

class TestChatMentor:
    """Tests pour /api/chat/mentor."""

    def test_chat_basic(self):
        response = client.post(
            "/api/chat/mentor",
            json={
                "message": "Je me sens stressé",
                "emotion": "fear",
                "history": []
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert "technique_used" in data
        assert len(data["reply"]) > 0

    def test_chat_with_history(self):
        response = client.post(
            "/api/chat/mentor",
            json={
                "message": "Que me recommandes-tu ?",
                "emotion": "sadness",
                "history": [
                    {"role": "user", "content": "Je suis triste"},
                    {"role": "assistant", "content": "Je comprends..."},
                ]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data

    def test_chat_empty_message_handled(self):
        response = client.post(
            "/api/chat/mentor",
            json={
                "message": "",
                "emotion": "joy",
                "history": []
            }
        )
        # Peut retourner 200 avec fallback ou 400
        assert response.status_code in [200, 400, 422]


# ============================================
# Tests — Sessions
# ============================================

class TestSessions:
    """Tests pour /api/session et /api/report."""

    def test_save_session(self):
        response = client.post(
            "/api/session",
            json={
                "player_id": "test_player",
                "text_snippet": "Je me sens bien",
                "emotion": "joy",
                "confidence": 0.95,
                "quest_completed": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "session_id" in data

    def test_get_report(self):
        # D'abord sauvegarder une session
        client.post("/api/session", json={
            "player_id": "test_report",
            "text_snippet": "test",
            "emotion": "joy",
            "confidence": 0.9,
            "quest_completed": False,
        })
        response = client.get("/api/report/test_report")
        assert response.status_code == 200
        data = response.json()
        assert "timeline" in data
        assert "wellbeing_score" in data
        assert "quests_stats" in data
        assert 0 <= data["wellbeing_score"] <= 100

    def test_report_unknown_player(self):
        response = client.get("/api/report/unknown_xyz_999")
        assert response.status_code == 200
        data = response.json()
        assert data["wellbeing_score"] == 50  # Default


# ============================================
# Tests — SHAP
# ============================================

class TestShap:
    """Tests pour /api/shap/explain."""

    def test_shap_explain(self):
        response = client.post(
            "/api/shap/explain",
            json={"text": "Je suis très triste", "emotion": "sadness"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "top_words" in data
        assert "explanation" in data

    def test_shap_empty_text(self):
        response = client.post(
            "/api/shap/explain",
            json={"text": "", "emotion": "joy"}
        )
        assert response.status_code == 400


# ============================================
# Tests — Robustesse
# ============================================

class TestRobustness:
    """Tests de robustesse — inputs bizarres."""

    def test_emotion_very_long_text(self):
        long_text = "stress " * 500
        response = client.post("/api/emotion", json={"text": long_text})
        assert response.status_code == 200

    def test_emotion_special_characters(self):
        response = client.post(
            "/api/emotion",
            json={"text": "🔥😭💀 <script>alert('xss')</script> DROP TABLE;"}
        )
        assert response.status_code == 200

    def test_quest_invalid_emotion(self):
        response = client.post(
            "/api/quest/generate",
            json={"emotion": "nonexistent", "player_level": 1}
        )
        # Should use fallback (joy)
        assert response.status_code == 200

    def test_quest_negative_level(self):
        response = client.post(
            "/api/quest/generate",
            json={"emotion": "fear", "player_level": -1}
        )
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
