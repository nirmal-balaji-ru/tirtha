import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_tts_health_capability():
    """Verify that health check reports active TTS capabilities."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "text_to_speech_tts" in data["capabilities"]
    assert data["capabilities"]["text_to_speech_tts"] is True

def test_tts_english_synthesis():
    """Verify TTS synthesis for English text returns valid payload."""
    payload = {
        "text": "Handmade bamboo basket with eco-friendly natural finish.",
        "language_code": "en-IN",
        "speaker_gender": "female",
        "speech_rate": 1.0
    }
    response = client.post("/api/v1/voice/tts", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["language_code"] == "en-IN"
    assert data["source"] in ["pyttsx3_local", "sarvam_bulbul", "sarvam_bulbul_v3", "browser_web_speech", "indic_neural_tts"]

def test_tts_indic_languages():
    """Verify TTS synthesis handles regional Indian languages seamlessly."""
    for lang, sample in [("te-IN", "వెదురు బుట్ట సిఫార్సు ధర 850 రూపాయలు."),
                         ("hi-IN", "प्राकृतिक मिट्टी का मटका हस्तनिर्मित."),
                         ("ta-IN", "கைவினை மூங்கில் கூடை.")]:
        payload = {
            "text": sample,
            "language_code": lang,
            "speaker_gender": "female"
        }
        response = client.post("/api/v1/voice/tts", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["language_code"] == lang

def test_tts_empty_validation():
    """Verify TTS endpoint gracefully handles empty text input."""
    payload = {
        "text": "   ",
        "language_code": "en-IN"
    }
    response = client.post("/api/v1/voice/tts", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
