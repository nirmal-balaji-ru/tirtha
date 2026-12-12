import os
import io
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI, HTTPException, status, UploadFile, File, Form, Query, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

# Schemas
from app.schemas.pricing import PricingRequest, PricingResponse
from app.schemas.artisan import ArtisanProfile, ArtisanCreateRequest
from app.schemas.voice_catalog import (
    VoiceProcessRequest,
    VoiceProcessResponse,
    CatalogGenerationRequest,
    ProductCatalogResponse,
    StructuredProductFacts
)
from app.schemas.voice_tts import TTSRequest, TTSResponse
from app.schemas.image_studio import ImageEnhanceRequest, ImageEnhanceResponse
from app.schemas.buyer_matching import (
    BuyerRequirement,
    MatchResponse,
    ArtisanMatchResult,
    CapacityClusterResult,
    DirectContactInquiry
)
from app.schemas.demand import DemandIntelligenceResponse
from app.schemas.chat import ChatRequest, ChatResponse, ChatMessage
from app.schemas.auth import AuthSignUpRequest, AuthLoginRequest, AuthMagicLinkRequest, AuthResponse

# Services
from app.services.pricing_engine import PricingEngine
from app.services.ml_pipeline import HAS_TORCH, HAS_SKLEARN, HAS_PIL
from app.services.speech_translation import SpeechTranslationService
from app.services.catalog_generator import CatalogGeneratorService
from app.services.image_enhancer import process_image_base64, enhance_product_image_pil, HAS_REMBG
from app.services.matching_engine import AIMatchingEngine
from app.services.clustering_engine import ArtisanClusteringEngine
from app.services.demand_engine import DemandIntelligenceEngine
from app.services.artisan_registry import ArtisanRegistry
from app.services.groq_service import chat_with_groq
from app.services.supabase_auth import (
    get_auth_status,
    signup_user,
    login_user,
    send_magic_link,
    get_current_user,
    logout_user,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("main")

# Initialize FastAPI App
app = FastAPI(
    title="TIRTHA — AI Artisan Market Linkage & Smart Cataloging Platform",
    description="TIRTHA: Unified Voice-First AI Business Assistant and Market Linkage Platform for Artisans.",
    version="2.0.0"
)


# Enable CORS (restrict credentials when wildcard origins are used)
_allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "").strip()
_cors_origins = [o.strip() for o in _allowed_origins_env.split(",") if o.strip()] if _allowed_origins_env else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=bool(_allowed_origins_env),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Workspace Paths
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"

# On Vercel / serverless environments, use /tmp for temporary writes
TMP_DIR = Path("/tmp") if os.path.exists("/tmp") else BASE_DIR
UPLOAD_DIR = TMP_DIR / "uploads"
OUTPUT_DIR = TMP_DIR / "outputs"

try:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
except Exception:
    pass

# Mount static folder if exists
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Instantiate Services
CATALOG_PATH = DATA_DIR / "market_catalog.json"
pricing_engine = PricingEngine(catalog_path=str(CATALOG_PATH))
speech_service = SpeechTranslationService()
catalog_service = CatalogGeneratorService()
matching_engine = AIMatchingEngine()
clustering_engine = ArtisanClusteringEngine()
demand_engine = DemandIntelligenceEngine()
registry = ArtisanRegistry(data_dir=str(DATA_DIR))

logger.info("All AI services and registries successfully initialized.")


# ============================================================================
# 1. ROOT & HEALTH
# ============================================================================

@app.get("/", response_class=HTMLResponse)
def read_root():
    """Serves the landing page."""
    candidates = [
        STATIC_DIR / "landing.html",
        Path(__file__).resolve().parent / "static" / "landing.html",
        Path.cwd() / "app" / "static" / "landing.html"
    ]
    for p in candidates:
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return HTMLResponse(content=f.read())
            except Exception as e:
                logger.error(f"Failed to read landing page from {p}: {e}")
                return HTMLResponse(content=f"<h1>Error loading portal: {str(e)}</h1>", status_code=500)
    return HTMLResponse(content="<h1>TIRTHA — AI Artisan Market Linkage Portal</h1>", status_code=200)


