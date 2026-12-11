# 🏛️ Project TIRTHA — Complete Technical Architecture & Specification

> **Autonomous Digital Commerce, Voice AI, Multimodal Cataloging & Fair-Trade Infrastructure for Indian Artisans and Weavers**  
> *Developed as an institutional initiative for Smart India Hackathon & National Rural Livelihood Missions.*

---

## 📌 1. Executive Summary & Problem Context

Traditional Indian artisans and handloom weavers represent over **7 million skilled craftspeople** across rural India. Despite producing world-renowned GI-tagged crafts, they face severe systemic bottlenecks:
- **Language & Digital Illiteracy Barriers**: E-commerce cataloging requires typing descriptions in English, leading to exclusion from digital marketplaces (ONDC, GeM, Amazon Karigar, Etsy).
- **Middlemen Commission Extraction**: Artisans receive only **15–25%** of final retail prices, while predatory intermediaries capture up to 80% margins.
- **Seasonal Boom-and-Bust Revenue**: Revenue is restricted to annual melas (e.g. Surajkund, Shilparamam) with near-zero income for the remaining 300+ days.
- **Bulk Order Capacity Bottleneck**: Individual rural micro-workshops cannot fulfill 500+ unit corporate or government orders alone.

**Project TIRTHA** solves these challenges through an end-to-end autonomous, voice-first digital commerce platform powered by **Multimodal AI, Groq LPUs, Indic Voice AI, Computer Vision, and Collaborative Guild Clustering**.

---

## 🛠️ 2. Comprehensive Technology Stack

| Layer | Technologies & Frameworks | Purpose & Implementation |
| :--- | :--- | :--- |
| **Frontend UI / UX** | • HTML5 (Semantic5 Architecture)<br>• Vanilla CSS3 (Custom Neo-Brutalist Design System)<br>• Vanilla JavaScript (ES2023 Async/Await)<br>• WebRTC Camera API<br>• Web Speech Recognition API | High-contrast tactile interface, sub-second rendering, zero bulky UI library overhead, responsive across mobile viewfinders and desktop workstations. |
| **Backend & Web Framework** | • **FastAPI 0.109+**<br>• **Uvicorn ASGI**<br>• Pydantic v2 (Strict Data Validation)<br>• Starlette Middleware / CORS | High-throughput asynchronous Python microservice framework with auto-generated OpenAPI / Swagger specs. |
| **Database & Cloud Storage** | • **Supabase Cloud PostgreSQL**<br>• PostgREST Direct REST Engine<br>• JSON File Backup Persistence Layer | Relational database hosting artisans, products, buyer requirements, and procurement proposals with Row Level Security (RLS). |
| **Indic Voice AI & Speech Processing** | • **Sarvam AI** (`saaras:v3` STT, `bulbul:v3` Neural TTS)<br>• Browser Native Web Speech Synthesis<br>• Groq Dynamic Translation Engine | Speech-to-text, dialect detection, and human-like neural voice readout across Telugu, Hindi, Tamil, Kannada, Malayalam, and Gujarati. |
| **Reasoning & Multimodal LLMs** | • **Groq LPU Cloud** (7-Key Round-Robin Pool)<br>• `openai/gpt-oss-120b`<br>• `qwen/qwen3.8-27b` / `qwen/qwen3.6-27b`<br>• `groq/compound` | Sub-500ms dynamic entity extraction, bilingual SEO copywriting, and conversational artisan business copilot. |
| **Computer Vision & Image Studio** | • **OpenCV 4.9+** (CLAHE Lighting Recovery)<br>• **Pillow (PIL)** (1080×1080 Plinth Canvas)<br>• **MobileNetV3** (Visual Feature Extractor)<br>• **U2-Net / GrabCut** (Background Removal)<br>• Colorimetry HSV Analysis | Automatic studio enhancement, cluttered background removal, colorimetry detection, and photo-driven catalog generation. |
| **B2B Matchmaking & ML Search** | • **TF-IDF Vectorizer** (Scikit-Learn)<br>• **Cosine Similarity Embedding Engine**<br>• 5-Factor Neural Matchmaking Matrix<br>• Greedy Integer Capacity Guild Clustering | Ranks candidate artisans on 5 metrics and pools capacity to fulfill 500+ unit bulk orders. |
| **Serverless Deployment** | • **Vercel Serverless Functions** (`@vercel/python`)<br>• Optimized slim bundle (~35 MB)<br>• Dynamic `/tmp` write routing | Global low-latency edge deployment with zero server maintenance costs. |

