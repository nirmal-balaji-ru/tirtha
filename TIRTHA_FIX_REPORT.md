# TIRTHA — Fix Report

**Repository:** `Project-TIRTHA-main`  
**Scope:** Local codebase repairs without committing, pushing to GitHub, or modifying `.env`.

---

## 1. Fixes Applied & Root Causes

### A. Product Image Studio & `rembg` Transparency (`PASS`)
- **Root Cause:** `enhance_product_image_pil()` composited onto an opaque `(255, 255, 255, 255)` canvas and converted to `"RGB"`, stripping the alpha channel produced by `rembg` (`u2netp`). `process_image_base64()` and `/api/v1/image/enhance-file` saved output as `JPEG` (no transparency) and silently substituted `basket.jpg` on corrupt/invalid inputs. The frontend `enhanceProductImageStudio()` showed a false `"Photo analysis complete."` toast on network/API errors.
- **Fix:**
  - Updated `app/services/image_enhancer.py` to composite onto a transparent `(0, 0, 0, 0)` `RGBA` canvas, apply brightness/contrast/sharpness to RGB channels only while preserving the `A` channel, and encode as `PNG` (`data:image/png;base64,...`).
  - Removed silent fallback to `basket.jpg` on invalid base64/corrupt image inputs; now raises `ValueError` mapped to `HTTP 400`.
  - Updated `POST /api/v1/image/enhance-file` in `app/main.py` to validate MIME type, non-empty body, and 10 MB limit, returning `image/png`.
  - Updated `app/schemas/image_studio.py` metadata descriptions.
  - Added `.studio-canvas-view.transparent-checker`, `#studioStatusBadge` (processing / success / failure states), 10 MB client validation, and `.png` Download button in `app/static/index.html`.

### B. AI Advisor & HearAssist Hub Integration (`PASS`)
- **Root Cause:** `chat_with_groq()` in `app/services/groq_service.py` only injected general artisan schemes (PM Vishwakarma, Mudra, Shilp Guru) and omitted `app/data/hearassist_empowerment.json`.
- **Fix:**
  - Added `_load_hearassist_knowledge()` and `_format_hearassist_context()` in `app/services/groq_service.py` to inject all 5 deaf-accessible craft pathways (`Basket`, `Saree`, `Pot`, `Toy`, `Bag`) and all 6 deaf/PwD schemes (`ADIP`, `UDID`, `NHFDC/NDFDC`, `SCPwD & ISLRTC`, `DDRS`, `DEPwD NAP`) into both live Groq prompts and offline fallback responses.
  - Added optional `context` (`"hearassist"`) to `ChatRequest` (`app/schemas/chat.py`), `/api/v1/chat` (`app/main.py`), and `sendChatMessage()` (`app/static/index.html`).

### C. Demand Intelligence Transparency (`PASS`)
- **Root Cause:** `DemandIntelligenceEngine` blends live buyer inquiries with historical baseline constants (`+48`, `+14200`, `+18500000.0`) without indicating this in the UI.
- **Fix:** Added a clear `DATA SOURCE: Historical Benchmark Baseline + Live Buyer Inquiries` banner in `#tab-demand-pulse` (`app/static/index.html`).

### D. Security & Error Handling (`PASS`)
- **Root Cause:** Wildcard CORS (`allow_origins=["*"]`) was paired with `allow_credentials=True`, and `/api/v1/image/enhance` exposed `str(e)` in `500` responses.
- **Fix:** Set `allow_credentials=bool(ALLOWED_ORIGINS)` in `app/main.py` and replaced raw internal `500` exception strings in image endpoints with clean user-facing error messages.

### E. Fair-Price Matrix, HearAssist Deep-Linking, Craft Passport & Artisan Archive (`PASS` — verified from prior audit iteration)
- Separated `profit_margin_percentage = (Profit / Selling Price) × 100` and `markup_percentage = (Profit / Total Cost) × 100` across `app/schemas/pricing.py`, `app/services/pricing_engine.py`, and `app/static/index.html`.
- Fixed `?source=hearassist` deep-link pass-through (`landing.html`, `index.html`) and added loading/empty/error+retry states plus `escapeHtml()`.
- Replaced synthetic Craft Passport hash with Web Crypto `SHA-256` over canonical product JSON and honest local integrity verification.

---

## 2. Modified Files
- `app/services/image_enhancer.py`
- `app/schemas/image_studio.py`
- `app/services/groq_service.py`
- `app/schemas/chat.py`
- `app/main.py`
- `app/static/index.html`
- `tests/test_image_studio.py`
- `tests/test_pricing.py`
- `tests/test_chat.py`
- `TIRTHA_AUDIT.md`, `TIRTHA_FIX_REPORT.md`, `TIRTHA_TEST_REPORT.md`
