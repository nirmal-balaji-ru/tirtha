from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_hearassist_empowerment_endpoint():
    """Verify HearAssist Empowerment Hub returns all 5 craft pathways and deaf-focused government schemes."""
    response = client.get("/api/v1/hearassist/empowerment")
    assert response.status_code == 200
    data = response.json()

    pathways = data.get("craft_pathways", [])
    assert len(pathways) == 5
    pathway_ids = {p["id"] for p in pathways}
    assert pathway_ids == {"Basket", "Saree", "Pot", "Toy", "Bag"}

    for p in pathways:
        assert len(p["stages"]) == 4
        assert len(p["resources"]) >= 2
        for r in p["resources"]:
            assert r["url"].startswith("https://")
            assert len(r.get("access_steps", [])) >= 3

    schemes = data.get("government_schemes", [])
    assert len(schemes) >= 6
    scheme_ids = {s["id"] for s in schemes}
    assert {"adip", "udid", "nhfdc", "scpwd_islrtc", "ddrs", "pm_daksh_pwd"}.issubset(scheme_ids)
    for s in schemes:
        assert s["portal_url"].startswith("https://")
        assert len(s["documents"]) >= 1
        assert len(s.get("access_steps", [])) >= 3