---

## 🏗️ 3. End-to-End System Architecture

```mermaid
graph TD
    subgraph "1. Artisan Ingestion Tier (Voice & Vision)"
        A["Artisan Voice Input<br/>(Telugu/Hindi/Tamil/Kannada/Malayalam)"] --> B["Speech AI Engine<br/>(Sarvam STT + Web Speech)"]
        C["Raw Craft Photograph<br/>(WebRTC Camera / Drag-and-Drop)"] --> D["AI Image Studio<br/>(1080p Plinth + CLAHE + Vision)"]
    end

    subgraph "2. Autonomous Intelligence Tier (Groq LPU Pool)"
        B --> E["Dynamic Entity Extraction<br/>(openai/gpt-oss-120b on Groq)"]
        D --> E
        E --> F["Structured Product Fact Ledger<br/>(Category, Material, Dims, Labor Hours)"]
        E --> G["Bilingual E-Commerce SEO Engine<br/>(English & Hindi Copy + Search Tags)"]
    end

    subgraph "3. Non-Exploitative Fair-Price Matrix"
        F --> H["Living-Wage Floor Formula<br/>(Material Cost + Labor Wage + 31% Margin)"]
        H --> I["Verified Tripartite Price Matrix<br/>(Floor • Recommended • Boutique Ceiling)"]
    end

    subgraph "4. Persistence & Export Tier"
        G --> J["Supabase Cloud Database<br/>(PostgreSQL Relational Storage)"]
        I --> J
        J --> K["Downloadable PDF Catalog<br/>(Multi-Lingual GI Certificate)"]
        J --> L["Live Direct Marketplace Feed<br/>(ONDC / GeM / B2B Ready)"]
    end

    subgraph "5. Enterprise B2B Procurement Tier"
        M["Bulk Buyer Requirement<br/>(e.g. 500 units @ ₹1,500/unit)"] --> N["5-Factor Neural Matchmaker<br/>(Craft, Price, Capacity, Location, Lead-Time)"]
        J --> N
        N --> O["Collaborative Guild Capacity Pool<br/>(Greedy Integer Cluster Optimization)"]
        O --> P["Direct Sourcing Proposal Dispatch<br/>(Artisan Consent Protocol)"]
    end
```

---

## 🌟 4. Core Features & Functional Breakdown

### 🎙️ Feature 1: Multilingual Voice-First Ingestion & Live Speech Editor
- **Speech-to-Text in 6 Regional Languages**: Supports Telugu (తెలుగు), Hindi (हिन्दी), Tamil (தமிழ்), Kannada (ಕನ್ನಡ), Malayalam (മലയാളം), and English.
- **Live Visual Soundwave Visualizer & Streaming Transcript**: Words stream live into the console as the artisan speaks.
- **Interactive Speech/Text Editor**: Artisans can speak into the mic or type custom craft details directly.
- **Dynamic AI Extraction**: Powered by **Groq LPU (7-Key failover pool)**. Analyzes exact spoken words and extracts:
  - Exact Craft Category & Natural Material
  - Dimensions, Weight & Crafting Duration
  - Estimated Labor Hours & Raw Material Expenses
  - Bilingual SEO titles and descriptions in English and Devanagari Hindi.

---

