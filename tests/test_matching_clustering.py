import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ai_matching_explainability():
    """Verify that matching engine produces explainable multi-factor scores and ranks artisans logically."""
    payload = {
        "buyer_id": "buyer_test",
        "buyer_name": "Retail Corp",
        "product_query": "Need 500 handmade bamboo baskets under ₹1,500/unit",
        "category": "Basket",
        "quantity_required": 500,
        "max_unit_budget": 1500.0,
        "preferred_location": "Andhra Pradesh",
        "required_timeline_days": 30,
        "material_preference": "Bamboo"
    }

    response = client.post("/api/v1/matching/match-artisans", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["total_artisans_evaluated"] >= 4
    matches = data["individual_matches"]
    assert len(matches) > 0

    # Top match should be bamboo artisan in Andhra Pradesh
    top_match = matches[0]
    assert "bamboo" in top_match["craft"].lower() or "basket" in top_match["craft"].lower()
    
    # Assert explainable sub-scores exist and are within 0-100
    scores = top_match["scores"]
    assert 0 <= scores["product_similarity_score"] <= 100
    assert 0 <= scores["price_compatibility_score"] <= 100
    assert 0 <= scores["capacity_score"] <= 100
    assert 0 <= scores["location_score"] <= 100
    assert 0 <= scores["overall_match_score"] <= 100
    
    # Check explanation summary is informative
    assert len(scores["explanation_summary"]) > 20
    assert len(scores["key_strengths"]) > 0

def test_collaborative_capacity_clustering():
    """Verify capacity pooling clusters multiple artisans when bulk quantity exceeds individual capacity."""
    payload = {
        "buyer_id": "buyer_test",
        "buyer_name": "FabIndia Sourcing",
        "product_query": "Bulk order 500 handmade bamboo baskets",
        "category": "Basket",
        "quantity_required": 500,
        "max_unit_budget": 1500.0,
        "preferred_location": "Andhra Pradesh",
        "required_timeline_days": 30
    }

    response = client.post("/api/v1/matching/match-artisans", json=payload)
    assert response.status_code == 200
    data = response.json()

    clusters = data["recommended_clusters"]
    assert len(clusters) > 0
    
    cluster = clusters[0]
    assert cluster["total_cluster_capacity"] >= 300
    assert len(cluster["members"]) >= 2
    assert cluster["blended_unit_price"] > 0
    assert "Cluster" in cluster["cluster_name"] or "Artisans" in cluster["cluster_name"]
    assert len(cluster["cluster_explanation"]) > 20

def test_direct_contact_inquiry():
    """Verify buyer can submit direct contact inquiry to an artisan."""
    inquiry_payload = {
        "buyer_id": "buyer_test_01",
        "buyer_name": "Heritage Retailers",
        "buyer_email": "sourcing@heritageretail.com",
        "buyer_phone": "+91 98111 22233",
        "artisan_id": "art_001",
        "artisan_name": "Rameshwaram Naidu",
        "product_name": "Handmade Bamboo Storage Basket",
        "quantity": 500,
        "proposed_unit_price": 850.0,
        "message": "We would like to order 500 baskets for delivery within 30 days."
    }

    response = client.post("/api/v1/contact/inquire", json=inquiry_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry_id"] is not None
    assert data["status"] == "Pending Artisan Consent"
