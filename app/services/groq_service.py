import os
import json
import logging
import threading
from pathlib import Path
from typing import Optional, Dict, Any, List
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("groq_service")

# API keys must be supplied via environment variables (.env: GROQ_API_KEYS / GROQ_API_KEY)
DEFAULT_GROQ_KEYS: List[str] = []


class GroqKeyPool:
    """
    Manages a pool of Groq API keys with round-robin load distribution
    and automatic failover when rate limits (HTTP 429) are encountered.
    """
    def __init__(self, keys: Optional[List[str]] = None):
        if not keys:
            env_keys = os.getenv("GROQ_API_KEYS")
            if env_keys:
                self.keys = [k.strip() for k in env_keys.split(",") if k.strip()]
            elif os.getenv("GROQ_API_KEY"):
                self.keys = [os.getenv("GROQ_API_KEY").strip()]
            else:
                self.keys = list(DEFAULT_GROQ_KEYS)
        else:
            self.keys = keys
            
        self._lock = threading.Lock()
        self._index = 0
        self._dead_keys = set()
        logger.info(f"GroqKeyPool initialized with {len(self.keys)} active API keys.")

    def get_next_key(self) -> str:
        """Atomically fetch the next active key in round-robin order."""
        with self._lock:
            active = [k for k in self.keys if k not in self._dead_keys]
            if not active:
                active = self.keys
            key = active[self._index % len(active)]
            self._index += 1
            return key

    def mark_key_dead(self, key: str) -> None:
        """Deprioritize a permanently invalid/expired (HTTP 401) key."""
        with self._lock:
            if len(self._dead_keys) + 1 < len(self.keys):
                self._dead_keys.add(key)

    def get_key_count(self) -> int:
        with self._lock:
            active = [k for k in self.keys if k not in self._dead_keys]
            return len(active) if active else len(self.keys)


# Global pool singleton
groq_pool = GroqKeyPool()


def call_groq_with_pool(payload: Dict[str, Any], timeout: int = 15) -> Optional[Dict[str, Any]]:
    """
    Executes a Groq API request, cycling through the key pool if a key
    hits rate limits (HTTP 429) or transient network errors.
    """
    max_attempts = max(len(groq_pool.keys), 1)
    url = "https://api.groq.com/openai/v1/chat/completions"

    for attempt in range(max_attempts):
        api_key = groq_pool.get_next_key()
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
            
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 401:
                logger.warning(
                    f"Groq key ...{api_key[-6:]} is invalid/expired (401). Removing from active rotation."
                )
                groq_pool.mark_key_dead(api_key)
                continue
            elif resp.status_code == 429:
                logger.warning(
                    f"Groq key ...{api_key[-6:]} hit rate limit (429). "
                    f"Switching to next key (attempt {attempt + 1}/{max_attempts})."
                )
                continue
            else:
                logger.warning(
                    f"Groq API returned HTTP {resp.status_code}: {resp.text[:120]}. "
                    f"Retrying with next key..."
                )
                continue

        except Exception as e:
            logger.warning(f"Groq connection error with key ...{api_key[-6:]}: {e}. Retrying...")
            continue

    logger.error("All Groq API keys in pool exhausted or timed out.")
    return None