### 📸 Feature 2: AI Product Image Studio (WebRTC & Drag-and-Drop)
- **Built-in WebRTC Live Viewfinder**: Direct smartphone or webcam capture with framing overlays and camera shutter flash.
- **Tactile Drag-and-Drop Zone**: Highlighted dashed drop zone for instant image dropping.
- **Studio 1080×1080 Canvas**: Auto-frames products onto standardized pure-white e-commerce plinths.
- **Adaptive Lighting Correction (CLAHE)**: Recovers intricate textures (wood grain, silk zari, terracotta clay) from uneven rural workshop lighting.
- **Gray-World Auto-White Balance**: Eliminates yellow/incandescent lighting casts.
- **Automatic Photo-to-Data Extraction**: Computer Vision analyzes colorimetry and textures to auto-populate the catalog form and fair pricing immediately upon photo upload.

---

### ⚖️ Feature 3: Non-Exploitative Fair-Price Matrix
Guarantees artisans are never underpaid by calculating living-wage compensation:

$$\text{Floor Price} = \text{Raw Material Cost} + \left(\frac{\text{Labor Hours}}{8} \times \text{Daily Living Wage (₹500)}\right)$$

$$\text{Recommended Selling Price} = \text{Floor Price} \times 1.31 \quad (+31\%\text{ Artisan Profit Margin})$$

$$\text{Boutique Ceiling Price} = \text{Recommended Price} \times 1.47 \quad (\text{Export / Premium Tier})$$

---

### 🤝 Feature 4: 5-Factor B2B Neural Matchmaker & Collaborative Guild Pooling
Solves the single-artisan capacity bottleneck by evaluating 5 quantitative dimensions:

$$\text{Overall Match Score} = (0.35 \times \text{Craft Fit}) + (0.25 \times \text{Price Alignment}) + (0.15 \times \text{Capacity}) + (0.15 \times \text{Location}) + (0.10 \times \text{Lead Time})$$

- **Collaborative Capacity Guild Pooling**: Automatically clusters multiple neighboring artisans into regional collectives (e.g. *Andhra Pradesh Regional Basket Artisans Collective*) to aggregate pooled monthly capacity and fulfill 500+ unit bulk corporate orders with calculated blended rates.
- **Consent-Driven Direct Proposal Dispatch**: Buyers can dispatch binding purchase proposals with mobilization advances directly to artisans.

---

### 📄 Feature 5: Multilingual Downloadable PDF Catalog & GI Certificate
- One-click export of a high-resolution, printable **A4 E-Commerce Catalog & GI Authenticity Certificate**.
- **Dynamic 6-Language Switcher**: Generates full product stories in English, Telugu, Hindi, Tamil, Kannada, or Malayalam.
- Includes 1080×1080 studio photo, specifications ledger, living-wage transparency matrix, unique reference ID (`REF: TRT-2026-XXXXX`), and official Vocal for Local seal.

---

### 🤖 Feature 6: TIRTHA AI Advisor / Chatbot Copilot
- **Floating Intelligent Copilot**: Powered by Groq 7-key LLM pool and Sarvam Neural Voice TTS (`bulbul:v3`).
- **Expert Guidance**: Advises artisans on fair pricing formulas, ONDC/GeM market linkage, collaborative guild pooling, and government schemes (**PM Vishwakarma Toolkit & Credit Schemes**, Mudra Loans, Shilp Guru Awards).

---

### 🔐 Feature 7: Cryptographic Digital Craft Passport & Anti-Counterfeiting Verification
- **Cryptographic Hash & Dynamic QR Code**: Every product tag and certificate carries an immutable verification hash (e.g. `0x7f4a...89e2`).
- **Consumer Transparency**: When buyers scan the QR code, it verifies the artisan's identity, GPS workshop coordinates (`16.4971° N, 80.5002° E`), 100% manual craft hours, and living wage compliance.
- **Anti-Counterfeiting Protection**: Prevents mass-manufactured synthetic mill fakes from diluting authentic GI heritage crafts.

