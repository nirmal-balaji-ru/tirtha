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

    # Verify full studio pipeline generates 1080x1080 transparent RGBA canvas
    studio_res, bg_rem = enhance_product_image_pil(warm_img, canvas_size=1080)
    assert studio_res.size == (1080, 1080)
    assert studio_res.mode == "RGBA"
    assert bg_rem is True


def test_rembg_10_varied_images_and_concurrent_uploads():
    """Verify rembg/segmentation across 10 varied product images + 4 concurrent uploads preserving PNG alpha."""
    import time
    from concurrent.futures import ThreadPoolExecutor
    from app.services.image_enhancer import enhance_product_image_pil

    samples = []
    # 1. White background
    img1 = Image.new("RGB", (320, 320), (250, 250, 250))
    ImageDraw.Draw(img1).ellipse((80, 80, 240, 240), fill=(150, 90, 40))
    samples.append(("white_bg", img1))
    # 2. Dark background
    img2 = Image.new("RGB", (320, 320), (18, 22, 20))
    ImageDraw.Draw(img2).rectangle((90, 70, 230, 250), fill=(210, 160, 70))
    samples.append(("dark_bg", img2))
    # 3. Complex grid background
    img3 = Image.new("RGB", (320, 320), (45, 95, 55))
    d3 = ImageDraw.Draw(img3)
    for x in range(0, 320, 16):
        d3.line((x, 0, x, 320), fill=(85, 130, 90), width=2)
    d3.ellipse((75, 75, 245, 245), fill=(185, 95, 50))
    samples.append(("complex_grid", img3))
    # 4. Thin spokes / weave
    img4 = Image.new("RGB", (300, 300), (242, 240, 235))
    d4 = ImageDraw.Draw(img4)
    d4.ellipse((70, 70, 230, 230), outline=(120, 75, 30), width=8)
    for i in range(0, 160, 20):
        d4.line((70 + i, 70, 230 - i, 230), fill=(120, 75, 30), width=4)
    samples.append(("thin_edges", img4))
    # 5. Small image (160x160)
    img5 = Image.new("RGB", (160, 160), (235, 235, 235))
    ImageDraw.Draw(img5).polygon([(80, 25), (135, 130), (25, 130)], fill=(190, 70, 40))
    samples.append(("small_160", img5))
    # 6. Wide image (640x360)
    img6 = Image.new("RGB", (640, 360), (225, 230, 235))
    ImageDraw.Draw(img6).rectangle((180, 70, 460, 290), fill=(100, 65, 35))
    samples.append(("wide_640x360", img6))
    # 7. Tall image (360x640)
    img7 = Image.new("RGB", (360, 640), (230, 225, 220))
    ImageDraw.Draw(img7).ellipse((70, 140, 290, 500), fill=(165, 80, 45))
    samples.append(("tall_360x640", img7))
    # 8. RGBA input with pre-existing transparency
    img8 = Image.new("RGBA", (280, 280), (0, 0, 0, 0))
    ImageDraw.Draw(img8).ellipse((60, 60, 220, 220), fill=(180, 110, 55, 255))
    samples.append(("rgba_input", img8))
    # 9. High-saturation textile block
    img9 = Image.new("RGB", (300, 300), (245, 245, 245))
    ImageDraw.Draw(img9).rectangle((65, 65, 235, 235), fill=(180, 25, 45))
    samples.append(("textile_red", img9))
    # 10. Low-contrast terracotta
    img10 = Image.new("RGB", (300, 300), (220, 210, 195))
    ImageDraw.Draw(img10).ellipse((85, 65, 215, 235), fill=(155, 95, 65))
    samples.append(("terracotta", img10))

    assert len(samples) == 10
    start = time.perf_counter()
    for name, img in samples:
        out, bg_removed = enhance_product_image_pil(img, canvas_size=1080)
        assert bg_removed is True, f"{name}: bg_removed was False"
        assert out.mode == "RGBA", f"{name}: expected RGBA, got {out.mode}"
        assert out.size == (1080, 1080), f"{name}: unexpected size {out.size}"
        alpha = np.array(out.getchannel("A"))
        assert int(alpha.min()) == 0, f"{name}: no transparent pixels"
        assert int(alpha.max()) == 255, f"{name}: no opaque foreground pixels"
    elapsed = time.perf_counter() - start
    assert elapsed < 300.0, f"10-image BiRefNet batch took too long: {elapsed:.2f}s"

    # Concurrent file uploads via /api/v1/image/enhance-file
    def _upload(idx: int):
        buf = io.BytesIO()
        samples[idx][1].convert("RGB").save(buf, format="PNG")
        buf.seek(0)
        r = client.post("/api/v1/image/enhance-file", files={"file": (f"sample_{idx}.png", buf.read(), "image/png")})
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("image/png")
        out_img = Image.open(io.BytesIO(r.content))
        assert out_img.mode == "RGBA"
        a = np.array(out_img.getchannel("A"))
        assert int(a.min()) == 0 and int(a.max()) == 255

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(_upload, range(4)))


