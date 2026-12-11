import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_samples_endpoint():
    """Verify that sample audio list returns multi-lingual datasets."""
    response = client.get("/api/v1/samples")
    assert response.status_code == 200
    samples = response.json()
    assert len(samples) > 0
    # Verify languages represented
    languages = [s["language"].lower() for s in samples]
    assert any("telugu" in l for l in languages)
    assert any("hindi" in l for l in languages)
    assert any("tamil" in l for l in languages)

def test_voice_processing_telugu_bamboo_basket():
    """Test Telugu voice processing, transcription, and structured entity extraction."""
    payload = {
        "sample_key": "telugu_bamboobasket"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["detected_language"].lower() == "telugu"
    assert data["language_code"] == "te-IN"
    # Original native transcript preserved
    assert "బుట్ట" in data["original_transcript"] or "వెదురు" in data["original_transcript"]
    # Faithful English translation
    assert "bamboo basket" in data["english_translation"].lower() or "basket" in data["english_translation"].lower()
    
    # Structured facts extracted
    facts = data["facts"]
    assert facts["category"].lower() == "basket"
    assert facts["material"].lower() == "bamboo"
    assert facts["dimensions"] is not None
    assert facts["crafting_time"] is not None

def test_voice_processing_hindi_pot():
    """Test Hindi voice processing and translation."""
    payload = {
        "sample_key": "hindi_pot"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["detected_language"].lower() == "hindi"
    assert data["language_code"] == "hi-IN"
    assert len(data["original_transcript"]) > 0
    assert len(data["english_translation"]) > 0
    assert data["facts"]["category"].lower() == "pot"

def test_voice_processing_tamil_shawl():
    """Test Tamil voice processing and translation."""
    payload = {
        "sample_key": "tamil_shawl"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["detected_language"].lower() == "tamil"
    assert data["language_code"] == "ta-IN"
    assert data["facts"]["category"].lower() == "shawl"

def test_voice_processing_kannada_toy():
    """Test Kannada voice processing."""
    payload = {
        "sample_key": "kannada_toy"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["detected_language"].lower() == "kannada"
    assert data["facts"]["category"].lower() == "toy"

def test_voice_processing_malayalam_bag():
    """Test Malayalam voice processing."""
    payload = {
        "sample_key": "malayalam_jutebag"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["detected_language"].lower() == "malayalam"
    assert data["facts"]["category"].lower() == "bag"

def test_multilingual_auto_cataloger_bilingual_seo():
    """Verify that regional voice notes generate SEO-friendly descriptions in both English and Hindi."""
    payload = {
        "sample_key": "telugu_bamboobasket"
    }
    response = client.post("/api/v1/voice/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    # 1. English SEO description generated
    assert data["seo_description_english"] is not None
    assert "handcrafted" in data["seo_description_english"].lower() or "bamboo" in data["seo_description_english"].lower()
    
    # 2. Hindi SEO description generated
    assert data["seo_description_hindi"] is not None
    assert any(term in data["seo_description_hindi"] for term in ["उत्पाद", "कारीगर", "हस्तनिर्मित", "पारंपरिक", "टोकरी"])
    
    # 3. Bilingual SEO discoverability tags
    assert len(data["seo_tags"]) >= 4
    assert any("basket" in t.lower() or "bamboo" in t.lower() for t in data["seo_tags"])
