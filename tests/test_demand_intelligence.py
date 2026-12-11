import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_demand_intelligence_endpoint():
    """Verify Demand Intelligence computes surging trends, volume metrics, and production advice."""
    response = client.get("/api/v1/demand/insights")
    assert response.status_code == 200
    data = response.json()

    assert data["total_bulk_requirements_analyzed"] > 0
    assert data["total_volume_units_demanded"] > 1000
    assert data["total_estimated_market_value_inr"] > 1000000

    trends = data["top_surging_trends"]
    assert len(trends) > 0
    
    # Assert bamboo craft surge is highlighted
    bamboo_trend = next((t for t in trends if "bamboo" in t["category"].lower()), None)
    assert bamboo_trend is not None
    assert bamboo_trend["growth_rate_percentage"] >= 200.0
    assert len(bamboo_trend["artisan_production_advice"]) > 10

    # Assert categories breakdown
    breakdown = data["craft_category_breakdown"]
    assert len(breakdown) > 0
    assert len(data["market_takeaways"]) > 0
