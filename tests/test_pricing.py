import base64
import pytest
from io import BytesIO
from fastapi.testclient import TestClient

# Mock an image (1x1 red pixel) encoded in base64 to test visual pipeline
def get_mock_image_base64() -> str:
    try:
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='red')
        buffered = BytesIO()
        img.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode()
    except ImportError:
        # Simple plain base64 placeholder if PIL is not installed
        return "R0lGODlhAQABAIAAAAUEBAAAACwAAAAAAQABAAACAkQBADs="

# Import FastAPI app to run tests
try:
    from app.main import app
    client = TestClient(app)
except ImportError as e:
    import sys
    import os
    # Add root folder to python path in case it is run from subfolder
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from app.main import app
    client = TestClient(app)


def test_gui_endpoint():
    """Verify that the home page returns the HTML GUI portal."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "TIRTHA" in response.text or "Artisan" in response.text




def test_health_check_endpoint():
    """Verify that the health check endpoint returns JSON capability info."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "capabilities" in data
    assert "pytorch_visual_embedding" in data["capabilities"]


def test_pricing_calculation_standard():
    """Test standard pricing calculations with similarity matching matching 'Saree'."""
    payload = {
        "category": "Saree",
        "material": "Silk",
        "craftsmanship_level": "High",
        "region_origin": "Banaras",
        "material_cost": 2000.0,
        "labor_hours": 32.0,
        "target_daily_wage": 500.0,
        "overhead_cost": 200.0,
        "description": "Premium silk saree with floral designs",
        "image_base64": get_mock_image_base64()
    }

    response = client.post("/api/v1/pricing/recommend", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    
    # Assert primary price fields exist
    assert "floor_price" in data
    assert "recommended_price" in data
    assert "ceiling_price" in data
    assert "confidence_score" in data
    
    # Assert cost calculations are mathematically sound:
    # Labor Cost = 32 hours * (500 daily wage / 8 hours) = 32 * 62.5 = 2000 INR
    # Total Cost = Material (2000) + Labor (2000) + Overhead (200) = 4200 INR
    # Floor Price = Total Cost * 1.10 = 4620 INR
    cost_breakdown = data["cost_breakdown"]
    assert cost_breakdown["material_cost"] == 2000.0
    assert cost_breakdown["labor_cost"] == 2000.0
    assert cost_breakdown["total_cost"] == 4200.0
    assert data["floor_price"] == 4620.0
    
    # Assert Recommended is higher or equal to floor
    assert data["recommended_price"] >= data["floor_price"]
    assert data["ceiling_price"] > data["recommended_price"]
    
    # Explanations verification
    assert "explanations" in data
    assert "en" in data["explanations"]
    assert "hi" in data["explanations"]
    
    # Check visual breakdown contains step cards
    visual_cards = data["explanations"]["visual_breakdown"]
    assert len(visual_cards) == 4
    assert any(card["key"] == "net_profit" for card in visual_cards)


def test_pricing_calculation_cold_start():
    """Verify system handles cold-start gracefully when category has no matches."""
    payload = {
        "category": "AlienArtifact",
        "material": "UnknownMetals",
        "craftsmanship_level": "Medium",
        "material_cost": 1000.0,
        "labor_hours": 10.0,
        "target_daily_wage": 400.0,
        "overhead_cost": 100.0
    }

    response = client.post("/api/v1/pricing/recommend", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    
    # Assert mathematical fallback runs:
    # Labor Cost = 10 * 50 = 500 INR
    # Total Cost = 1000 + 500 + 100 = 1600 INR
    # Floor Price = 1600 * 1.10 = 1760 INR
    # Recommended Price (fallback 25% markup) = 1600 * 1.25 = 2000 INR
    assert data["floor_price"] == 1760.0
    assert data["recommended_price"] == 2000.0
    assert data["cost_breakdown"]["profit_margin_percentage"] == 20.0
    assert data["cost_breakdown"]["markup_percentage"] == 25.0
    
    # Confidence score should be low because of cold start
    assert data["confidence_score"] <= 60.0
    
    # Explanations check
    assert "Hindi explanation" or "मुनाफा" in data["explanations"]["hi"]


def test_pricing_validation_errors():
    """Verify validation handles incorrect data inputs correctly."""
    # Negative labor_hours or material_cost should trigger Pydantic validation error (422)
    bad_payload = {
        "category": "Saree",
        "material": "Silk",
        "material_cost": -10.0,
        "labor_hours": 0.0
    }
    response = client.post("/api/v1/pricing/recommend", json=bad_payload)
    assert response.status_code == 422


def test_pricing_margin_vs_markup_formulas():
    """Verify Profit Margin = (Profit / Selling Price)*100 and Markup = (Profit / Total Cost)*100."""
    payload = {
        "category": "Basket",
        "material": "Bamboo",
        "material_cost": 250.0,
        "labor_hours": 24.0,
        "target_daily_wage": 500.0,
        "overhead_cost": 50.0
    }
    response = client.post("/api/v1/pricing/recommend", json=payload)
    assert response.status_code == 200
    data = response.json()
    cb = data["cost_breakdown"]
    rec = data["recommended_price"]
    total_cost = cb["total_cost"]
    profit = cb["profit_margin_at_recommended"]

    assert round(rec - total_cost, 2) == round(profit, 2)
    assert cb["profit_margin_percentage"] == round((profit / rec) * 100, 2)
    assert cb["markup_percentage"] == round((profit / total_cost) * 100, 2)
    assert cb["markup_percentage"] != cb["profit_margin_percentage"]


def test_image_enhance_file_validation_rejects_non_image():
    """Verify /api/v1/image/enhance-file rejects non-image uploads with HTTP 400."""
    response = client.post(
        "/api/v1/image/enhance-file",
        files={"file": ("not_an_image.txt", b"hello world", "text/plain")},
    )
    assert response.status_code == 400


def test_pricing_edge_cases_zero_decimal_large_and_explanation():
    """Verify pricing rejects zero/negative material/labor with 422 and computes decimal/large inputs consistently."""
    invalid_cases = [
        {"category": "Basket", "material": "Bamboo", "material_cost": 0.0, "labor_hours": 0.0, "overhead_cost": 0.0},
        {"category": "Basket", "material": "Bamboo", "material_cost": -50.0, "labor_hours": 5.0, "overhead_cost": 0.0},
    ]
    for bad in invalid_cases:
        assert client.post("/api/v1/pricing/recommend", json=bad).status_code == 422

    valid_cases = [
        {"category": "Basket", "material": "Bamboo", "material_cost": 123.45, "labor_hours": 7.5, "overhead_cost": 19.99},
        {"category": "Saree", "material": "Silk", "material_cost": 50000.0, "labor_hours": 200.0, "overhead_cost": 1500.0},
    ]
    for payload in valid_cases:
        res = client.post("/api/v1/pricing/recommend", json=payload)
        assert res.status_code == 200
        d = res.json()
        cb = d["cost_breakdown"]
        rec = d["recommended_price"]
        total_cost = cb["total_cost"]
        profit = cb["profit_margin_at_recommended"]
        assert round(rec - total_cost, 2) == round(profit, 2)
        if rec > 0:
            assert cb["profit_margin_percentage"] == round((profit / rec) * 100, 2)
        if total_cost > 0:
            assert cb["markup_percentage"] == round((profit / total_cost) * 100, 2)
        assert f"{round(rec)}" in d["explanations"]["en"] or f"₹{round(rec):,}" in d["explanations"]["en"]


def test_centralized_pricing_example_and_passport_verification():
    """Verify exact Fair-Price formula example (11.76% margin vs 13.33% markup) and Craft Passport tamper detection."""
    from app.services.pricing_engine import PricingEngine

    metrics = PricingEngine.compute_pricing_metrics(
        material_cost=250.0,
        labor_cost=500.0,
        other_costs=0.0,
        selling_price=850.0,
    )
    assert metrics["total_cost"] == 750.0
    assert metrics["profit"] == 100.0
    assert metrics["profit_margin_percentage"] == 11.76
    assert metrics["markup_percentage"] == 13.33
    assert metrics["floor_price"] == 825.0

    # Craft Passport canonical hash + tamper detection
    record = {"title": "Bamboo Basket", "category": "Basket", "material": "Bamboo", "price": "₹850"}
    gen = client.post("/api/v1/passport/hash", json=record)
    assert gen.status_code == 200
    gen_data = gen.json()
    assert gen_data["sha256_hash"].startswith("0x") and len(gen_data["sha256_hash"]) == 66
    assert gen_data["on_chain_status"] == "UNAVAILABLE"

    ver_ok = client.post("/api/v1/passport/verify", json={"expected_hash": gen_data["sha256_hash"], "record": record})
    assert ver_ok.status_code == 200
    assert ver_ok.json()["verified"] is True
    assert ver_ok.json()["local_status"] == "VERIFIED"

    tampered = dict(record, price="₹950")
    ver_bad = client.post("/api/v1/passport/verify", json={"expected_hash": gen_data["sha256_hash"], "record": tampered})
    assert ver_bad.status_code == 200
    assert ver_bad.json()["verified"] is False
    assert ver_bad.json()["local_status"] == "TAMPER_DETECTED"

    # Nested objects & arrays + key-order independence
    nested_a = {"product": {"title": "Pot", "tags": ["clay", "eco"]}, "provenance": {"state": "AP", "gps": [16.5, 80.6]}}
    nested_b = {"provenance": {"gps": [16.5, 80.6], "state": "AP"}, "product": {"tags": ["clay", "eco"], "title": "Pot"}}
    h_a = client.post("/api/v1/passport/hash", json=nested_a).json()["sha256_hash"]
    h_b = client.post("/api/v1/passport/hash", json=nested_b).json()["sha256_hash"]
    assert h_a == h_b

    # Missing/extra field changes hash & invalid verify payload returns 400
    nested_extra = {"provenance": {"gps": [16.5, 80.6], "state": "AP"}, "product": {"tags": ["clay", "eco"], "title": "Pot"}, "extra": True}
    assert client.post("/api/v1/passport/verify", json={"expected_hash": h_a, "record": nested_extra}).json()["verified"] is False
    assert client.post("/api/v1/passport/verify", json={"expected_hash": ""}).status_code == 400