@app.get("/dashboard", response_class=HTMLResponse)
def read_dashboard():
    """Serves the unified interactive artisan & buyer web portal."""
    candidates = [
        STATIC_DIR / "index.html",
        Path(__file__).resolve().parent / "static" / "index.html",
        Path.cwd() / "app" / "static" / "index.html"
    ]
    for p in candidates:
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return HTMLResponse(content=f.read())
            except Exception as e:
                logger.error(f"Failed to read static HTML portal from {p}: {e}")
                return HTMLResponse(content=f"<h1>Error loading portal: {str(e)}</h1>", status_code=500)
    return HTMLResponse(content="<h1>TIRTHA — AI Artisan Market Linkage Portal</h1>", status_code=200)


@app.get("/health")
def health_check():
    """Returns service health status and active AI subsystem capabilities."""
    return {
        "status": "healthy",
        "service": "TIRTHA — AI Artisan Market Linkage & Smart Cataloging Platform",
        "version": "2.0.0",
        "capabilities": {

            "speech_multilingual_stt": True,
            "text_to_speech_tts": True,
            "indic_translation": True,
            "rembg_background_removal": HAS_REMBG,
            "pytorch_visual_embedding": HAS_TORCH,
            "scikit_learn_text_tfidf": HAS_SKLEARN,
            "pillow_image_enhancement": HAS_PIL,
            "ai_artisan_buyer_matching": True,
            "capacity_clustering": True,
            "demand_intelligence": True
        },
        "sample_audio_count": len(speech_service.sample_index),
        "registered_artisans": len(registry.artisans),
        "marketplace_products": len(registry.products)
    }


# ============================================================================
# 2. VOICE-FIRST PRODUCT CREATION & MULTILINGUAL PIPELINE (PS FEATURE 1 & 4)
# ============================================================================

@app.get("/api/v1/samples", summary="List pre-loaded multi-lingual voice samples")
def get_sample_audio_catalog():
    """Returns curated multi-lingual voice samples across Telugu, Hindi, Tamil, Kannada, Malayalam, and Gujarati."""
    return speech_service.list_available_samples()


