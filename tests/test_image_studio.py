import base64
import io
import numpy as np
from PIL import Image, ImageDraw
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def _encode_image_b64(img: Image.Image, fmt: str = "JPEG") -> str:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    mime = "image/png" if fmt.upper() == "PNG" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode()}"

def _decode_png_b64(data_url: str) -> Image.Image:
    assert data_url.startswith("data:image/png;base64,")
    raw = base64.b64decode(data_url.split(",", 1)[1])
    return Image.open(io.BytesIO(raw))

def get_test_image_base64() -> str:
    img = Image.new("RGB", (300, 300), color=(245, 245, 245))
    draw = ImageDraw.Draw(img)
    draw.ellipse((70, 70, 230, 230), fill=(160, 95, 45))
    return _encode_image_b64(img, "JPEG")

def test_image_enhancement_endpoint():
    """Verify AI Image Studio produces 1080x1080 transparent PNG with alpha channel."""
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
    assert data["enhanced_image_base64"].startswith("data:image/png;base64,")
    assert len(data["enhancements_applied"]) > 0

    out_img = _decode_png_b64(data["enhanced_image_base64"])
    assert out_img.size == (1080, 1080)
    assert out_img.mode == "RGBA"
    assert "A" in out_img.getbands()
    alpha = np.array(out_img.getchannel("A"))
    assert int(alpha.min()) == 0, "Expected transparent background pixels (alpha == 0)"
    assert int(alpha.max()) == 255, "Expected opaque foreground pixels (alpha == 255)"
    assert (alpha < 30).mean() > 0.10, "Expected meaningful transparent background area"

    # Verify Picture-Driven Data & SEO generation
    assert data["detected_category"] is not None
    assert data["detected_material"] is not None
    assert data["detected_color"] is not None
    assert data["suggested_title"] is not None
    assert data["suggested_description_en"] is not None
    assert data["suggested_description_hi"] is not None
    assert len(data["visual_seo_tags"]) >= 4


def test_rembg_plain_complex_thin_edges_and_transparency():
    """Verify rembg/segmentation preserves foreground & transparent PNG alpha across plain, complex, and thin-edge inputs."""
    from app.services.image_enhancer import HAS_REMBG, get_rembg_session, enhance_product_image_pil
    assert HAS_REMBG is True
    assert get_rembg_session() is not None

    # 1. Complex/textured background with centered terracotta pot
    complex_img = Image.new("RGB", (320, 320), color=(40, 110, 50))
    draw_c = ImageDraw.Draw(complex_img)
    for x in range(0, 320, 20):
        draw_c.line((x, 0, x, 320), fill=(70, 130, 80), width=3)
    draw_c.ellipse((85, 70, 235, 250), fill=(175, 85, 45))

    # 2. Thin edges / bamboo spokes
    thin_img = Image.new("RGB", (320, 320), color=(240, 240, 240))
    draw_t = ImageDraw.Draw(thin_img)
    draw_t.ellipse((90, 90, 230, 230), outline=(140, 90, 40), width=6)
    for angle_offset in range(0, 140, 20):
        draw_t.line((90 + angle_offset, 90, 230 - angle_offset, 230), fill=(140, 90, 40), width=4)

    for sample in (complex_img, thin_img):
        out_rgba, bg_removed = enhance_product_image_pil(sample, canvas_size=1080)
        assert bg_removed is True
        assert out_rgba.mode == "RGBA"
        assert out_rgba.size == (1080, 1080)
        alpha = np.array(out_rgba.getchannel("A"))
        assert int(alpha.min()) == 0
        assert int(alpha.max()) == 255


def test_invalid_image_rejects_without_silent_fallback():
    """Verify corrupt base64 returns HTTP 400 instead of silently returning sample basket.jpg."""
    res = client.post("/api/v1/image/enhance", json={"image_base64": "data:image/png;base64,NOT_VALID_BASE64!!!"})
    assert res.status_code == 400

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
