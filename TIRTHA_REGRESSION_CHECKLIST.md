# TIRTHA — Regression Checklist (Iteration 2)

| # | Module / Area | Verification Check | Status |
|---|---|---|---|
| 1 | **Image Studio (`rembg`)** | Thread-safe `u2netp` session, 10 varied product images + 4 concurrent uploads produce valid 1080×1080 `RGBA` transparent PNGs. | **PASS** |
| 2 | **Image Studio Validation** | Corrupt base64 & non-image uploads return `HTTP 400` without silent fallback. | **PASS** |
| 3 | **Fair-Price Matrix** | Centralized `compute_pricing_metrics()`, `11.76%` Margin vs `13.33%` Markup, `₹825` Cost+10% floor. | **PASS** |
| 4 | **Craft Passport** | Nested objects/arrays, key-order independence, missing/extra fields, tamper detection (`TAMPER_DETECTED`), `on_chain_status: UNAVAILABLE`. | **PASS** |
| 5 | **HearAssist Hub** | Deep-link pass-through, 10s `AbortController` timeout, loading/empty/retry states, non-loading final state. | **PASS** |
| 6 | **AI Advisor & TTS** | HearAssist schemes & 5 craft pathways integrated; Google TTS query length capped at 190 chars (`test_chat_copilot_with_tts_speech` PASS). | **PASS** |
| 7 | **Authentication** | Signup, login, `/me`, and logout token revocation (`401` post-logout) verified in Local Preview; live Supabase Auth awaits `.env` keys. | **PARTIAL (External)** |
| 8 | **Demand Intelligence** | Data-source provenance banner (`Historical Benchmark Baseline + Live Buyer Inquiries`). | **PASS** |
| 9 | **B2B Matching & Guilds** | Explainable ranking & guild pooling tests pass. | **PASS** |
| 10 | **Responsive UI Bounds** | `overflow=False`, `oob=0` at `1280×800`, `390×844`, `360×800`. | **PASS** |