@app.post(
    "/api/v1/voice/process",
    response_model=VoiceProcessResponse,
    summary="Process regional artisan voice into structured facts"
)
def process_artisan_voice(request: VoiceProcessRequest):
    """
    Complete Voice-First pipeline:
    Voice Input -> STT -> Language Detection -> Indic Translation -> Structured Product Facts extraction.
    Preserves original transcript and detected language.
    """
    try:
        raw_voice_result = speech_service.process_voice(
            audio_base64=request.audio_base64,
            sample_key=request.sample_key,
            language_hint=request.language_hint,
            live_transcript=request.live_transcript
        )

        # If live custom transcript or live audio is provided, run dynamic Groq AI reasoning
        groq_dynamic = None
        active_text = (request.live_transcript or "").strip() or raw_voice_result.get("original_transcript", "").strip()
        if (request.live_transcript and request.live_transcript.strip()) or request.audio_base64:
            from app.services.groq_service import extract_craft_facts_and_translate_with_groq
            if active_text:
                groq_dynamic = extract_craft_facts_and_translate_with_groq(
                    text=active_text,
                    source_lang=raw_voice_result.get("detected_language", request.language_hint or "Telugu")
                )

        if groq_dynamic:
            groq_en = (groq_dynamic.get("english_translation") or "").strip()
            if groq_en:
                raw_voice_result["english_translation"] = groq_en

            # Normalize category safely (handles None / null from LLM JSON)
            cat_raw = str(groq_dynamic.get("category") or "Handicraft").strip() or "Handicraft"
            cat_lower = cat_raw.lower()
            cat_norm = "Basket" if "basket" in cat_lower else (
                "Pot" if any(w in cat_lower for w in ["pot", "clay", "terracotta"]) else (
                    "Shawl" if "shawl" in cat_lower else (
                        "Toy" if "toy" in cat_lower else (
                            "Bag" if "bag" in cat_lower else (
                                "Saree" if "saree" in cat_lower else cat_raw
                            )
                        )
                    )
                )
            )

            def _safe_float(val: Any, default: float) -> float:
                if val is None or val == "":
                    return default
                try:
                    return float(val)
                except (TypeError, ValueError):
                    return default

            facts = StructuredProductFacts(
                category=cat_norm,
                craft_type=f"Handcrafted {cat_norm}",
                material=str(groq_dynamic.get("material") or "Natural Material"),
                color=str(groq_dynamic.get("color") or "Natural Finish"),
                dimensions=str(groq_dynamic.get("dimensions") or "Standard Size"),
                crafting_time=str(groq_dynamic.get("crafting_time") or "2-3 days"),
                usage=str(groq_dynamic.get("usage") or "Utility & Decorative"),
                handmade_status="100% Handcrafted by Artisans",
                estimated_labor_hours=_safe_float(groq_dynamic.get("estimated_labor_hours"), 16.0),
                estimated_material_cost=_safe_float(groq_dynamic.get("estimated_material_cost"), 250.0),
                key_features=groq_dynamic.get("features") or ["100% Handcrafted", "Eco-friendly", "Authentic Heritage"]
            )
            seo_en = groq_dynamic.get("seo_description_english")
            seo_hi = groq_dynamic.get("seo_description_hindi")
            seo_tags = groq_dynamic.get("seo_tags") or ["handmade", "artisan", "vocal for local"]
        else:
            # Benchmark dataset extraction
            facts = catalog_service.extract_structured_facts(
                text=raw_voice_result["english_translation"],
                source_lang=raw_voice_result["detected_language"]
            )
            seo_en, seo_hi, seo_tags = catalog_service.generate_bilingual_seo(
                facts=facts,
                english_translation=raw_voice_result["english_translation"]
            )

        return VoiceProcessResponse(
            audio_filename=raw_voice_result["audio_filename"],
            detected_language=raw_voice_result["detected_language"],
            language_code=raw_voice_result["language_code"],
            original_transcript=raw_voice_result["original_transcript"],
            english_translation=raw_voice_result["english_translation"],
            facts=facts,
            confidence=0.98 if groq_dynamic else 0.92,
            seo_description_english=seo_en,
            seo_description_hindi=seo_hi,
            seo_tags=seo_tags
        )
    except Exception as e:
        logger.exception("Voice processing failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Voice processing error: {str(e)}"
        )


@app.post(
    "/api/v1/voice/tts",
    response_model=TTSResponse,
    summary="Synthesize speech audio from text"
)
def synthesize_speech_endpoint(request: TTSRequest):
    """
    Multilingual Text-to-Speech (TTS):
    Synthesizes regional text into audio speech via Sarvam AI (bulbul:v1), local pyttsx3, or browser Web Speech.
    """
    try:
        res = speech_service.text_to_speech(
            text=request.text,
            language_code=request.language_code or "en-IN",
            speaker_gender=request.speaker_gender or "female",
            speech_rate=request.speech_rate or 1.0
        )
        return TTSResponse(**res)
    except Exception as e:
        logger.exception("TTS processing failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"TTS synthesis error: {str(e)}"
        )


# ============================================================================
# 3. AI PRODUCT IMAGE STUDIO (PS FEATURE 5)
# ============================================================================

