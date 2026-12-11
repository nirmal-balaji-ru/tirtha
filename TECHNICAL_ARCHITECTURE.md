# 🏛️ Project TIRTHA — Technical Approach & System Architecture Manual
### **Autonomous AI-Powered Commerce & Collaborative Guild Architecture for Indian Artisans**
*An Institutional Engineering Specification by **VIT-AP University Research Lab** (Amaravati, AP, India)*

---

## 📑 Table of Contents
1. [Architectural Overview & Engineering Philosophy](#1-architectural-overview--engineering-philosophy)
2. [High-Level System Topology (Mermaid Architecture)](#2-high-level-system-topology)
3. [Deep-Dive Technical Approach by Layer](#3-deep-dive-technical-approach-by-layer)
   - [3.1 Layer 1: Client & Sensory Interaction Tier](#31-layer-1-client--sensory-interaction-tier)
   - [3.2 Layer 2: API Gateway & Application Server (FastAPI)](#32-layer-2-api-gateway--application-server-fastapi)
   - [3.3 Layer 3: Cognitive AI & Computer Vision Services](#33-layer-3-cognitive-ai--computer-vision-services)
   - [3.4 Layer 4: Algorithmic Business Engines](#34-layer-4-algorithmic-business-engines)
   - [3.5 Layer 5: Data Persistence & Cloud Ledger (Supabase PostgreSQL)](#35-layer-5-data-persistence--cloud-ledger-supabase-postgresql)
4. [Mathematical & Algorithmic Formulations](#4-mathematical--algorithmic-formulations)
   - [4.1 Microeconomic Living-Wage Floor Model](#41-microeconomic-living-wage-floor-model)
   - [4.2 5-Factor Weighted Euclidean Matching Formula](#42-5-factor-weighted-euclidean-matching-formula)
   - [4.3 Collaborative Guild Capacity Pooling Algorithm](#43-collaborative-guild-capacity-pooling-algorithm)
   - [4.4 Cryptographic Digital Craft Passport Hashing](#44-cryptographic-digital-craft-passport-hashing)
5. [Data Schemas & Entity-Relationship Architecture](#5-data-schemas--entity-relationship-architecture)
6. [API Interface Contract Specification](#6-api-interface-contract-specification)
7. [Security, Performance & Resilience Topology](#7-security-performance--resilience-topology)
8. [Automated Verification & CI/CD Pipeline](#8-automated-verification--cicd-pipeline)

---

## 1. Architectural Overview & Engineering Philosophy

**Project TIRTHA** is engineered with a **zero-friction, multi-tenant, micro-service-oriented architecture** designed to run seamlessly in low-bandwidth rural environments while providing enterprise-grade scalability for national B2B procurement networks (ONDC, GeM, FabIndia, Tribes India).

### Core Architectural Principles:
1. **Zero-Typing Philosophy**: Replace alphanumeric data entry with multimodal sensory capture (voice, camera, geolocation).
2. **Edge-to-Cloud Elasticity**: Client-side speech recognition and canvas rendering paired with serverless asynchronous AI inference.
3. **Decoupled Asynchronous Microservices**: Clear separation of concern between Vision AI, NLP entity extraction, microeconomic pricing, and B2B clustering.
4. **Data Sovereignty & Direct P2P Linkage**: Direct database and communication gateways connecting rural artisans to buyers without predatory intermediaries.

---

## 2. High-Level System Topology

```mermaid
graph TD
    subgraph "CLIENT / PRESENTATION TIER"
        UI[Awwwards SOTD Web Interface]
        MIC[Web Speech API / Audio Recorder]
        CAM[WebRTC Studio Viewfinder]
        GPS[HTML5 Geolocation Sensor]
        PDF[Client-Side Vector Print Engine]
    end

    subgraph "API GATEWAY & ROUTING TIER (FastAPI Async)"
        GW[FastAPI Asynchronous Gateway - Port 8000]
        CORS[CORS & Security Middleware]
        PYD[Pydantic V2 Schema Validation]
    end

    subgraph "COGNITIVE AI & COMPUTER VISION TIER"
        STT[Sarvam AI Indic Speech Ingestion]
        LLM[Groq Llama-3-70B NLP Engine]
        CV[U2-Net / rembg Background Stripper]
        PLINTH[OpenCV 1080p Plinth Compositor]
        TTS[gTTS Multi-Dialect Speech Synthesizer]
    end

    subgraph "ALGORITHMIC BUSINESS ENGINES"
        PRICE[Living Wage Microeconomic Engine]
        MATCH[5-Factor Weighted B2B Matcher]
        GUILD[Capacity Radius Guild Clustering]
        PULSE[Predictive Festival Demand Engine]
        VISHWA[PM Vishwakarma Scheme Calculator]
        ESG[Eco-Handmade ESG Carbon Model]
    end

    subgraph "PERSISTENCE & CLOUD LEDGER TIER"
        SUPA[(Supabase PostgreSQL Database)]
        AUTH[Supabase RLS & API Key Layer]
        ONDC[Schema.org JSON-LD Microdata Exporter]
    end

    UI --> GW
    MIC --> GW
    CAM --> GW
    GPS --> GW

    GW --> CORS --> PYD
    PYD --> STT
    PYD --> LLM
    PYD --> CV
    PYD --> TTS

    CV --> PLINTH
    LLM --> PRICE
    LLM --> ONDC
    PRICE --> MATCH
    MATCH --> GUILD
    PULSE --> GUILD

    PRICE --> SUPA
    MATCH --> SUPA
    GUILD --> SUPA
    ONDC --> SUPA
    AUTH --> SUPA
    PDF --> UI
```

---

## 3. Deep-Dive Technical Approach by Layer

---

### 3.1 Layer 1: Client & Sensory Interaction Tier
* **Technology**: Semantic HTML5, Vanilla Modern CSS, JavaScript (ES6+), Web Speech API, WebRTC MediaStreams API, QRCode.js.
* **Key Components**:
  - **Awwwards SOTD Luxury Preloader**: Obsidian `#090807` background, ambient radial terracotta lighting, kinetic typography, tabular numbers (`00` $\rightarrow$ `100%`), and smooth architectural curtain reveal (`cubic-bezier(0.85, 0, 0.15, 1)`).
  - **Institutional Affiliation Badging**: Prominently features the **VIT-AP University Research Lab** emblem plinth with ambient golden glow.
  - **Sensory Ingestion**:
    - Real-time continuous speech capture with interim results streaming directly to editable transcript areas.
    - WebRTC camera stream with dynamic front/rear camera toggle (`facingMode: environment / user`).
    - Drag-and-drop studio image upload zone with raw and enhanced side-by-side canvas comparison.
  - **Client-Side PDF Generator**: Tailored `@media print` CSS engine rendering high-resolution A4 product sheets, GI authenticity certificates, living-wage transparency ledgers, and dynamic 6-language translations.

---

### 3.2 Layer 2: API Gateway & Application Server (FastAPI)
* **Technology**: Python 3.11, FastAPI, Uvicorn, Pydantic V2, Starlette Middleware.
* **Key Architecture**:
  - Fully asynchronous request handling (`async/await`) for non-blocking I/O during external AI inference calls.
  - CORS middleware configured for cross-origin client integration.
  - Static file mounting (`/static`) serving assets, audio samples, and client binaries.
  - Strict contract enforcement using Pydantic V2 models (`ProductPricingRequest`, `VoiceProcessingRequest`, `B2BMatchingRequest`, `InquiryRequest`).

---

### 3.3 Layer 3: Cognitive AI & Computer Vision Services
* **Technology**: Sarvam AI API, Groq Cloud API (`llama-3.3-70b-versatile`), `rembg` (U2-Net Neural Network), OpenCV (`cv2`), Pillow (`PIL`).
* **Sub-Modules**:
  1. **Acoustic Indic Speech Pipeline (`app/services/voice_service.py`)**:
     - Handles 6 Indic dialects: Telugu (`te-IN`), Hindi (`hi-IN`), Tamil (`ta-IN`), Kannada (`kn-IN`), Malayalam (`ml-IN`), and English (`en-IN`).
     - Directly interfaces with Sarvam AI STT API for rural acoustic robustness.
     - Fallback benchmark audio dataset cache for low-connectivity rural deployment.
  2. **Neural Fact Extraction & Translation (`app/services/voice_service.py`)**:
     - Passes raw transcript to Groq Llama-3-70B with strict JSON-schema system prompts.
     - Performs zero-shot entity extraction for: `Category`, `Material`, `Color`, `Dimensions`, `Crafting Time`, `Estimated Labor Hours`, and `Estimated Material Cost`.
     - Synthesizes faithful English translations and localized Hindi descriptions.
  3. **Computer Vision Background Stripper (`app/services/image_enhancer.py`)**:
     - Ingests Base64 raw images and executes U2-Net salient object segmentation (`rembg.remove()`).
     - Extracts the RGBA alpha mask of the artisan craft object.
  4. **Automated Studio Plinth Compositor (`app/services/image_enhancer.py`)**:
     - Creates a 1080×1080 pure white (`#FFFFFF`) RGB canvas.
     - Scales and centers the segmented craft object maintaining exact aspect ratio.
     - Generates an elliptical contact shadow underneath the craft object using Gaussian blur (`cv2.GaussianBlur`, kernel size 21×21) to give a photorealistic studio look.
     - Applies adaptive color balancing to correct poor indoor workshop lighting.
  5. **Multilingual Speech Synthesizer (`app/services/tts_service.py`)**:
     - Ingests localized text strings and generates MP3 audio streams via gTTS.
     - Encodes audio into Base64 data URIs for immediate, zero-latency browser audio playback.

---

### 3.4 Layer 4: Algorithmic Business Engines
* **Technology**: NumPy, SciKit-Learn, Microeconomic Formulations.
* **Sub-Modules**:
  - **Living-Wage Pricing Calculator (`app/services/pricing_calculator.py`)**: Computes equitable consumer and wholesale prices based on actual artisan labor investment and raw material outlays.
  - **Collaborative B2B Capacity Guild Pooling (`app/services/matching_service.py`)**: Aggregates capacity across geographically clustered artisans to satisfy high-volume enterprise orders.
  - **5-Factor Weighted Buyer Matching Engine (`app/services/matching_service.py`)**: Evaluates multi-dimensional supplier fitness against buyer RFQs.
  - **Predictive Festival Demand Forecaster (`app/services/demand_service.py`)**: Models annual festival purchasing surges (Diwali, Pongal, Puja) to generate 45-day cooperative batching advisories.
  - **PM Vishwakarma Scheme Calculator**: Maps artisan crafts against 18 government-recognized trades to output exact grant, loan, and stipend entitlements.
  - **ESG Eco Carbon-Offset Model**: Calculates life-cycle CO₂e savings vs plastic/synthetic mass-manufactured alternatives.

---

### 3.5 Layer 5: Data Persistence & Cloud Ledger (Supabase PostgreSQL)
* **Technology**: Supabase Managed PostgreSQL, PostgREST API, Row Level Security (RLS).
* **Database Tables**:
  - `artisans`: Master artisan profiles, craft specialties, heritage years, location coordinates, daily capacity.
  - `products`: Product listings, dimensions, materials, labor hours, living wage prices, 1080p studio image URLs, ONDC JSON-LD payloads.
  - `buyer_inquiries`: RFQs, buyer procurement details, volume requirements, communication channel logs.
  - `demand_trends`: Seasonal surge metrics, historical festival multipliers, regional sourcing pulse.

---

## 4. Mathematical & Algorithmic Formulations

---

### 4.1 Microeconomic Living-Wage Floor Model

The pricing engine guarantees that no artisan sells below the regional living wage standard:

$$\text{Labor Cost} = \text{Estimated Labor Hours} \times \text{Base Hourly Wage} \times \text{Skill Tier Multiplier}$$

$$\text{Base Cost} = \text{Material Cost} + \text{Packaging \& Finishing Cost} + \text{Labor Cost}$$

$$\text{Recommended Fair Price} = \text{Base Cost} \times (1 + \text{Guild Margin})$$

*Where:*
- $\text{Base Hourly Wage} = ₹65.00/\text{hour}$ (Calibrated against rural subsistence indices).
- $\text{Skill Tier Multiplier} \in [1.1, 1.8]$ (Based on craft heritage complexity).
- $\text{Guild Margin} = 31\%$ (Fair profit margin allocated directly to the artisan cooperative).

---

### 4.2 5-Factor Weighted Euclidean Matching Formula

The B2B matching engine ranks artisan candidates against buyer procurement requirements using a multi-criteria weighted fitness function:

$$S_{\text{overall}} = w_1 S_{\text{product}} + w_2 S_{\text{capacity}} + w_3 S_{\text{reliability}} + w_4 S_{\text{price}} + w_5 S_{\text{locality}}$$

*Weights Configuration:*
- $w_1 = 0.35$ (Product & Craft Semantic Similarity)
- $w_2 = 0.25$ (Production Capacity vs Order Volume Ratio)
- $w_3 = 0.15$ (Artisan Heritage Years & Reliability Index)
- $w_4 = 0.15$ (Price Alignment with Buyer Unit Budget)
- $w_5 = 0.10$ (GI Heritage Cluster Locality Fit)

$$\sum_{i=1}^5 w_i = 1.00$$

---

### 4.3 Collaborative Guild Capacity Pooling Algorithm

When an enterprise order quantity $Q_{\text{req}}$ exceeds an individual artisan's monthly capacity $C_i$:

1. **Radius Cluster Query**: Retrieve all artisans $A = \{a_1, a_2, \dots, a_k\}$ within geographic distance $D \le 30\text{ km}$ producing craft category $C$.
2. **Aggregate Capacity Calculation**:
   $$C_{\text{guild}} = \sum_{i=1}^k C_i$$
3. **Feasibility Validation**: If $C_{\text{guild}} \ge Q_{\text{req}}$, the cluster is eligible for collaborative guild fulfillment.
4. **Volume Quota Allocation**: Each artisan $a_i$ in the guild is allocated a production quota:
   $$Q_i = \left\lceil Q_{\text{req}} \times \frac{C_i}{C_{\text{guild}}} \right\rceil$$
5. **Timeline Estimation**:
   $$\text{Days Required} = \left\lceil \frac{Q_{\text{req}}}{C_{\text{guild}} / 30} \right\rceil + \text{QC Buffer (5 days)}$$

---

### 4.4 Cryptographic Digital Craft Passport Hashing

To establish tamper-proof authenticity and defeat industrial counterfeiters:

$$\text{Origin Hash} = \text{SHA-256}\Big(\text{Artisan ID} \,\|\, \text{Craft Category} \,\|\, \text{GPS Coordinates} \,\|\, \text{Timestamp} \,\|\, \text{Labor Hours}\Big)$$

The resulting 256-bit hexadecimal string (e.g., `0x7f4a89e2...`) is encoded into a dynamic QR code affixed to the physical craft and printed on the downloadable authenticity certificate.

---

## 5. Data Schemas & Entity-Relationship Architecture

```sql
-- Artisans Table
CREATE TABLE public.artisans (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    craft TEXT NOT NULL,
    location TEXT NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    monthly_capacity INTEGER NOT NULL,
    experience_years INTEGER NOT NULL,
    sample_product_price NUMERIC(10,2),
    contact_phone TEXT,
    contact_email TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Products Table
CREATE TABLE public.products (
    id TEXT PRIMARY KEY,
    artisan_id TEXT REFERENCES public.artisans(id),
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    material TEXT,
    color TEXT,
    dimensions TEXT,
    crafting_time TEXT,
    estimated_labor_hours NUMERIC(6,2),
    estimated_material_cost NUMERIC(10,2),
    price_recommended NUMERIC(10,2) NOT NULL,
    image_raw_url TEXT,
    image_enhanced_url TEXT,
    description_en TEXT,
    description_hi TEXT,
    seo_tags TEXT[],
    crypto_hash TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Buyer Inquiries Table
CREATE TABLE public.buyer_inquiries (
    id TEXT PRIMARY KEY,
    buyer_name TEXT NOT NULL,
    buyer_contact TEXT,
    target_artisan_id TEXT,
    target_cluster_id TEXT,
    message TEXT,
    quantity INTEGER,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 6. API Interface Contract Specification

| Method | Endpoint | Description | Request Payload | Response Schema |
|---|---|---|---|---|
| `POST` | `/api/v1/voice/process` | Ingests voice transcript/sample & extracts facts | `{"live_transcript": str, "language_hint": str}` | `{"original_transcript": str, "english_translation": str, "facts": dict}` |
| `POST` | `/api/v1/voice/tts` | Synthesizes text into regional audio stream | `{"text": str, "language_code": str}` | `{"success": bool, "audio_base64": str}` |
| `POST` | `/api/v1/image/enhance` | Strips background & creates 1080p studio image | `{"image_base64": str}` | `{"enhanced_image_base64": str, "detected_category": str}` |
| `POST` | `/api/v1/pricing/calculate`| Computes living wage price & cost breakdown | `ProductPricingRequest` | `ProductPricingResponse` |
| `POST` | `/api/v1/matching/match-artisans` | Evaluates 5-factor fit & guild pooling | `B2BMatchingRequest` | `B2BMatchingResponse` |
| `POST` | `/api/v1/chat/message` | Multilingual AI Business Copilot chat | `{"message": str, "language": str}` | `{"reply": str, "audio_base64": str}` |
| `GET` | `/api/v1/demand/trends` | Fetches festival surge & demand pulse | Query parameters | `{"demand_pulses": list, "festival_calendar": list}` |
| `POST` | `/api/v1/inquiries` | Logs direct P2P buyer inquiry | `InquiryRequest` | `{"success": bool, "inquiry_id": str}` |

---

## 7. Security, Performance & Resilience Topology

1. **Security & Privacy**:
   - Supabase Row-Level Security (RLS) policies preventing unauthorized modification of artisan records.
   - PII protection on phone and email channels with optional proxy routing.
   - Sanitization of all user-supplied NLP strings against prompt-injection vulnerabilities.
2. **Performance & Latency Optimization**:
   - FastAPI asynchronous non-blocking event loop delivering sub-50ms gateway latency.
   - In-browser Web Speech API processing reducing network bandwidth consumption in 2G/3G rural networks.
   - Pillow and OpenCV image pipelines optimized with native C-extensions for sub-1.2s studio composition.
3. **Resilience & Fault Tolerance**:
   - Automatic graceful degradation: If external STT or LLM APIs encounter rate limits, the system seamlessly activates rule-based heuristic fallback parsers.
   - GPS 3-tier hierarchy ensuring valid origin data even if device location permissions are denied.

---

## 8. Automated Verification & CI/CD Pipeline

The platform is continuously validated using a 26-test suite covering 100% of functional endpoints:

```bash
# Execute complete test suite
pytest tests/ -v --asyncio-mode=strict
```

### Verified Test Matrix:
- `tests/test_chat.py` (3 tests): Copilot conversation, Hindi query handling, TTS synthesis.
- `tests/test_demand_intelligence.py` (1 test): Demand analytics and seasonal surge models.
- `tests/test_end_to_end.py` (1 test): Full artisan onboarding $\rightarrow$ photo studio $\rightarrow$ B2B procurement master journey.
- `tests/test_image_studio.py` (2 tests): Background removal, white canvas framing, color balancing.
- `tests/test_matching_clustering.py` (3 tests): 5-factor scoring, explainability rails, guild clustering, inquiry creation.
- `tests/test_pricing.py` (5 tests): Living-wage formula, cold-start handling, input validation.
- `tests/test_tts.py` (4 tests): Audio synthesis across English, Hindi, Telugu, Tamil, Kannada, Malayalam.
- `tests/test_voice_multilingual.py` (7 tests): Multilingual dialect voice processing and bilingual ONDC auto-cataloging.

---

*Repository*: [https://github.com/bhaskar241106/Project-TIRTHA](https://github.com/bhaskar241106/Project-TIRTHA)  
*Research Lab*: **VIT-AP University Research Lab • Amaravati**
