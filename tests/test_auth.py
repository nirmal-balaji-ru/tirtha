from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_auth_status_endpoint():
    res = client.get("/api/v1/auth/status")
    assert res.status_code == 200
    data = res.json()
    assert "supabase_configured" in data
    assert "supported_methods" in data
    assert "email_password" in data["supported_methods"]


def test_auth_signup_login_me_flow():
    signup_res = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "deaf.artisan@tirtha.in",
            "password": "password123",
            "full_name": "Rameshwaram Naidu",
            "role": "hearassist_artisan",
            "craft_category": "Basket",
        },
    )
    assert signup_res.status_code == 200
    sdata = signup_res.json()
    assert sdata["success"] is True
    assert sdata["user"]["role"] == "hearassist_artisan"
    assert sdata["user"]["is_deaf_artisan"] is True
    token = sdata["access_token"]
    assert token

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "deaf.artisan@tirtha.in"

    unauth_res = client.get("/api/v1/auth/me")
    assert unauth_res.status_code == 401

    logout_res = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_res.status_code == 200
    assert logout_res.json()["success"] is True

    after_logout_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert after_logout_res.status_code == 401
