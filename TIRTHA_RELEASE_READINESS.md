# TIRTHA — Final Pre-Deployment Release Readiness Audit

**Audit Timestamp:** 2026-12-11T23:48:00+05:30  
**Repository:** `Project-TIRTHA-main`  
**Release Verdict:** **READY FOR MANUAL DEPLOYMENT (WITH REQUIRED PRODUCTION ENV VARS)**

---

## 1. Independent Verification Results
- **`pytest tests -v`:** **38 passed, 0 failed, 1 warning (`StarletteDeprecationWarning`) in 56.78s** (Python 3.14.10).
- **Responsive Bounds (`check_bounds.py`):** **PASS** — `overflow=False`, `oob=0` across `1280×800`, `390×844`, and `360×800` for all 5 views and 5 modals.
- **Frontend Production Build:** N/A (Vanilla HTML/CSS/JS served directly by FastAPI `StaticFiles`; no `package.json` / Node build step).
- **Backend Startup & Live Endpoints (`http://127.0.0.1:8000`):** Verified `200 OK` on `/`, `/dashboard`, `/health`, `/api/v1/auth/status`, `/api/v1/hearassist/empowerment`.
- **Secret Scan (`app/` & `tests/`):** Zero hardcoded `gsk_`, `sk_live_`, or `eyJhbGci` tokens found.

---

## 2. Module Release Status
| Module | Status | Evidence & Notes |
|---|---|---|
| **Image Studio (`rembg`)** | **PASS** | Thread-safe `_rembg_session_lock` + `u2netp` cached session; 10 varied images + 4 concurrent `/api/v1/image/enhance-file` PNG uploads verified with `RGBA` alpha channel (`min=0`, `max=255`); 10 MB upload guard & `400` corrupt-image rejection. |
| **Fair-Price Matrix** | **PASS** | Centralized `PricingEngine.compute_pricing_metrics()`, 2-decimal Profit Margin (`11.76%`) vs. Markup (`13.33%`), `₹825` Cost+10% floor, edge cases verified. |
| **HearAssist Hub** | **PASS** | `?source=hearassist` bypass, 10s `AbortController` timeout, loading/empty/error+retry states, 5 craft pathways & 6 deaf schemes verified. |
| **AI Advisor & TTS** | **PASS** | HearAssist Hub knowledge integrated into `chat_with_groq()`; Google TTS query length capped at 190 chars (`test_chat_copilot_with_tts_speech` PASS). |
| **Craft Passport** | **PASS** | Canonical JSON `SHA-256` `/api/v1/passport/hash` & `/api/v1/passport/verify` tamper detection; `on_chain_status: UNAVAILABLE` honestly reported. |
| **B2B Matching** | **PASS** | Explainable ranking & collaborative guild pooling verified (3/3 tests). |
| **Demand Intelligence** | **PASS** | Historical benchmark + live inquiry blend explicitly labeled in UI. |
| **Auto-Cataloger** | **PASS** | Bilingual English/Hindi SEO & structured extraction verified. |
| **Multilingual Speech AI** | **PASS** | Telugu, Hindi, Tamil, Kannada, Malayalam processing + TTS verified (11/11 tests). |
| **Artisan Archive** | **PASS** | Live search, skill filter, HTML escaping, retry handling verified. |
| **PM Vishwakarma Calculator** | **PASS** | Verified modal bounds and calculations. |
| **Authentication (Supabase)** | **PARTIAL (Env Required)** | Local Preview mode hardened with `iss="tirtha-local-preview"`, `typ="preview_access"`, `jti`, 24h `exp`, and in-memory `_REVOKED_PREVIEW_TOKENS`. **Note:** In-memory preview revocation/users do not persist across restarts or multiple workers; live `SUPABASE_URL` & `SUPABASE_ANON_KEY` are required for multi-worker production. |

---

## 3. Exact Render Deployment Commands & Required Env Vars
- **Build Command:**
  `pip install -r requirements.txt -r requirements-ml.txt`
  *(Note: `PyJWT>=2.8.0` has been added explicitly to `requirements.txt`.)*
- **Start Command:**
  `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Required Render Environment Variables:**
  - `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` (required for persistent multi-worker auth & database)
  - `GROQ_API_KEYS` (or `GROQ_API_KEY`)
  - `SARVAM_API_KEYS` (or `SARVAM_API_KEY`)
  - `ALLOWED_ORIGINS` (comma-separated production origin(s) for CORS with credentials)
  - `TIRTHA_AUTH_SECRET` (strong random secret)
- **Operational Notes:**
  - Single worker (`--workers 1`) or persistent Supabase Auth is recommended because `u2netp` model caching + Local Preview fallback state are per-process.
  - Ephemeral `/tmp` / local JSON fallbacks do not persist across Render redeploys; use Supabase Postgres for durable storage.
