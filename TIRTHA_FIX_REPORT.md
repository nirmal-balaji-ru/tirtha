# TIRTHA — Fix Report (Iterations 1 & 2)

**Repository:** `Project-TIRTHA-main`  
**Scope:** Local repairs only (not committed, not pushed to GitHub, not deployed to Render).

---

## Iteration 2 Fixes
1. **Google TTS Fallback Length & Whitespace Fix (`app/services/speech_translation.py`):**
   - Collapsed whitespace/newlines and capped query length at 190 chars (`" ".join(text.split())[:190]`), resolving `HTTP Error 400: Bad Request` in `test_chat_copilot_with_tts_speech`.
2. **Thread-Safe `rembg` Session Initialization (`app/services/image_enhancer.py`):**
   - Added `_rembg_session_lock = threading.Lock()` around `rembg.new_session()` in `get_rembg_session()` so concurrent uploads safely share one cached `u2netp` session.
3. **Preview JWT Expiry & Logout Revocation (`app/services/supabase_auth.py`):**
   - Added 24-hour `exp` claim to `_issue_preview_token()` and `_REVOKED_PREVIEW_TOKENS` revocation checked in `get_current_user()` and populated in `logout_user()`.

## Iteration 1 Fixes (Preserved & Re-Verified)
- Transparent 1080×1080 `RGBA` PNG `rembg` pipeline (`app/services/image_enhancer.py`, `app/schemas/image_studio.py`, `app/main.py`, `app/static/index.html`).
- Fair-Price Matrix 2-decimal Margin vs. Markup + `PricingEngine.compute_pricing_metrics()` (`app/services/pricing_engine.py`).
- HearAssist Hub 10s `AbortController` timeout + AI Advisor HearAssist knowledge integration (`app/services/groq_service.py`, `app/schemas/chat.py`, `app/static/index.html`).
- Craft Passport canonical `SHA-256` `/api/v1/passport/hash` & `/api/v1/passport/verify` (`app/main.py`).
- CORS `allow_credentials` hardening & Demand Intelligence data-source labeling (`app/main.py`, `app/static/index.html`).