def test_birefnet_crafts_exact_rgb_mask_correction_and_no_silent_fallback():
    """Verify BiRefNet segmentation on saree/pottery/jewellery/wood/complex bg, exact RGB preservation, mask correction, and explicit failure without silent fallback."""
    from app.services import image_enhancer

    # Verify BiRefNet model is active (not color-distance threshold)
    sess = image_enhancer.get_rembg_session()
    assert sess is not None
    assert "birefnet" in (image_enhancer._rembg_model_name or "").lower() or "isnet" in (image_enhancer._rembg_model_name or "").lower()

    # Craft samples: saree (crimson + gold border on wood), pottery (terracotta on floral), jewellery (gold ring on dark), wooden craft
    craft_specs = [
        ("saree_wood_bg", (110, 75, 45), (165, 20, 40)),
        ("pottery_floral_bg", (60, 120, 65), (175, 92, 52)),
        ("jewellery_dark_bg", (25, 25, 30), (212, 175, 55)),
        ("wooden_craft", (215, 210, 200), (130, 82, 42)),
    ]
    for name, bg_rgb, fg_rgb in craft_specs:
        img = Image.new("RGB", (360, 360), bg_rgb)
        d = ImageDraw.Draw(img)
        # Add background distractor flowers/grain
        for k in range(0, 360, 45):
            d.ellipse((k, 10, k + 18, 28), fill=(240, 190, 210))
        # Centered craft object
        d.ellipse((90, 75, 270, 285), fill=fg_rgb)
        b64_in = _encode_image_b64(img, "PNG")
        res = client.post("/api/v1/image/enhance", json={"image_base64": b64_in})
        assert res.status_code == 200, f"{name} failed: {res.text}"
        body = res.json()
        assert body["segmentation_model"] is not None
        out_img = _decode_png_b64(body["enhanced_image_base64"])
        assert out_img.size == (1080, 1080)
        assert out_img.mode == "RGBA"
        arr = np.array(out_img)
        assert int(arr[:, :, 3].min()) == 0
        assert int(arr[:, :, 3].max()) == 255
        # Verify center foreground pixel preserves exact original RGB (no CLAHE/white-balance color drift)
        center_px = arr[540, 540]
        assert int(center_px[3]) == 255
        assert abs(int(center_px[0]) - fg_rgb[0]) <= 3
        assert abs(int(center_px[1]) - fg_rgb[1]) <= 3
        assert abs(int(center_px[2]) - fg_rgb[2]) <= 3

    # Test interactive mask correction (keep_mask & erase_mask)
    base_img = Image.new("RGB", (300, 300), (240, 240, 240))
    ImageDraw.Draw(base_img).ellipse((75, 75, 225, 225), fill=(150, 85, 45))
    keep_m = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(keep_m).rectangle((130, 130, 170, 170), fill=255)
    erase_m = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(erase_m).rectangle((0, 0, 40, 40), fill=255)
    res_corr = client.post(
        "/api/v1/image/enhance",
        json={
            "image_base64": _encode_image_b64(base_img, "PNG"),
            "keep_mask_base64": _encode_image_b64(keep_m, "PNG"),
            "erase_mask_base64": _encode_image_b64(erase_m, "PNG"),
        },
    )
    assert res_corr.status_code == 200
    corr_out = _decode_png_b64(res_corr.json()["enhanced_image_base64"])
    assert corr_out.mode == "RGBA"

    # Verify NO silent fallback to color thresholding when rembg is unavailable
    orig_flag = image_enhancer.HAS_REMBG
    try:
        image_enhancer.HAS_REMBG = False
        fail_res = client.post("/api/v1/image/enhance", json={"image_base64": _encode_image_b64(base_img, "PNG")})
        assert fail_res.status_code == 503
    finally:
        image_enhancer.HAS_REMBG = orig_flag
