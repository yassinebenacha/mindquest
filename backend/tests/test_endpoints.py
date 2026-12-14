"""
MindQuest — tests des endpoints non couverts par test_api.py :
/api/analyze, /api/quest (v1), /api/chat, /api/session/{id},
/api/explain/{id}, et le calcul du rapport médecin.

Tout tourne hors ligne (voir conftest.py).
"""

import json

import pytest
from fastapi.testclient import TestClient

import main
from emotion_detector import emotion_detector

client = TestClient(main.app)

EMOTIONS = {"sadness", "joy", "love", "anger", "fear", "surprise"}


# ============================================
# /api/analyze
# ============================================

class TestAnalyze:

    def test_returns_all_six_emotions_sorted(self):
        response = client.post("/api/analyze", json={"text": "I feel so sad today"})
        assert response.status_code == 200
        data = response.json()
        assert data["dominant_emotion"] == "sadness"
        assert 0.0 <= data["confidence"] <= 1.0
        assert {e["emotion"] for e in data["all_emotions"]} == EMOTIONS
        scores = [e["score"] for e in data["all_emotions"]]
        assert scores == sorted(scores, reverse=True)

    def test_empty_text_rejected(self):
        response = client.post("/api/analyze", json={"text": ""})
        assert response.status_code == 422

    def test_model_unavailable_returns_503(self, monkeypatch):
        def broken_load():
            raise RuntimeError("model download failed")

        monkeypatch.setattr(emotion_detector, "_pipeline", None)
        monkeypatch.setattr(emotion_detector, "_load_model", broken_load)
        response = client.post("/api/analyze", json={"text": "hello"})
        assert response.status_code == 503

    def test_emotion_endpoint_also_returns_503(self, monkeypatch):
        def broken_load():
            raise RuntimeError("model download failed")

        monkeypatch.setattr(emotion_detector, "_pipeline", None)
        monkeypatch.setattr(emotion_detector, "_load_model", broken_load)
        response = client.post("/api/emotion", json={"text": "hello"})
        assert response.status_code == 503

    def test_emotion_endpoint_french_label(self):
        response = client.post("/api/emotion", json={"text": "I am so angry"})
        assert response.status_code == 200
        data = response.json()
        assert data["emotion"] == "anger"
        assert data["emotion_fr"]
        assert set(data["all_scores"]) == EMOTIONS


# ============================================
# /api/quest (format v1)
# ============================================

class TestQuestV1:

    @pytest.mark.parametrize("emotion", sorted(EMOTIONS))
    def test_fallback_quest_for_each_emotion(self, emotion):
        response = client.post("/api/quest", json={"emotion": emotion, "player_level": 2})
        assert response.status_code == 200
        data = response.json()
        assert data["target_emotion"] == emotion
        assert data["xp_reward"] >= 10
        assert [s["order"] for s in data["steps"]] == list(range(1, len(data["steps"]) + 1))

    def test_unknown_emotion_rejected(self):
        response = client.post("/api/quest", json={"emotion": "boredom"})
        assert response.status_code == 422

    def test_level_below_one_rejected(self):
        response = client.post("/api/quest", json={"emotion": "joy", "player_level": 0})
        assert response.status_code == 422


# ============================================
# /api/quest/generate (cache)
# ============================================

class TestQuestV2Cache:

    def test_same_emotion_and_level_hits_cache(self):
        first = client.post("/api/quest/generate", json={"emotion": "anger", "player_level": 3}).json()
        second = client.post("/api/quest/generate", json={"emotion": "anger", "player_level": 3}).json()
        assert first["id"] == second["id"]

    def test_different_level_generates_new_quest(self):
        first = client.post("/api/quest/generate", json={"emotion": "anger", "player_level": 3}).json()
        other = client.post("/api/quest/generate", json={"emotion": "anger", "player_level": 4}).json()
        assert first["id"] != other["id"]


# ============================================
# /api/chat, /api/session/{id}, /api/explain/{id}
# ============================================

class TestChatSessionFlow:

    def test_chat_creates_session_with_quest(self):
        response = client.post("/api/chat", json={"message": "I feel anxious about tomorrow"})
        assert response.status_code == 200
        data = response.json()
        assert data["reply"]
        assert data["emotion"]["dominant_emotion"] == "fear"
        # Confiance > 0.5 → une quête est proposée
        assert data["quest"] is not None
        assert data["quest"]["target_emotion"] == "fear"
        assert len(data["rag_context"]) <= 3
        assert data["session_id"] in main.sessions

    def test_chat_low_confidence_has_no_quest(self):
        response = client.post("/api/chat", json={"message": "nothing special"})
        assert response.status_code == 200
        assert response.json()["quest"] is None

    def test_chat_reuses_given_session(self):
        first = client.post("/api/chat", json={"message": "I am happy"}).json()
        sid = first["session_id"]
        client.post("/api/chat", json={"message": "I am sad", "session_id": sid})
        session = client.get(f"/api/session/{sid}").json()
        assert len(session["messages"]) == 4
        assert [e["emotion"] for e in session["emotion_history"]] == ["joy", "sadness"]

    def test_chat_empty_message_rejected(self):
        response = client.post("/api/chat", json={"message": ""})
        assert response.status_code == 422

    def test_unknown_session_404(self):
        assert client.get("/api/session/does-not-exist").status_code == 404

    def test_explain_unknown_session_404(self):
        assert client.get("/api/explain/does-not-exist").status_code == 404

    def test_explain_last_message(self):
        sid = client.post("/api/chat", json={"message": "I feel so lonely"}).json()["session_id"]
        response = client.get(f"/api/explain/{sid}")
        assert response.status_code == 200
        data = response.json()
        assert data["text"] == "I feel so lonely"
        assert data["predicted_emotion"] == "sadness"
        assert data["explanation_text"]


# ============================================
# /api/session + /api/report
# ============================================

class TestReport:

    def _save(self, player, emotion, completed):
        response = client.post("/api/session", json={
            "player_id": player,
            "text_snippet": f"je ressens {emotion}",
            "emotion": emotion,
            "confidence": 0.9,
            "quest_completed": completed,
        })
        assert response.status_code == 200

    def test_sessions_written_to_isolated_file(self, tmp_path):
        self._save("p1", "joy", True)
        assert main.SESSIONS_FILE == tmp_path / "sessions.json"
        assert main.SESSIONS_FILE.exists()

    def test_wellbeing_score_and_quest_stats(self):
        self._save("p2", "joy", True)   # +20 +5
        self._save("p2", "fear", False)  # -10
        self._save("other", "anger", False)  # autre joueur, ignoré
        data = client.get("/api/report/p2").json()
        assert data["wellbeing_score"] == 65
        assert data["quests_stats"] == {"completed": 1, "total": 2}
        assert len(data["timeline"]) == 2

    def test_wellbeing_score_is_clamped(self):
        for _ in range(10):
            self._save("p3", "fear", False)
        assert client.get("/api/report/p3").json()["wellbeing_score"] == 0

    def test_long_snippet_is_truncated(self):
        client.post("/api/session", json={"player_id": "p4", "text_snippet": "x" * 500})
        saved = json.loads(main.SESSIONS_FILE.read_text(encoding="utf-8"))
        assert len(saved) == 1
        assert len(saved[0]["text_snippet"]) == 100
