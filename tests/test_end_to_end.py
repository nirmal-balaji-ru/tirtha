import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_full_artisan_buyer_master_journey():
    """
    Comprehensive End-to-End Master Workflow Test:
    Artisan Telugu Voice + Photo -> STT -> Language -> Translation -> Fact Extraction -> 
    Image Studio -> Auto-Catalog -> Fair Pricing -> Publish -> B2B Requirement -> AI Match -> Explainability -> Contact.
    """
    # -------------------------------------------------------------
    # PART 1: ARTISAN CREATION JOURNEY
    # -------------------------------------------------------------
    
    # 1. Voice Input & STT & Translation
    voice_resp = client.post("/api/v1/voice/process", json={"sample_key": "telugu_bamboobasket"})
    assert voice_resp.status_code == 200
    voice_data = voice_resp.json()
    
    assert voice_data["detected_language"].lower() == "telugu"
    assert "బుట్ట" in voice_data["original_transcript"]
    assert "bamboo basket" in voice_data["english_translation"].lower()
    
    facts = voice_data["facts"]
    assert facts["category"].lower() == "basket"
    assert facts["material"].lower() == "bamboo"

    # 2. Image Studio Enhancement
    from PIL import Image
    import io, base64
    test_img = Image.new("RGB", (300, 300), color=(160, 100, 50))
    buf = io.BytesIO()
    test_img.save(buf, format="JPEG")
    b64_in = f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"

    img_resp = client.post("/api/v1/image/enhance", json={"image_base64": b64_in})
    assert img_resp.status_code == 200
    img_data = img_resp.json()
    assert img_data["canvas_dimensions"] == [1080, 1080]
    enhanced_b64 = img_data["enhanced_image_base64"]

    # 3. Dynamic Fair-Price Assistant
    price_resp = client.post("/api/v1/pricing/recommend", json={
        "category": facts["category"],
        "material": facts["material"],
        "material_cost": facts["estimated_material_cost"],
        "labor_hours": facts["estimated_labor_hours"],
        "target_daily_wage": 500.0,
        "craftsmanship_level": "High"
    })
    assert price_resp.status_code == 200
    price_data = price_resp.json()
    assert price_data["recommended_price"] >= price_data["floor_price"]
    assert price_data["ceiling_price"] > price_data["recommended_price"]
    assert "en" in price_data["explanations"]

    # 4. AI Auto-Cataloger Generation
    catalog_resp = client.post("/api/v1/catalog/generate", json={
        "artisan_id": "art_001",
        "product_name": "Handmade Bamboo Storage Basket",
        "original_transcript": voice_data["original_transcript"],
        "english_translation": voice_data["english_translation"],
        "language": "telugu",
        "facts": facts,
        "enhanced_image_url": enhanced_b64,
        "price_min": price_data["floor_price"],
        "price_recommended": price_data["recommended_price"],
        "price_max": price_data["ceiling_price"]
    })
    assert catalog_resp.status_code == 200
    catalog_item = catalog_resp.json()
    assert catalog_item["product_name"] == "Handmade Bamboo Storage Basket"

    # 5. Artisan Confirmation & Publish to Marketplace
    pub_resp = client.post("/api/v1/products", json=catalog_item)
    assert pub_resp.status_code == 200
    published_prod = pub_resp.json()
    assert published_prod["id"] == catalog_item["id"]

    # Verify product is discoverable in marketplace
    mkt_resp = client.get("/api/v1/products?category=Basket")
    assert mkt_resp.status_code == 200
    prods = mkt_resp.json()
    assert any(p["id"] == published_prod["id"] for p in prods)

    # -------------------------------------------------------------
    # PART 2: BUYER B2B DISCOVERY & MATCHING JOURNEY
    # -------------------------------------------------------------

    # 6. Buyer submits bulk requirement
    req_payload = {
        "buyer_id": "buyer_corporate_01",
        "buyer_name": "EcoRetail Sourcing Ltd",
        "product_query": "Need 500 handmade bamboo baskets under ₹1,500/unit",
        "category": "Basket",
        "quantity_required": 500,
        "max_unit_budget": 1500.0,
        "preferred_location": "Andhra Pradesh",
        "required_timeline_days": 30,
        "material_preference": "Bamboo"
    }
    
    # 7. AI Matching & Explainability
    match_resp = client.post("/api/v1/matching/match-artisans", json=req_payload)
    assert match_resp.status_code == 200
    match_data = match_resp.json()

    # Verify ranked artisans
    ranked = match_data["individual_matches"]
    assert len(ranked) >= 2
    top_artisan = ranked[0]
    assert top_artisan["artisan_id"] == "art_001" or "bamboo" in top_artisan["craft"].lower()
    assert top_artisan["scores"]["overall_match_score"] >= 75.0

    # Verify collaborative capacity pooling for 500 units
    clusters = match_data["recommended_clusters"]
    assert len(clusters) > 0
    top_cluster = clusters[0]
    assert top_cluster["total_cluster_capacity"] >= 300

    # 8. Direct Contact Inquiry
    inquiry_resp = client.post("/api/v1/contact/inquire", json={
        "buyer_id": "buyer_corporate_01",
        "buyer_name": "EcoRetail Sourcing Ltd",
        "buyer_email": "sourcing@ecoretail.in",
        "buyer_phone": "+91 98400 11223",
        "artisan_id": top_artisan["artisan_id"],
        "artisan_name": top_artisan["artisan_name"],
        "product_name": published_prod["product_name"],
        "quantity": 500,
        "proposed_unit_price": 850.0,
        "message": "We would like to place an order for 500 bamboo storage baskets."
    })
    assert inquiry_resp.status_code == 200
    inquiry_data = inquiry_resp.json()
    assert inquiry_data["status"] == "Pending Artisan Consent"

    # -------------------------------------------------------------
    # PART 3: DEMAND INTELLIGENCE AGGREGATION
    # -------------------------------------------------------------
    demand_resp = client.get("/api/v1/demand/insights")
    assert demand_resp.status_code == 200
    demand_data = demand_resp.json()
    assert len(demand_data["top_surging_trends"]) > 0
    assert any("Bamboo" in t["category"] for t in demand_data["top_surging_trends"])
