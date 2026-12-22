from fastapi.testclient import TestClient

from app.db import usage as usage_db
from app.main import app
from app.services.routing import routing_service


def test_chat_saves_usage(tmp_path, monkeypatch):
    monkeypatch.setattr(usage_db, "DB_PATH", tmp_path / "test.db")

    async def fake_generate(**kwargs):
        return {
            "provider": "gemini",
            "model": "test-model",
            "content": "Hello!",
            "usage": {
                "prompt_tokens": 5,
                "completion_tokens": 3,
                "total_tokens": 8,
            },
            "requested_provider": "auto",
            "strategy": "cost",
            "fallback_used": False,
            "fallback_from": None,
        }

    monkeypatch.setattr(routing_service, "generate", fake_generate)

    with TestClient(app) as client:
        response = client.post("/api/v1/chat/", json={
            "provider": "auto",
            "strategy": "cost",
            "messages": [{"role": "user", "content": "Hello!"}],
        })

        assert response.status_code == 200

        history = client.get("/api/v1/usage/")
        assert history.status_code == 200

        rows = history.json()
        assert len(rows) == 1
        assert rows[0]["provider"] == "gemini"
        assert rows[0]["total_tokens"] == 8