@app.post(
    "/api/v1/image/enhance",
    response_model=ImageEnhanceResponse,
    summary="AI studio enhancement and background removal"
)
def enhance_image_endpoint(request: ImageEnhanceRequest):
    """
    Product Image Studio:
    AI Background Removal -> Auto-framing & Crop -> 1080x1080 Studio Canvas -> White Background -> Lighting/Contrast Tuning.
    """
    try:
        enhanced_b64, orig_dims, canvas_dims, bg_removed, vision_meta = process_image_base64(
            image_base64=request.image_base64,
            padding=request.padding,
            brightness=request.brightness,
            contrast=request.contrast,
            sharpness=request.sharpness,
            canvas_size=request.target_canvas_size,
            keep_mask_base64=request.keep_mask_base64,
            erase_mask_base64=request.erase_mask_base64
        )

        return ImageEnhanceResponse(
            success=True,
            enhanced_image_base64=enhanced_b64,
            original_dimensions=orig_dims,
            canvas_dimensions=canvas_dims,
            background_removed=bg_removed,
            segmentation_model=vision_meta.get("segmentation_model"),
            detected_category=vision_meta.get("detected_category"),
            detected_material=vision_meta.get("detected_material"),
            detected_color=vision_meta.get("detected_color"),
            detected_colors=vision_meta.get("detected_colors", []),
            suggested_title=vision_meta.get("suggested_title"),
            suggested_description_en=vision_meta.get("suggested_description_en"),
            suggested_description_hi=vision_meta.get("suggested_description_hi"),
            visual_seo_tags=vision_meta.get("visual_seo_tags", []),
            estimated_labor_hours=float(vision_meta.get("estimated_labor_hours", 16.0)),
            estimated_material_cost=float(vision_meta.get("estimated_material_cost", 250.0)),
            dimensions=vision_meta.get("dimensions", "30 cm x 25 cm"),
            esg_score=vision_meta.get("esg_score"),
            carbon_offset_kg=vision_meta.get("carbon_offset_kg"),
            vision_engine=vision_meta.get("vision_engine", "Local MobileNetV3 + Colorimetry")
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except RuntimeError as re_err:
        logger.error(f"BiRefNet segmentation error: {re_err}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(re_err)
        )
    except Exception as e:
        logger.exception("Image enhancement failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Image enhancement failed. Please try a different image."
        )


@app.post("/api/v1/image/enhance-file", summary="Enhance uploaded image file")
async def enhance_image_upload(file: UploadFile = File(...)):
    """Uploads and enhances raw image file, returning a transparent PNG image stream."""
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Only image files (JPEG, PNG, WEBP) are supported.")
        from PIL import Image
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image file exceeds 10MB limit.")
        img = Image.open(io.BytesIO(contents))
        img.load()
        enhanced_img, _ = enhance_product_image_pil(img)
        
        buf = io.BytesIO()
        enhanced_img.save(buf, format="PNG")
        buf.seek(0)
        
        from fastapi.responses import StreamingResponse
        return StreamingResponse(buf, media_type="image/png")
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("File enhancement failed.")
        raise HTTPException(status_code=400, detail="Invalid or corrupt image file.")


# ============================================================================
# 4. AI AUTO-CATALOGER (PS FEATURE 6)
# ============================================================================

@app.post(
    "/api/v1/catalog/generate",
    response_model=ProductCatalogResponse,
    summary="Generate complete digital product catalog"
)
def generate_catalog_endpoint(request: CatalogGenerationRequest):
    """Combines image + translated voice + structured facts to generate editable e-commerce product catalog."""
    try:
        artisan_info = None
        if request.artisan_id:
            art_profile = registry.get_artisan_by_id(request.artisan_id)
            if art_profile:
                artisan_info = art_profile.model_dump()

        response = catalog_service.generate_catalog(request, artisan_info)
        return response
    except Exception as e:
        logger.exception("Catalog generation failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Catalog generation error: {str(e)}"
        )


# ============================================================================
# 5. DYNAMIC FAIR-PRICE ASSISTANT (PS FEATURE 7)
# ============================================================================

@app.post(
    "/api/v1/pricing/recommend",
    response_model=PricingResponse,
    summary="Recommend fair non-exploitative price points"
)
def recommend_price(request: PricingRequest):
    """Calculates fair price range (Floor, Recommended, Ceiling) using material cost, labor hours, and market similarity."""
    try:
        return pricing_engine.calculate_recommendation(request)
    except Exception as e:
        logger.exception("Failed to calculate price recommendation.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pricing calculation error: {str(e)}"
        )


# ============================================================================
# 6. DIGITAL CRAFT IDENTITY & ARTISAN PROFILES (PS FEATURE 8)
# ============================================================================

@app.get("/api/v1/artisans", response_model=List[ArtisanProfile], summary="List all verified artisans")
def list_artisans():
    """Returns list of registered artisans and their digital craft identities."""
    return registry.get_all_artisans()


@app.get("/api/v1/artisans/{artisan_id}", response_model=ArtisanProfile, summary="Get artisan profile by ID")
def get_artisan_profile(artisan_id: str):
    """Returns detailed craft identity profile for a specific artisan."""
    profile = registry.get_artisan_by_id(artisan_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Artisan not found")
    return profile


@app.post("/api/v1/artisans", response_model=ArtisanProfile, summary="Register new artisan")
def create_artisan_profile(request: ArtisanCreateRequest):
    """Creates a new digital craft identity profile."""
    return registry.create_artisan(request)


# ============================================================================
# 7. DIGITAL MARKETPLACE PRODUCTS
# ============================================================================

@app.post("/api/v1/products", summary="Publish product to marketplace")
def publish_product(product: ProductCatalogResponse):
    """Publishes verified and artisan-confirmed product to digital marketplace."""
    return registry.save_product(product)


@app.get("/api/v1/products", summary="Search and list marketplace products")
def list_marketplace_products(
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search query")
):
    """Lists published marketplace products."""
    return registry.get_all_products(category=category, search=search)


# ============================================================================
# 8. B2B BULK MARKETPLACE & AI MATCHING (PS FEATURE 9 & 10)
# ============================================================================

@app.post("/api/v1/buyer/requirements", response_model=BuyerRequirement, summary="Submit B2B bulk requirement")
def submit_buyer_requirement(req: BuyerRequirement):
    """Submits a new B2B bulk requirement (e.g. '500 handmade bamboo baskets under ₹1,500/unit')."""
    return registry.add_buyer_requirement(req)


@app.get("/api/v1/buyer/requirements", response_model=List[BuyerRequirement], summary="List buyer requirements")
def list_buyer_requirements():
    """Lists all active B2B bulk requirements."""
    return registry.get_all_buyer_requirements()


@app.post("/api/v1/matching/match-artisans", response_model=MatchResponse, summary="Match artisans for bulk requirement")
def match_artisans(requirement: BuyerRequirement):
    """
    AI Artisan-Buyer Matching:
    Ranks suitable artisans with explainable multi-factor scoring (Product Similarity, Price, Capacity, Location, Quantity).
    Also generates collaborative artisan capacity clusters if order quantity requires pooled capacity.
    """
    try:
        artisans = registry.get_all_artisans()
        individual_matches = matching_engine.match_artisans_for_requirement(
            requirement=requirement,
            artisans=artisans,
            products_map=registry.products
        )
        
        # Form collaborative capacity clusters
        clusters = clustering_engine.form_capacity_clusters(
            requirement=requirement,
            matched_artisans=individual_matches
        )

        return MatchResponse(
            requirement=requirement,
            total_artisans_evaluated=len(artisans),
            individual_matches=individual_matches,
            recommended_clusters=clusters
        )
    except Exception as e:
        logger.exception("Matching calculation failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Matching calculation error: {str(e)}"
        )


# ============================================================================
# 9. ARTISAN CLUSTERING & CAPACITY POOLING (PS FEATURE 13)
# ============================================================================

@app.post("/api/v1/matching/capacity-pool", response_model=List[CapacityClusterResult], summary="Recommend artisan capacity clusters")
def capacity_pool_endpoint(requirement: BuyerRequirement):
    """Generates collaborative artisan clusters to fulfill large bulk orders."""
    try:
        artisans = registry.get_all_artisans()
        individual_matches = matching_engine.match_artisans_for_requirement(
            requirement=requirement,
            artisans=artisans,
            products_map=registry.products
        )
        return clustering_engine.form_capacity_clusters(
            requirement=requirement,
            matched_artisans=individual_matches
        )
    except Exception as e:
        logger.exception("Clustering failed.")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 10. DIRECT ARTISAN CONTACT & NEGOTIATION (PS FEATURE 11)
# ============================================================================

@app.post("/api/v1/contact/inquire", response_model=DirectContactInquiry, summary="Direct buyer-to-artisan contact")
def create_contact_inquiry(inquiry: DirectContactInquiry):
    """Sends direct inquiry or bulk order negotiation request to the artisan with consent management."""
    return registry.add_contact_inquiry(inquiry)


@app.get("/api/v1/contact/inquiries", response_model=List[DirectContactInquiry], summary="List contact inquiries")
def get_contact_inquiries(artisan_id: Optional[str] = Query(None)):
    """Lists buyer contact inquiries, optionally filtered by artisan."""
    return registry.get_inquiries(artisan_id=artisan_id)


# ============================================================================
# 11. DEMAND INTELLIGENCE (PS FEATURE 12)
# ============================================================================

@app.get("/api/v1/demand/insights", response_model=DemandIntelligenceResponse, summary="Get market demand intelligence")
def get_demand_intelligence():
    """Aggregates buyer searches, inquiries, and bulk requirements to provide real-time demand insights and production advice."""
    try:
        return demand_engine.compute_demand_insights(
            buyer_requirements=registry.buyer_requirements,
            products_catalog=list(registry.products.values())
        )
    except Exception as e:
        logger.exception("Demand intelligence computation failed.")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 12. AI BUSINESS COPILOT CHATBOT (MULTILINGUAL ADVISOR)
# ============================================================================

@app.post("/api/v1/chat", response_model=ChatResponse, summary="Chat with TIRTHA AI Business Copilot")
def chat_endpoint(request: ChatRequest):
    """
    Conversational Copilot for artisans & buyers.
    Provides advice on fair pricing, ONDC/GeM linkage, capacity guilds, and welfare schemes.
    Optionally synthesizes speech in regional Indian languages via Sarvam AI bulbul:v3.
    """
    try:
        messages_dict = [{"role": m.role, "content": m.content} for m in request.messages]
        chat_result = chat_with_groq(
            messages=messages_dict,
            language=request.language or "en",
            context=request.context
        )
        
        reply_text = chat_result.get("reply", "")
        suggested_actions = chat_result.get("suggested_actions", [])
        provider = chat_result.get("provider", "Groq LPU")

        audio_b64 = None
        if request.synthesize_speech and reply_text:
            lang_code = "hi-IN" if request.language in ["hi", "hindi"] else ("te-IN" if request.language in ["te", "telugu"] else "en-IN")
            import re
            clean_speech = re.sub(r'[#*`_~]', '', reply_text)
            tts_res = speech_service.text_to_speech(text=clean_speech[:350], language_code=lang_code, speaker_gender="female")
            if tts_res.get("success"):
                audio_b64 = tts_res.get("audio_base64")

        return ChatResponse(
            reply=reply_text,
            language=request.language or "en",
            suggested_actions=suggested_actions,
            audio_base64=audio_b64,
            provider=provider
        )
    except Exception as e:
        logger.exception("Chatbot copilot error.")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 13. HEARASSIST EMPOWERMENT HUB (DEAF & HARD-OF-HEARING ARTISANS)
# ============================================================================

@app.get("/api/v1/hearassist/empowerment", summary="Get deaf-accessible craft pathways and government schemes")
def get_hearassist_empowerment_data():
    """Returns guided skill pathways for the 5 craft categories and government empowerment schemes for deaf artisans."""
    data_path = Path(__file__).resolve().parent / "data" / "hearassist_empowerment.json"
    if not data_path.exists():
        raise HTTPException(status_code=404, detail="HearAssist empowerment dataset not found.")
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================================
# 13B. CRYPTOGRAPHIC CRAFT PASSPORT (CANONICAL SHA-256 INTEGRITY)
# ============================================================================

@app.post("/api/v1/passport/hash", summary="Compute canonical SHA-256 Craft Passport hash")
def generate_passport_hash(payload: Dict[str, Any]):
    """Computes a canonical SHA-256 digest over product & provenance fields without fabricating on-chain txs."""
    import hashlib
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = "0x" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return {
        "canonical_payload": canonical,
        "sha256_hash": digest,
        "local_status": "GENERATED",
        "on_chain_status": "UNAVAILABLE",
        "on_chain_note": "No live blockchain RPC or smart contract is configured in this local environment."
    }


@app.post("/api/v1/passport/verify", summary="Verify canonical Craft Passport SHA-256 integrity")
def verify_passport_hash(payload: Dict[str, Any]):
    """Recomputes canonical SHA-256 hash over submitted record and compares with expected_hash."""
    import hashlib
    expected_hash = str(payload.get("expected_hash", "")).strip().lower()
    record = payload.get("record")
    if not expected_hash or not isinstance(record, dict):
        raise HTTPException(status_code=400, detail="Both 'expected_hash' and 'record' dict are required.")
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    computed = ("0x" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()).lower()
    verified = (computed == expected_hash)
    return {
        "verified": verified,
        "computed_hash": computed,
        "expected_hash": expected_hash,
        "local_status": "VERIFIED" if verified else "TAMPER_DETECTED",
        "on_chain_status": "UNAVAILABLE",
        "on_chain_note": "Local SHA-256 integrity verified; no live blockchain transaction was queried."
    }


# ============================================================================
# 14. SUPABASE AUTHENTICATION (EMAIL/PASSWORD, MAGIC LINK, GOOGLE OAUTH)
# ============================================================================

@app.get("/api/v1/auth/status", summary="Check Supabase Auth configuration status")
def auth_status(redirect_to: Optional[str] = Query(None)):
    """Returns whether live Supabase Auth is configured and provides Google OAuth redirect URL if active."""
    return get_auth_status(redirect_to=redirect_to)


@app.post("/api/v1/auth/signup", response_model=AuthResponse, summary="Register a new TIRTHA account via Supabase")
def auth_signup(request: AuthSignUpRequest):
    """Creates a new Artisan, HearAssist Deaf Artisan, or B2B Buyer account."""
    res = signup_user(request)
    if not res.success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=res.message)
    return res


@app.post("/api/v1/auth/login", response_model=AuthResponse, summary="Sign in with email and password")
def auth_login(request: AuthLoginRequest):
    """Authenticates a user via Supabase Auth (or Local Preview when Supabase keys are unset)."""
    res = login_user(request)
    if not res.success:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=res.message)
    return res


@app.post("/api/v1/auth/otp", response_model=AuthResponse, summary="Send passwordless Magic Link via Supabase")
def auth_magic_link(request: AuthMagicLinkRequest):
    """Sends a visual email Magic Link (no voice OTP) via Supabase Auth."""
    res = send_magic_link(request)
    if not res.success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=res.message)
    return res


@app.get("/api/v1/auth/me", summary="Get current authenticated user from Bearer token")
def auth_me(authorization: Optional[str] = Header(None)):
    """Verifies Bearer JWT against Supabase Auth (or Local Preview) and returns the user profile."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Bearer token")
    token = authorization.split(" ", 1)[1].strip()
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session")
    return user


@app.post("/api/v1/auth/logout", summary="Sign out current user")
def auth_logout(authorization: Optional[str] = Header(None)):
    """Revokes the Supabase session if active."""
    token = authorization.split(" ", 1)[1].strip() if authorization and " " in authorization else None
    return logout_user(token)



