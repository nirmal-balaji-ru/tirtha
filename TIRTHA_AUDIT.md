# TIRTHA — Codebase Audit & Baseline Findings

**Repository:** `Project-TIRTHA-main`  
**Stack:** FastAPI + Uvicorn (Python 3.14.10), Vanilla HTML/CSS/JS (`app/static/index.html`, `app/static/landing.html`), PyTorch / Scikit-Learn / `rembg` (`u2netp`) / OpenCV / Pillow, Groq LPU (`qwen/qwen3.8-27b`), Sarvam AI (`bulbul:v3` / Saarika), Supabase PostgREST + Auth (with local JSON/preview fallback).

---

## 1. Environment & Dependency Audit
- **Python Runtime:** `.venv\Scripts\python.exe` (Python 3.14.10).
- **`rembg` & `onnxruntime`:** Installed (`rembg 2.0.91`, `onnxruntime 1.32.0`); `u2netp` session loads cleanly.
- **Environment Variables:** `.env` exists locally (gitignored) with Groq & Sarvam API keys; `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` are unset locally (runs in Local Preview / JSON fallback mode). `.env.example` and `.gitignore` are present.

---

## 2. Identified Bugs & Root Causes

### Critical Priority: Product Image Studio & `rembg`
1. **Alpha channel stripped before return (`app/services/image_enhancer.py`):**
   - `enhance_product_image_pil()` initialized an opaque white canvas `(255, 255, 255, 255)` and called `canvas.convert("RGB")`, discarding the alpha channel produced by `remove_background_ai()`.
   - `process_image_base64()` and `POST /api/v1/image/enhance-file` encoded output as `JPEG`, which cannot store transparency.
2. **Silent fallback on invalid/corrupt image (`app/services/image_enhancer.py`):**
   - `process_image_base64()` caught decode/open errors and silently fell back to `static/images/basket.jpg` instead of returning an error.
3. **Frontend studio transparency preview & error distinction (`app/static/index.html`):**
   - Studio preview canvas needs a transparent checkerboard/plinth backdrop so transparent PNGs display cleanly and downloads preserve `.png` transparency; UI must clearly distinguish processing, success, and failure states.

### Demand Intelligence
4. **Unlabeled baseline/sample figures (`app/services/demand_engine.py`, `app/static/index.html`):**
   - `DemandIntelligenceEngine.compute_demand_insights()` combines live buyer requirements with hardcoded historical baseline numbers (`+ 48` inquiries, `+ 14200` units, `+ 18500000.0` INR) and static category trend summaries without labeling them as historical/sample benchmarks in the UI.

### Security & Error Handling
5. **Internal exception details exposed in HTTP 500 responses (`app/main.py`):**
   - Several endpoints raise `HTTPException(status_code=500, detail=str(e))`, which can leak internal library/server details to clients.
6. **CORS wildcard with credentials (`app/main.py`):**
   - `allow_origins=["*"]` combined with `allow_credentials=True` should be tightened to configurable `ALLOWED_ORIGINS` (defaulting to local dev origins when unset, or `allow_credentials=False` for wildcard).

### Previously Identified & Repaired in Prior Iteration (To Re-Verify)
7. **Fair-Price Matrix:** Margin vs. Markup confusion (`(Profit / Selling Price) * 100` vs `(Profit / Total Cost) * 100`) — verify edge cases (zero, negative, empty, decimal, large inputs) and explanation number consistency.
8. **HearAssist Hub:** Deep-link pass-through (`?source=hearassist`), loading/empty/error+retry states, and AI Advisor HearAssist knowledge integration.
9. **Craft Passport:** Real `SHA-256` hash over canonical product data and honest local integrity verification.
10. **Image Studio Upload Validation:** 10 MB size & MIME type validation.

---

## 3. Files Requiring Modification
- `app/services/image_enhancer.py`
- `app/schemas/image_studio.py`
- `app/main.py`
- `app/static/index.html`
- `tests/test_image_studio.py`
- `tests/test_pricing.py`

---

## 4. Verification Plan
- `tests/test_image_studio.py`: Test `rembg` real background removal, assert output is PNG with `RGBA` mode, `"A"` band, meaningful transparent background pixels (`alpha == 0` / `< 50`) and intact foreground (`alpha == 255`), test plain/complex/thin-edge images, test invalid/corrupt image rejection (`400`).
- `tests/test_pricing.py`: Test zero, negative, empty, decimal, and unusually large inputs, plus Margin vs. Markup formula and explanation consistency.
- Full `pytest tests -v` suite + Headless Edge responsive & console error audit across desktop (`1280x800`), tablet (`768x1024`), and mobile (`390x844`, `360x800`).
