import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_chat_copilot_english_inquiry():
    """Verify chatbot answers artisan questions in English with suggestions."""
    response = client.post("/api/v1/chat", json={
        "messages": [
            {"role": "user", "content": "How is the living wage floor calculated for my bamboo basket?"}
        ],
        "language": "en",
        "synthesize_speech": False
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["reply"]) > 20
    assert len(data["suggested_actions"]) > 0
    assert "Groq" in data["provider"] or "TIRTHA" in data["provider"]

def test_chat_copilot_hindi_inquiry():
    """Verify chatbot answers artisan questions in Hindi."""
    response = client.post("/api/v1/chat", json={
        "messages": [
            {"role": "user", "content": "पीएम विश्वकर्मा योजना के तहत कारीगरों को क्या लाभ मिलते हैं?"}
        ],
        "language": "hi",
        "synthesize_speech": False
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["reply"]) > 20

def test_chat_copilot_with_tts_speech():
    """Verify chatbot generates voice audio using Sarvam bulbul:v3 when synthesize_speech is True."""
    response = client.post("/api/v1/chat", json={
        "messages": [
            {"role": "user", "content": "What is TIRTHA?"}
        ],
        "language": "en",
        "synthesize_speech": True
    })
    assert response.status_code == 200
    data = response.json()
    assert data["audio_base64"] is not None
    assert data["audio_base64"].startswith("data:audio/")


def test_chat_copilot_hearassist_deaf_schemes():
    """Verify chatbot uses HearAssist Hub data when asked about deaf/hearing-impaired schemes."""
    response = client.post("/api/v1/chat", json={
        "messages": [
            {"role": "user", "content": "What government schemes exist for deaf artisans in HearAssist?"}
        ],
        "language": "en",
        "synthesize_speech": False
    })
    assert response.status_code == 200
    reply = response.json()["reply"]
    assert any(term in reply for term in ["UDID", "ADIP", "NHFDC", "NDFDC", "SCPwD", "ISLRTC"])


def test_chat_copilot_hearassist_context_mode():
    """Verify chatbot prioritizes HearAssist Hub pathways & schemes when context='hearassist'."""
    response = client.post("/api/v1/chat", json={
        "messages": [
            {"role": "user", "content": "Which government schemes and craft learning resources can help me?"}
        ],
        "language": "en",
        "synthesize_speech": False,
        "context": "hearassist"
    })
    assert response.status_code == 200
    reply = response.json()["reply"]
    assert any(term in reply for term in ["UDID", "ADIP", "NHFDC", "NDFDC", "SCPwD", "ISLRTC"])
