from fastapi.testclient import TestClient

import api

client = TestClient(api.app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_question_uses_agent(monkeypatch):
    async def fake_run_agent(question, matiere=None, niveau_serie=None):
        assert "Équation" in question
        assert matiere == "Mathématiques"
        return "Réponse de test"

    monkeypatch.setattr(api, "run_agent", fake_run_agent)
    response = client.post(
        "/api/questions",
        json={"question": "Équation du second degré", "matiere": "Mathématiques"},
    )
    assert response.status_code == 200
    assert response.json() == {"answer": "Réponse de test"}


def test_image_rejects_non_image():
    response = client.post(
        "/api/questions/image",
        data={"question": "Exercice"},
        files={"image": ("notes.txt", b"texte", "text/plain")},
    )
    assert response.status_code == 415


def test_audio_rejects_empty_file():
    response = client.post(
        "/api/questions/audio",
        data={"question": ""},
        files={"audio": ("vide.webm", b"", "audio/webm")},
    )
    assert response.status_code == 400


def test_image_uses_transcription(monkeypatch):
    monkeypatch.setattr(api.multimodal, "transcribe_image", lambda data, content_type: "Exercice transcrit")

    async def fake_run_agent(question, matiere=None, niveau_serie=None):
        assert "Exercice transcrit" in question
        return "Réponse image"

    monkeypatch.setattr(api, "run_agent", fake_run_agent)
    response = client.post(
        "/api/questions/image",
        data={"question": "Résous cet exercice"},
        files={"image": ("exercice.png", b"image", "image/png")},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "Réponse image"
    assert response.json()["extracted_text"] == "Exercice transcrit"


def test_audio_uses_transcription(monkeypatch):
    monkeypatch.setattr(api.multimodal, "transcribe_audio", lambda data: "Question vocalisée")

    async def fake_run_agent(question, matiere=None, niveau_serie=None):
        assert "Question vocalisée" in question
        return "Réponse vocale"

    monkeypatch.setattr(api, "run_agent", fake_run_agent)
    response = client.post(
        "/api/questions/audio",
        data={"question": ""},
        files={"audio": ("question.webm", b"audio", "audio/webm")},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "Réponse vocale"
    assert response.json()["extracted_text"] == "Question vocalisée"
