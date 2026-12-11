# TIRTHA — Test & Verification Report

**Date:** 2026-12-11  
**Runtime:** `Project-TIRTHA-main\.venv\Scripts\python.exe` (Python 3.14.10)  
**Local Server:** `uvicorn app.main:app --app-dir Project-TIRTHA-main --host 0.0.0.0 --port 8000`

---

## 1. Automated Test Suite (`pytest tests -v`)
**Command:** `Set-Location Project-TIRTHA-main; .\.venv\Scripts\python.exe -m pytest tests -v`  
**Result:** **36 passed, 0 failed, 1 warning (`StarletteDeprecationWarning` for `httpx`) in 64.19s**

| Test File | Cases | Result | Key Assertions Verified |
|---|---|---|---|
| `tests/test_auth.py` | 2 | **PASS** | Auth status + signup/login/me flow |
| `tests/test_chat.py` | 5 | **PASS** | English/Hindi copilot, Sarvam TTS audio, HearAssist deaf schemes & `context="hearassist"` |
| `tests/test_demand_intelligence.py` | 1 | **PASS** | Demand trends, category summaries, festival sourcing window |
| `tests/test_end_to_end.py` | 1 | **PASS** | Full artisan-to-buyer end-to-end journey |
| `tests/test_hearassist.py` | 1 | **PASS** | `/api/v1/hearassist/empowerment` 5 pathways & 6 schemes |
| `tests/test_image_studio.py` | 4 | **PASS** | `rembg` (`u2netp`) session loaded, 1080×1080 `RGBA` PNG output, alpha channel transparency (`min=0`, `max=255`, >10% transparent area), complex/thin-edge inputs, `400` rejection on corrupt base64 |
| `tests/test_matching_clustering.py` | 3 | **PASS** | Explainable B2B ranking, collaborative guild pooling, direct inquiry |
| `tests/test_pricing.py` | 8 | **PASS** | GUI/health, standard & cold-start pricing, validation `422`, Profit Margin vs. Markup formulas, decimal/large/zero edge cases, `/api/v1/image/enhance-file` `400` non-image rejection |
| `tests/test_tts.py` | 4 | **PASS** | Health, English & Indic TTS synthesis, empty input validation |
| `tests/test_voice_multilingual.py` | 7 | **PASS** | Samples + Telugu, Hindi, Tamil, Kannada, Malayalam voice processing & bilingual SEO |

---

## 2. Responsive & UI Bounds Verification (`check_bounds.py`)
**Command:** `Project-TIRTHA-main\.venv\Scripts\python.exe C:\Users\nirma\.gemini\antigravity\brain\b7162abf-8bae-4936-8758-be33635a8963\scratch\check_bounds.py`  
**Result:** **PASS** — `overflow=False`, `oob=0` across all 5 views (`tab-artisan-studio`, `tab-b2b-market`, `tab-demand-pulse`, `tab-artisan-archive`, `tab-hearassist-hub`) and all 5 modals/overlays (`AuthModal`, `VishwakarmaModal`, `PdfCatalogModal`, `CraftPassportModal`, `ChatbotWindow`) at:
- Desktop: `1280×800`
- Mobile: `390×844`
- Small Android: `360×800`

---

## 3. Feature Status Summary
| Module | Status | Notes |
|---|---|---|
| Speech AI | **PASS** | Verified via `test_voice_multilingual.py` & `test_tts.py` |
| Image Studio (`rembg`) | **PASS** | Verified genuine transparent 1080×1080 PNG (`RGBA`, alpha channel) & `400` error handling |
| Auto-Cataloger | **PASS** | Verified English/Hindi SEO & structured extraction |
| Fair-Price Matrix | **PASS** | Profit Margin & Markup formulas separated; edge cases verified |
| B2B Matching | **PASS** | Explainable ranking & guild pooling verified |
| Demand Intelligence | **PASS** | Historical benchmark + live inquiry blend clearly labeled |
| Artisan Archive | **PASS** | Search/skill filter, HTML escaping, error retry |
| HearAssist Hub | **PASS** | Deep-link pass-through, loading/empty/retry states, non-loading final state verified |
| PM Vishwakarma | **PASS** | Calculator verified in modal bounds & tests |
| AI Advisor | **PASS** | Integrated with HearAssist Hub schemes & 5 craft pathways |
| Craft Passport | **PASS** | Real Web Crypto `SHA-256` local integrity check (no live blockchain tx claimed) |
| Authentication | **PARTIAL / BLOCKED (External)** | Local Preview fallback **PASS**; live Supabase Auth requires `SUPABASE_URL` & `SUPABASE_ANON_KEY` in `.env` |