---

### 🏛️ Feature 8: PM Vishwakarma One-Click Scheme Eligibility Calculator
- **Direct MSME Benefit Assessment**: Built directly into the platform navigation and copilot across all 18 eligible craft trades (potters, weavers, basket makers, sculptors, blacksmiths).
- **Comprehensive Benefit Ledger**:
  - 🛠️ **₹15,000 Toolkit Incentive Grant (100% free subsidy)**
  - 💳 **₹3,00,000 Collateral-Free Credit** @ 5% subsidized interest (Tranche 1: ₹1L, Tranche 2: ₹2L)
  - 🎓 **Skill Training Stipend** (₹500/day for 5–7 days basic training)
  - 📱 **Digital Transaction Incentive** (₹1 per transaction up to ₹100/mo)

---

### 🌿 Feature 9: Eco-Handmade ESG Sustainability & Carbon-Offset Engine
- **Corporate ESG Compliance**: Calculates the verified carbon offset of using biodegradable natural materials vs industrial plastics and synthetic polymers (e.g. `98/100 ESG Score • -4.8 kg CO₂e Offset`).
- **Export Ready**: Pre-populates sustainability disclosures for European and North American fair-trade buyers.

---

### 📈 Feature 10: Predictive Festival & Seasonal Sourcing Pulse
- **AI Seasonal Production Forecaster**: Matches craft categories with upcoming national festivals (Diwali, Pongal, Durga Puja, Makar Sankranti) and institutional corporate gifting schedules.
- **Micro-Production Alerts**: Informs guilds 45 days in advance of surging demand (e.g. `+280% on Brass Diyas & Terracotta Hampers`), preventing stockouts and dead inventory.

---

## 🏆 5. Summary of Core Technological & Social Novelties

| # | Technological Novelty | Industry Baseline (Amazon / Etsy / ONDC) | Project TIRTHA Innovation |
| :- | :--- | :--- | :--- |
| **1** | **Collaborative Guild Integer Clustering** | Single seller limits; order rejected if > 50 units | **Greedy integer capacity pooling merges micro-workshops into 500+ unit guilds** |
| **2** | **Living-Wage Floor Formula (+31% Margin)** | Middlemen capture 60-80% commission | **Ethical cost-plus formula guaranteeing +31% profit & daily living wages** |
| **3** | **Zero-Typing Multilingual Ingestion** | Requires typing English forms & keywords | **Speech AI in 6 Indic dialects + Instant Photo Drag-and-Drop Vision** |
| **4** | **Adaptive CLAHE Lighting Studio** | Requires professional studio cameras/lighting | **Recovers textures from dim workshop photos & auto-generates 1080p plinths** |
| **5** | **Cryptographic QR Craft Passport** | Vulnerable to fake machine-made replicas | **Cryptographic QR verification of artisan GPS provenance & handmade status** |
| **6** | **PM Vishwakarma 1-Click Scheme Engine** | Artisans unaware of ₹15K grants & 5% loans | **Integrated MSME eligibility calculator directly in local dialects** |
| **7** | **ESG Carbon-Offset Scorecard** | No environmental metric tracking | **Automated carbon-offset computation (-4.8 kg CO₂e) for ESG corporate buyers** |
| **8** | **Predictive Festival Demand Pulse** | Reactive inventory; severe boom-and-bust | **45-day forward-looking festival surge alerts (+280%) for organized guild batching** |

---

## 🗄️ 6. Supabase Cloud Database Architecture

