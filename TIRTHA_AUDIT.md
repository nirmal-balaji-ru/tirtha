# TIRTHA — Second Iteration Audit & Production Compatibility

**Repository:** `Project-TIRTHA-main`  
**Runtime:** Python 3.14.10 (`.venv\Scripts\python.exe`), FastAPI + Uvicorn.

---

## 1. Second-Iteration Findings & Root Causes
1. **Google TTS Fallback URL Limit Bug (`app/services/speech_translation.py` line 575):**
   - `clean_speech_text = text.strip()[:350]` exceeded Google Translate TTS's ~200-character query limit and kept newlines, triggering `HTTP Error 400: Bad Request` in `test_chat_copilot_with_tts_speech` when Sarvam TTS fell back to Indic neural TTS.
2. **Thread-Safety on Lazy `rembg` Initialization (`app/services/image_enhancer.py`):**
   - Concurrent image uploads could race on `_rembg_session = rembg.new_session("u2netp")` before caching.
3. **Local Preview Logout Token Revocation (`app/services/supabase_auth.py`):**
   - `logout_user()` did not invalidate Local Preview JWTs, and preview tokens had no `exp` claim.

---

## 2. Render Production Compatibility Checklist (No Deployment Executed)
| Item | Current State | Action Required Before Manual Render Deploy |
|---|---|---|
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` | Use this start command in Render Web Service settings. |
| **Dependencies (`rembg` / ML)** | `requirements.txt` has core FastAPI/Supabase; `rembg`, `onnxruntime`, `torch`, `scikit-learn` are in `requirements-ml.txt`. `PyJWT` is imported in `supabase_auth.py`. | Render build command must run `pip install -r requirements.txt -r requirements-ml.txt` (plus `PyJWT` if not pulled by `supabase`), or merge `rembg`/`onnxruntime`/`PyJWT` into `requirements.txt`. |
| **`rembg` Model & RAM** | Uses lightweight `u2netp` (~4 MB) cached once per process via `_rembg_session_lock`. | Ensure Render instance has ≥512 MB–1 GB RAM; first request downloads `u2netp.onnx` unless pre-warmed in build. |
| **Database & Storage** | Ephemeral `/tmp` for uploads; JSON fallbacks in `app/data/` are non-persistent on Render restarts. | Configure `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` in Render Environment for persistent auth & Postgres storage. |
| **CORS & Secrets** | `ALLOWED_ORIGINS` supported in `app/main.py` (`allow_credentials=bool(ALLOWED_ORIGINS)`). | Set `ALLOWED_ORIGINS`, `TIRTHA_AUTH_SECRET`, `GROQ_API_KEYS`, and `SARVAM_API_KEYS` in Render Dashboard. |
| **Upload Limits & Timeouts** | Backend enforces 10 MB max upload (`400` on invalid/corrupt files). | Keep Render worker timeout ≥60s for cold-start `u2netp` initialization. |
