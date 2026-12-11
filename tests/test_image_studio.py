import base64
import io
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_test_image_base64() -> str:
    img = Image.new("RGB", (200, 200), color=(180, 120, 70))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"

def test_image_enhancement_endpoint():
    """Verify AI Image Studio produces 1080x1080 canvas with enhancement."""
    b64_in = get_test_image_base64()
    payload = {
        "image_base64": b64_in,
        "padding": 80,
        "brightness": 1.1,
        "contrast": 1.1,
        "sharpness": 1.1,
        "target_canvas_size": 1080
    }

    response = client.post("/api/v1/image/enhance", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["canvas_dimensions"] == [1080, 1080]
    assert data["enhanced_image_base64"].startswith("data:image/jpeg;base64,")
    assert len(data["enhancements_applied"]) > 0

    # Verify Picture-Driven Data & SEO generation (100% local computer vision, no API keys needed)
    assert data["detected_category"] is not None
    assert data["detected_material"] is not None
    assert data["detected_color"] is not None
    assert data["suggested_title"] is not None
    assert data["suggested_description_en"] is not None
    assert data["suggested_description_hi"] is not None
    assert len(data["visual_seo_tags"]) >= 4

def test_auto_white_balance_and_adaptive_lighting():
    """Verify adaptive lighting and auto-white balance on dim/warm artisan images."""
    from app.services.image_enhancer import auto_white_balance_gray_world, adaptive_lighting_correction, enhance_product_image_pil
    import numpy as np

    # Create image with artificial strong yellow cast (dim tungsten lighting)
    warm_img = Image.new("RGB", (300, 300), color=(240, 180, 70))
    balanced_img = auto_white_balance_gray_world(warm_img)
    arr_orig = np.array(warm_img)
    arr_bal = np.array(balanced_img)

    # Verify color balance reduced extreme yellow channel disparity
    diff_orig = int(arr_orig[0, 0, 0]) - int(arr_orig[0, 0, 2])
    diff_bal = int(arr_bal[0, 0, 0]) - int(arr_bal[0, 0, 2])
    assert diff_bal <= diff_orig

    # Verify adaptive lighting enhancement executes cleanly
    lit_img = adaptive_lighting_correction(warm_img)
    assert lit_img.size == (300, 300)

    # Verify full studio pipeline generates 1080x1080 pure white canvas
    studio_res, bg_rem = enhance_product_image_pil(warm_img, canvas_size=1080)
    assert studio_res.size == (1080, 1080)
    assert bg_rem is True