```sql
-- 1. ARTISANS REGISTRY TABLE
CREATE TABLE artisans (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    craft_type TEXT NOT NULL,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    language TEXT NOT NULL,
    monthly_capacity INT NOT NULL,
    living_wage_floor_rate NUMERIC(10, 2) NOT NULL,
    phone TEXT NOT NULL,
    gi_tag_certified BOOLEAN DEFAULT TRUE,
    rating NUMERIC(3, 2) DEFAULT 4.80,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. PRODUCTS CATALOG TABLE
CREATE TABLE products (
    id TEXT PRIMARY KEY,
    artisan_id TEXT REFERENCES artisans(id),
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    material TEXT NOT NULL,
    dimensions TEXT,
    labor_hours NUMERIC(6, 2) NOT NULL,
    material_cost NUMERIC(10, 2) NOT NULL,
    fair_price NUMERIC(10, 2) NOT NULL,
    recommended_price NUMERIC(10, 2) NOT NULL,
    description_en TEXT,
    description_hi TEXT,
    image_url TEXT,
    seo_tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. B2B BUYER REQUIREMENTS TABLE
CREATE TABLE buyer_requirements (
    id TEXT PRIMARY KEY,
    buyer_name TEXT NOT NULL,
    product_query TEXT NOT NULL,
    quantity_required INT NOT NULL,
    max_unit_budget NUMERIC(10, 2) NOT NULL,
    target_delivery_days INT NOT NULL,
    preferred_state TEXT,
    status TEXT DEFAULT 'Open',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. B2B CONTACT INQUIRIES / PROPOSALS TABLE
CREATE TABLE contact_inquiries (
    inquiry_id TEXT PRIMARY KEY,
    buyer_name TEXT NOT NULL,
    buyer_email TEXT NOT NULL,
    buyer_phone TEXT NOT NULL,
    artisan_id TEXT REFERENCES artisans(id),
    artisan_name TEXT NOT NULL,
    product_name TEXT NOT NULL,
    quantity INT NOT NULL,
    proposed_unit_price NUMERIC(10, 2) NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'Pending Artisan Consent',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 📡 6. Core REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/samples` | Lists curated multi-lingual voice audio benchmark catalog. |
| `POST` | `/api/v1/voice/process` | Processes regional voice / text into structured product facts via Groq AI. |
| `POST` | `/api/v1/voice/tts` | Synthesizes regional Indic text into speech audio via Sarvam AI. |
| `POST` | `/api/v1/image/enhance` | Applies AI background removal, 1080p plinth framing, and visual fact extraction. |
| `POST` | `/api/v1/pricing/calculate` | Calculates living wage floor, recommended (+31%), and ceiling prices. |
| `POST` | `/api/v1/catalog/publish` | Publishes validated product listing to local and Supabase databases. |
| `GET` | `/api/v1/catalog/products` | Lists all published artisan products with filter support. |
| `GET` | `/api/v1/buyer/requirements` | Retrieves all active B2B institutional buyer bulk orders. |
| `POST` | `/api/v1/matching/match-artisans`| Executes 5-Factor neural matching and collaborative guild clustering. |
| `POST` | `/api/v1/contact/inquire` | Dispatches direct sourcing purchase proposals with advance terms. |
| `POST` | `/api/v1/chat` | Interacts with TIRTHA AI Virtual Business Manager copilot. |

---

## 🧪 7. Quality Assurance & Verification

- **26/26 Automated Tests Passing**: Complete test suite covering voice pipelines, image enhancements, pricing algorithms, matching explainability, neural TTS synthesis, and end-to-end artisan-to-buyer workflows.
- **Test Command**:
  ```powershell
  python -m pytest tests/ -v
  ```

---

## 🚀 8. Quick Start & Execution

```bash
# 1. Clone repository
git clone https://github.com/bhaskar241106/Project-TIRTHA.git
cd Project-TIRTHA

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch application server
uvicorn app.main:app --reload --port 8000
```
- Web Application: **`http://127.0.0.1:8000/`**
- Interactive Swagger API Docs: **`http://127.0.0.1:8000/docs`**

---

*Project TIRTHA • Developed for Smart India Hackathon & National Rural Livelihood Empowerment.*