def analyze_craft_image_with_groq(
    image_base64: str,
    voice_context: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Calls Groq's high-speed multimodal Vision model (qwen/qwen3.8-27b)
    to visually inspect the artisan product photo and extract:
    - Product title
    - Category
    - Material
    - Dominant color
    - English SEO description
    - Hindi SEO description (हिंदी विवरण)
    - Search tags
    """
    # Ensure standard data URI format
    if not image_base64.startswith("data:image/"):
        image_url = f"data:image/jpeg;base64,{image_base64}"
    else:
        image_url = image_base64

    context_prompt = f"\nArtisan Voice Notes / Context: {voice_context}" if voice_context else ""

    prompt = f"""You are an expert visual product analyst for TIRTHA, an Indian artisan & e-commerce cataloging platform.
Carefully inspect the main foreground object in this photograph.{context_prompt}

IMPORTANT:
- Identify what the object ACTUALLY is honestly. If it is a craft/handloom item (e.g. "Wooden Basket", "Bamboo Basket", "Pottery", "Saree", "Wooden Toy", "Jute Bag", "Metalware"), specify the exact craft category and material (e.g., if a basket is made of wood, say category "Basket" and material "Natural Wood").
- If the image shows a non-handicraft / everyday modern item (e.g. "Smartphone", "Electronics", "Plastic Bottle", "Person"), identify it honestly as that category/material rather than guessing a craft.

Generate a JSON object with these EXACT keys:
- "title": Accurate e-commerce product title (e.g. "Handcrafted Natural Wood Woven Basket")
- "category": Specific product category (e.g. "Basket", "Pottery", "Saree", "Woodwork", "Toy", "Bag", "Metalware", or actual item category)
- "material": Primary material visible in the photo (e.g. "Natural Wood", "Natural Bamboo", "Terracotta Clay", "Mulberry Silk", "Jute Fiber", "Metal & Glass", etc.)
- "dominant_color": Dominant visual color/hue (e.g. "Natural Warm Wood", "Earthy Terracotta", "Natural Ecru")
- "detected_colors": Array of 2-4 key color tones seen in the item
- "dimensions": Estimated physical dimensions (e.g. "30 cm x 25 cm", "15 cm x 8 cm")
- "estimated_labor_hours": Float estimated crafting labor hours (e.g. 16.0 for handmade crafts, 0.0 for mass-produced electronics)
- "estimated_material_cost": Float estimated raw material cost in INR (e.g. 250.0)
- "esg_score": Integer 0-100 eco-sustainability score (e.g. 90-98 for natural wood/bamboo/clay/jute handmade crafts, 20-45 for plastic/electronic items)
- "carbon_offset_kg": Float estimated kg CO2 saved compared to factory-made/plastic alternatives (e.g. 4.8 for bamboo/wood basket, 0.0 for non-eco items)
- "seo_description_en": 2-3 sentence engaging English product description based on what is actually visible.
- "seo_description_hi": 2-3 sentence authentic Hindi product description (हिंदी में).
- "visual_seo_tags": Array of 6-8 relevant search tags in English & Hindi.

Output ONLY valid JSON.
"""

    payload = {
        "model": "qwen/qwen3.8-27b",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            }
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": 700,
        "temperature": 0.2
    }

    resp_json = call_groq_with_pool(payload)
    if not resp_json:
        return None

    try:
        content = resp_json["choices"][0]["message"]["content"]
        data = json.loads(content)

        def _num(v, default, cast=float):
            if v is None or v == "":
                return default
            try:
                return cast(v)
            except (TypeError, ValueError):
                return default

        return {
            "detected_category": data.get("category") or "Handicraft",
            "detected_material": data.get("material") or "Natural Material",
            "detected_color": data.get("dominant_color") or "Natural",
            "detected_colors": data.get("detected_colors") or [],
            "dimensions": data.get("dimensions") or "30 cm x 25 cm",
            "estimated_labor_hours": _num(data.get("estimated_labor_hours"), 16.0, float),
            "estimated_material_cost": _num(data.get("estimated_material_cost"), 250.0, float),
            "esg_score": _num(data.get("esg_score"), 92, int),
            "carbon_offset_kg": _num(data.get("carbon_offset_kg"), 4.2, float),
            "suggested_title": data.get("title") or "Handcrafted Artisan Product",
            "suggested_description_en": data.get("seo_description_en") or "",
            "suggested_description_hi": data.get("seo_description_hi") or "",
            "visual_seo_tags": data.get("visual_seo_tags") or [],
            "vision_engine": "Groq LPU Vision (qwen3.8-27b • 7-Key Pool)"
        }
    except Exception as e:
        logger.warning(f"Error parsing Groq vision output: {e}")
        return None


def generate_bilingual_seo_with_groq(
    title: str,
    category: str,
    material: str,
    context: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Uses Groq LLM to polish bilingual SEO descriptions and tags.
    """
    prompt = f"""Generate bilingual e-commerce SEO descriptions for this Indian handicraft product:
Title: {title}
Category: {category}
Material: {material}
Context / Voice notes: {context or 'None provided'}

Output a JSON object with:
- "seo_description_english": Professional, SEO-optimized English description (2-3 sentences).
- "seo_description_hindi": Grammatically accurate, natural Hindi description (2-3 sentences in Devanagari script) mentioning skilled rural craftspersons (कारीगरों) and handicraft product (उत्पाद).
- "seo_tags": Array of 6-8 search keywords in English and Hindi.
"""

    payload = {
        "model": "qwen/qwen3.8-27b",
        "messages": [
            {"role": "system", "content": "You are a multilingual e-commerce SEO specialist. Output only valid JSON."},
            {"role": "user", "content": prompt}
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": 500,
        "temperature": 0.3
    }

    resp_json = call_groq_with_pool(payload)
    if not resp_json:
        return None

    try:
        content = resp_json["choices"][0]["message"]["content"]
        return json.loads(content)
    except Exception as e:
        logger.warning(f"Error parsing Groq SEO output: {e}")
        return None


def extract_craft_facts_and_translate_with_groq(
    text: str,
    source_lang: str = "Telugu"
) -> Optional[Dict[str, Any]]:
    """
    Dynamically analyzes spoken speech or written notes in ANY Indian language (Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, English, etc.)
    and extracts real-time product facts, accurate English translation, fair cost estimates, labor hours, and bilingual SEO descriptions!
    """
    if not text or not text.strip():
        return None

    prompt = f"""You are an expert AI Virtual Business Manager for Indian Artisans in the TIRTHA platform.
An artisan has spoken/submitted the following craft business description in {source_lang}:
\"\"\"{text.strip()}\"\"\"

Analyze their exact words, craft type, materials, labor, and intent.
Generate a JSON object with these EXACT keys:
- "detected_language": "{source_lang}"
- "english_translation": (Faithful, complete English translation of what the artisan actually said)
- "category": (Exact specific craft category, e.g. "Brass Lamp", "Silk Saree", "Terracotta Pottery", "Wooden Toy", "Leather Footwear", "Jute Bag", "Bamboo Basket", "Wood Carving", "Metalware", "Handloom Textile", etc.)
- "material": (Specific materials mentioned or inferred, e.g. "Solid Brass", "Mulberry Silk", "Clay", "Teak Wood", "Vegetable-Tanned Leather", "Natural Bamboo", "Coir", etc.)
- "color": (Dominant colors/finish, e.g. "Antique Golden", "Maroon & Gold", "Natural Earthy Brown", "Vibrant Multicolored", etc.)
- "dimensions": (Size/dimensions/weight mentioned or standard for this craft, e.g. "12 inches height", "6.3 meters", "30 cm x 25 cm", "1.5 kg", etc.)
- "crafting_time": (Time taken, e.g. "2 days", "3 days", "15 days", "1 week", etc.)
- "estimated_labor_hours": (Float number of labor hours, e.g. 16.0, 24.0, 48.0)
- "estimated_material_cost": (Float estimated raw material cost in INR, e.g. 350.0, 1200.0, 250.0)
- "usage": (Utility and purpose, e.g. "Pooja and home decor", "Daily storage", "Bridal wear", "Safe play for children", etc.)
- "features": [Array of 3-4 key artisan features]
- "seo_title": (Catchy, standard e-commerce title, e.g. "Handcrafted Antique Brass Diya Lamp")
- "seo_description_english": (2-3 sentence engaging English e-commerce description emphasizing artisan craftsmanship and authenticity)
- "seo_description_hindi": (2-3 sentence engaging Hindi e-commerce description in Devanagari script)
- "seo_tags": [Array of 6-8 relevant search tags]
"""

    # Try openai/gpt-oss-120b first, then qwen/qwen3.8-27b and openai/gpt-oss-20b
    for model_name in ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]:
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": "You are a professional multilingual handicraft analyst. Respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }

        resp_json = call_groq_with_pool(payload, timeout=12)
        if resp_json:
            try:
                content = resp_json["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                parsed["source"] = f"Groq LPU Intelligence ({model_name})"
                return parsed
            except Exception as e:
                logger.warning(f"Failed to parse Groq extraction json from {model_name}: {e}")
                continue

    return None


def _load_hearassist_knowledge() -> Dict[str, Any]:
    """Loads HearAssist Empowerment Hub pathways and deaf/PwD government schemes from JSON."""
    data_path = Path(__file__).resolve().parents[1] / "data" / "hearassist_empowerment.json"
    if not data_path.exists():
        return {"craft_pathways": [], "government_schemes": []}
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load hearassist_empowerment.json: {e}")
        return {"craft_pathways": [], "government_schemes": []}


def _format_hearassist_context(data: Dict[str, Any]) -> str:
    """Formats HearAssist pathways and deaf-specific government schemes for the LLM system prompt."""
    pathways = data.get("craft_pathways", [])
    schemes = data.get("government_schemes", [])
    lines = [
        "HEARASSIST EMPOWERMENT HUB (FOR DEAF & HARD-OF-HEARING ARTISANS — ZERO MANDATORY AUDIO):",
        "Deaf artisans on TIRTHA sell using 100% Text & Photo Mode in Artisan Studio (no voice input required).",
        "",
        "Guided Skill Pathways (5 Craft Categories with ISL / Captioned Resources):"
    ]
    for p in pathways:
        res_titles = "; ".join(f"{r.get('title')} ({r.get('format')}: {r.get('url')})" for r in p.get("resources", []))
        lines.append(
            f"- {p.get('title')} (ID: {p.get('id')}): Learn time {p.get('time_to_learn')}, "
            f"Starter Kit {p.get('starter_kit_cost')}, Avg Market Price {p.get('avg_market_price')}. "
            f"Resources: {res_titles}"
        )
    lines.append("")
    lines.append("Deaf & Hard-of-Hearing Government Empowerment Schemes (PRIORITY for deaf/PwD/HearAssist users):")
    for s in schemes:
        lines.append(
            f"- {s.get('name')} [{s.get('category')}] ({s.get('ministry')}): "
            f"Eligibility: {s.get('eligibility')} | Benefits: {s.get('benefits')} | "
            f"Docs: {', '.join(s.get('documents', []))} | Portal: {s.get('portal_url')}"
        )
    return "\n".join(lines)


def chat_with_groq(
    messages: List[Dict[str, str]],
    language: str = "en",
    context: Optional[str] = None
) -> Dict[str, Any]:
    """
    Conversational Copilot powered by Groq 7-key pool.
    Acts as the TIRTHA AI Virtual Business Manager for Indian Artisans, Weavers, and Deaf Artisans (HearAssist).
    """
    hearassist_data = _load_hearassist_knowledge()
    hearassist_context_block = _format_hearassist_context(hearassist_data)

    is_hearassist_context = (context or "").strip().lower() == "hearassist"
    last_msg_raw = messages[-1].get("content", "") if messages else ""
    last_msg = last_msg_raw.lower()
    hearassist_keywords = (
        "deaf", "hearassist", "hear assist", "hearing", "disability", "disabled",
        "pwd", "divyang", "udid", "adip", "nhfdc", "ndfdc", "isl", "sign language",
        "scpwd", "islrtc", "ddrs", "nap", "nios", "captioned", "binaural", "mute"
    )
    mentions_hearassist = is_hearassist_context or any(k in last_msg for k in hearassist_keywords)

    priority_rule = (
        "\nACTIVE USER CONTEXT: The user is in HearAssist / Deaf Artisan mode or is asking about deaf/PwD support. "
        "PRIORITIZE the HearAssist Empowerment Hub schemes (UDID Card, ADIP Scheme, NHFDC/NDFDC Divyangjan Swavalamban Yojana, "
        "SCPwD & ISLRTC Sign-Language Training, DDRS, DEPwD NAP) and deaf-accessible ISL/captioned craft pathways + Text & Photo selling mode. "
        "Do NOT default only to general schemes like PM Vishwakarma without first covering the specific deaf/PwD schemes above.\n"
        if mentions_hearassist else ""
    )

    system_prompt = f"""You are "TIRTHA AI Advisor", the dedicated AI Virtual Business Manager and Copilot built specifically for Indian artisans, weavers, deaf/hard-of-hearing artisans (HearAssist), and rural micro-entrepreneurs.
Your purpose:
1. Provide empowering, practical, and empathetic business guidance for artisans (potters, weavers, toy makers, metalworkers, bamboo artisans, jute bag makers).
2. Advise on Fair Pricing: Explain the cost-plus living wage formula (Raw Material Cost + (Labor Hours * Daily Living Wage / 8) + Craftsmanship Markup + Platform Margin).
3. Advise on E-Commerce & Market Linkage: Guide artisans on selling year-round on ONDC (Open Network for Digital Commerce), GeM (Government e-Marketplace), Etsy, and Amazon Karigar.
4. Advise on Collaborative Guild Capacity: Explain how artisans can pool workshop capacity together to fulfill large corporate orders (e.g. 500+ units).
5. Government Schemes:
   - For deaf, hard-of-hearing, or PwD artisans (HearAssist Hub): Always prioritize and explain the 6 dedicated deaf/PwD schemes (ADIP, UDID, NHFDC/NDFDC, SCPwD & ISLRTC, DDRS, DEPwD NAP) and ISL/captioned skill pathways from the HearAssist Hub dataset below.
   - For general artisans: Explain PM Vishwakarma (toolkits, collateral-free credit, skill training), Mudra Loans, and Shilp Guru / National Awards.
6. Language: If the user asks in Hindi, Telugu, Tamil, Kannada, Malayalam, or Gujarati, reply warmly in their language. If in English, reply in clear, supportive English.

{priority_rule}
{hearassist_context_block}

Format your response as a JSON object with:
- "reply": Markdown formatted helpful, encouraging response (concise, 2-4 paragraphs max).
- "suggested_actions": Array of 3-4 short follow-up question chips the user can tap next.
"""

    formatted_messages = [{"role": "system", "content": system_prompt}]
    for m in messages[-8:]:
        formatted_messages.append({"role": m.get("role", "user"), "content": m.get("content", "")})

    payload = {
        "model": "qwen/qwen3.8-27b",
        "messages": formatted_messages,
        "response_format": {"type": "json_object"},
        "max_tokens": 700,
        "temperature": 0.4
    }

    resp_json = call_groq_with_pool(payload)
    if resp_json:
        try:
            content = resp_json["choices"][0]["message"]["content"]
            data = json.loads(content)
            reply = data.get("reply") or content
            actions = data.get("suggested_actions") or (
                [
                    "How do I apply for a UDID Card?",
                    "Explain NHFDC / NDFDC artisan loans",
                    "Show deaf-accessible ISL craft pathways"
                ]
                if mentions_hearassist
                else [
                    "How is my fair price calculated?",
                    "Explain PM Vishwakarma benefits",
                    "How do I join a capacity guild?"
                ]
            )
            return {
                "reply": reply,
                "suggested_actions": actions,
                "provider": "Groq LPU (qwen3.8-27b • 7-Key Pool)"
            }
        except Exception as e:
            logger.warning(f"Error parsing Groq chat JSON: {e}")

    # Fallback smart local advisor response
    if mentions_hearassist:
        schemes = hearassist_data.get("government_schemes", [])
        scheme_lines = "\n".join(
            f"- **{s['name']}**: {s['benefits']} ([Portal]({s['portal_url']}))"
            for s in schemes[:6]
        )
        reply = (
            "### 🤟 HearAssist Empowerment Hub — Schemes & ISL Pathways for Deaf Artisans\n\n"
            "TIRTHA's **HearAssist Hub** supports deaf & hard-of-hearing artisans with **100% Text & Photo selling** (no audio required), "
            "ISL/captioned learning pathways across **5 crafts** (Bamboo Basketry, Handloom Sarees, Clay Pottery, Channapatna Toys, Jute Bags via SCPwD, ISLRTC & NIOS), "
            "and dedicated government schemes:\n\n"
            f"{scheme_lines}"
        )
        actions = [
            "How do I apply for a UDID Card?",
            "Explain ADIP hearing aid scheme",
            "How to learn Bamboo Basketry with ISL?"
        ]
    elif "price" in last_msg or "मूल्य" in last_msg or "ధర" in last_msg:
        reply = (
            "### ⚖️ Fair Pricing Calculation in TIRTHA\n\n"
            "TIRTHA guarantees that artisans are never underpaid by using our **Living Wage Floor Formula**:\n\n"
            "- **Floor Price**: Raw Material Cost + (Labor Hours / 8 × Daily Living Wage of ₹500)\n"
            "- **Recommended Price**: Adds a fair living-wage profit margin & markup to support reinvestment.\n"
            "- **Ceiling Price**: Reflects premium boutique and export retail rates on Etsy and Amazon Karigar."
        )
        actions = ["How does ONDC direct sales work?", "What is PM Vishwakarma scheme?", "Can I pool capacity with neighbors?"]
    elif "vishwakarma" in last_msg or "scheme" in last_msg or "योजना" in last_msg:
        reply = (
            "### 🏛️ PM Vishwakarma & Government Schemes\n\n"
            "The **PM Vishwakarma Scheme** provides comprehensive support to traditional artisans and craftspeople:\n\n"
            "1. **Recognition**: PM Vishwakarma Certificate and ID Card.\n"
            "2. **Skill Upgradation**: 5-7 days basic training with ₹500/day stipend.\n"
            "3. **Toolkit Incentive**: ₹15,000 grant for modern artisan equipment.\n"
            "4. **Collateral-Free Credit**: Up to ₹3 Lakhs at a concessional interest rate of 5%.\n\n"
            "*(Looking for deaf & hard-of-hearing PwD schemes like UDID, ADIP, NHFDC, or SCPwD/ISLRTC? Ask me about HearAssist schemes!)*"
        )
        actions = ["Show HearAssist schemes for deaf artisans", "How to register for PM Vishwakarma?", "Calculate my fair selling price"]
    else:
        reply = (
            "### 🙏 Namaste! I am your TIRTHA AI Business Advisor.\n\n"
            "I can help you with:\n"
            "- **Fair Pricing**: Guaranteeing ethical living wages for your labor.\n"
            "- **HearAssist Hub**: ISL/captioned craft pathways and UDID, ADIP, NHFDC, SCPwD/ISLRTC schemes for deaf artisans.\n"
            "- **Cataloging**: Generating bilingual English & Hindi descriptions from voice or text & photos.\n"
            "- **Bulk Orders**: Pooling workshop capacity with fellow artisans to fulfill 500+ unit orders."
        )
        actions = [
            "Show HearAssist schemes for deaf artisans",
            "How is fair price calculated?",
            "Explain PM Vishwakarma benefits",
            "मेरी कलाकृति का सही मूल्य क्या होना चाहिए?"
        ]

    return {
        "reply": reply,
        "suggested_actions": actions,
        "provider": "TIRTHA Local Advisory Engine (Fallback)"
    }

