import re
import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List, Tuple
from app.schemas.voice_catalog import StructuredProductFacts, CatalogGenerationRequest, ProductCatalogResponse

logger = logging.getLogger("catalog_generator")

# Category mapping patterns
CATEGORY_PATTERNS = [
    ("Basket", [r"basket", r"బుట్ట", r"टोकरी", r"கூடை", r"ಬುಟ್ಟಿ", r"കൂട"]),
    ("Bag", [r"bag", r"jute", r"సంచీ", r"थैला", r"பை", r"ಚೀಲ", r"സഞ്ചി"]),
    ("Pot", [r"pot", r"pottery", r"clay", r"కుండ", r"मटका", r"घड़ा", r"பானை", r"ಮಡಕೆ", r"മൺപാത്രം"]),
    ("Shawl", [r"shawl", r"stole", r"సాలువా", r"शॉल", r"சால்வை", r"ಶಾಲು", r"ഷാൾ"]),
    ("Toy", [r"toy", r"figurine", r"బొమ్మ", r"खिलौना", r"பொம்மை", r"ಬೊಂಬೆ", r"കളിപ്പാട്ടം"]),
    ("Saree", [r"saree", r"sari", r"handloom", r"चीरा", r"साड़ी", r"புடவை", r"ಸೀರೆ", r"സാരി"]),
    ("Woodwork", [r"wood", r"carving", r"લાકડું", r"लकड़ी", r"చెక్క", r"ಮರ"]),
    ("Brassware", [r"brass", r"bronze", r"మెటల్", r"पीतल", r"பித்தளை"])
]

# Material patterns
MATERIALS = [
    "bamboo", "clay", "cotton", "jute", "silk", "wood", "wool",
    "terracotta", "brass", "sheesham", "teak", "coir", "cane"
]

# Color patterns
COLORS = [
    "red", "blue", "green", "yellow", "brown", "black", "white",
    "pink", "purple", "orange", "gold", "golden", "natural",
    "light brown", "terracotta red", "earthy brown"
]

class CatalogGeneratorService:
    def __init__(self):
        pass

    def extract_structured_facts(self, text: str, source_lang: str = "english") -> StructuredProductFacts:
        """
        Extracts structured product facts from translated English text and regional context.
        """
        clean_text = text.lower() if text else ""
        
        # 1. Detect Category
        category = "Craft Product"
        for cat_name, patterns in CATEGORY_PATTERNS:
            if any(re.search(pat, clean_text) for pat in patterns):
                category = cat_name
                break

        # 2. Extract Material
        material = None
        for mat in MATERIALS:
            if mat in clean_text:
                material = mat.capitalize()
                break

        # 3. Extract Color
        color = None
        for col in COLORS:
            if col in clean_text:
                color = col.capitalize()
                break

        # 4. Extract Dimensions / Size
        dimensions = None
        dim_match = re.search(r"(\d+[\s-]*(?:cm|centimeter|centimeters|inch|inches|feet|meter|meters))", clean_text)
        if dim_match:
            dimensions = dim_match.group(1).strip()
        elif "30 centimeters" in clean_text or "30cm" in clean_text:
            dimensions = "30 cm"
        elif "25 centimeters" in clean_text:
            dimensions = "25 cm"
        elif "20 centimeter" in clean_text:
            dimensions = "20 cm"

        # 5. Extract Crafting Time
        crafting_time = None
        time_match = re.search(r"(\d+[\s-]*(?:day|days|hour|hours|week|weeks))", clean_text)
        if time_match:
            crafting_time = time_match.group(1).strip()
        elif "3 days" in clean_text or "3 day" in clean_text:
            crafting_time = "3 days"
        elif "2 days" in clean_text:
            crafting_time = "2 days"

        # 6. Extract Usage
        usage = None
        usage_match = re.search(r"(?:used to|used for|useful for|utilize for|use:)\s+([^.]+)", clean_text)
        if usage_match:
            usage = usage_match.group(1).strip().capitalize()
        elif "store" in clean_text or "storage" in clean_text:
            usage = "Ideal for storing household items and daily essentials."
        elif "wear" in clean_text or "occasion" in clean_text:
            usage = "Suitable for everyday wear and festive occasions."
        elif "decorative" in clean_text or "gift" in clean_text:
            usage = "Perfect as a natural decorative piece and traditional gift."
        elif "water" in clean_text:
            usage = "Keeps drinking water naturally cool and refreshing."

        # Inferred Labor Hours & Material Cost based on crafting time & material
        labor_hours = 16.0
        if crafting_time:
            if "day" in crafting_time:
                num_days = float(re.findall(r"\d+", crafting_time)[0]) if re.findall(r"\d+", crafting_time) else 2.0
                labor_hours = max(num_days * 8.0, 8.0)
            elif "hour" in crafting_time:
                labor_hours = float(re.findall(r"\d+", crafting_time)[0]) if re.findall(r"\d+", crafting_time) else 16.0

        material_cost = 350.0
        if material:
            mat_lower = material.lower()
            if "silk" in mat_lower:
                material_cost = 1800.0
            elif "brass" in mat_lower or "wood" in mat_lower:
                material_cost = 800.0
            elif "bamboo" in mat_lower:
                material_cost = 250.0
            elif "clay" in mat_lower or "terracotta" in mat_lower:
                material_cost = 150.0
            elif "jute" in mat_lower or "cotton" in mat_lower:
                material_cost = 300.0

        return StructuredProductFacts(
            category=category,
            craft_type=f"Handmade Traditional {category}",
            material=material,
            color=color,
            dimensions=dimensions,
            crafting_time=crafting_time,
            usage=usage,
            handmade_status="100% Handcrafted by Artisans",
            estimated_labor_hours=labor_hours,
            estimated_material_cost=material_cost
        )

    def generate_bilingual_seo(
        self,
        facts: StructuredProductFacts,
        english_translation: str = "",
        product_name: Optional[str] = None,
        location: str = "India"
    ) -> Tuple[str, str, List[str]]:
        """
        Generates SEO-friendly professional e-commerce product descriptions in both English and Hindi,
        complete with searchable discoverability tags for e-commerce platforms (Amazon, Flipkart, GeM, ONDC).
        """
        category = facts.category or "Craft"
        material = facts.material or "Natural Materials"
        color = facts.color or "Natural"

        if not product_name:
            product_name = f"Handmade {material} {category}" if material else f"Handcrafted Traditional {category}"

        # 0. Try Groq Ultra-Fast LPU Inference for high-converting bilingual copy (7-Key Pool)
        try:
            from app.services.groq_service import generate_bilingual_seo_with_groq
            groq_res = generate_bilingual_seo_with_groq(
                title=product_name,
                category=category,
                material=material,
                context=english_translation
            )
            if groq_res and groq_res.get("seo_description_english") and groq_res.get("seo_description_hindi"):
                tags = groq_res.get("seo_tags") or [category.lower(), material.lower(), "handmade", "vocal_for_local"]
                return (
                    groq_res["seo_description_english"],
                    groq_res["seo_description_hindi"],
                    tags
                )
        except Exception as e:
            logger.warning(f"Groq bilingual SEO skipped: {e}")

        # 1. English SEO Description (Template Engine Fallback)
        desc_parts = [
            f"The **{product_name}** is an authentic, handcrafted creation made by skilled rural artisans using time-honored traditional techniques.",
        ]
        if english_translation:
            desc_parts.append(f"Artisan's description: \"{english_translation}\"")
        if facts.material:
            desc_parts.append(f"Made from carefully selected, sustainably sourced {facts.material.lower()}.")
        if facts.color:
            desc_parts.append(f"Features an elegant {facts.color.lower()} finish.")
        if facts.dimensions:
            desc_parts.append(f"Specifications: Dimensions of {facts.dimensions}.")
        if facts.crafting_time:
            desc_parts.append(f"Each piece represents {facts.crafting_time} of dedicated manual craftsmanship.")
        if facts.usage:
            desc_parts.append(f"Usage: {facts.usage}")
        desc_parts.append("By purchasing this product, you directly support indigenous artisans, promote sustainable ethical fair-trade, and preserve traditional heritage crafts.")
        
        full_description = "\n\n".join(desc_parts)

        # 2. Hindi SEO Description (SEO-optimized for Pan-India & ONDC/GeM)
        mat_hi = "प्राकृतिक सामग्री"
        cat_hi = "हस्तशिल्प उत्पाद"
        if material:
            mat_lower = material.lower()
            if "bamboo" in mat_lower: mat_hi = "प्राकृतिक बांस"
            elif "silk" in mat_lower: mat_hi = "शुद्ध रेशम"
            elif "clay" in mat_lower or "terracotta" in mat_lower: mat_hi = "मिट्टी / टेराकोटा"
            elif "wood" in mat_lower: mat_hi = "शीशम/सागौन लकड़ी"
            elif "jute" in mat_lower or "cotton" in mat_lower: mat_hi = "पर्यावरण-अनुकूल जूट"
            elif "brass" in mat_lower: mat_hi = "पारंपरिक पीतल"

        if category:
            cat_lower = category.lower()
            if "basket" in cat_lower: cat_hi = "टोकरी"
            elif "bag" in cat_lower: cat_hi = "थैला / बैग"
            elif "pot" in cat_lower: cat_hi = "मटका / घड़ा"
            elif "shawl" in cat_lower: cat_hi = "शॉल / स्टोल"
            elif "toy" in cat_lower: cat_hi = "खिलौना"
            elif "saree" in cat_lower: cat_hi = "हथकरघा साड़ी"

        hindi_parts = [
            f"यह **{product_name}** ({cat_hi}) कुशल ग्रामीण कारीगरों द्वारा पारंपरिक हस्तकला तकनीकों से तैयार किया गया एक प्रामाणिक और टिकाऊ उत्पाद है।",
            f"यह उच्च गुणवत्ता वाले {mat_hi} से बना है और घरेलू उपयोग, सुरुचिपूर्ण सजावट तथा उपहार के लिए अत्यंत उपयुक्त है।",
        ]
        if facts.dimensions:
            hindi_parts.append(f"विशेष विवरण: उत्पाद का आकार {facts.dimensions} है।")
        if facts.crafting_time:
            hindi_parts.append(f"प्रत्येक उत्पाद {facts.crafting_time} के समर्पित हस्तशिल्प और कुशल श्रम का प्रतीक है।")
        hindi_parts.append("इस हस्तशिल्प को खरीदकर, आप सीधे ग्रामीण कारीगरों की आजीविका को सशक्त बनाते हैं, स्वदेशी शिल्प का संरक्षण करते हैं और 'वोकल फॉर लोकल' मिशन को बढ़ावा देते हैं।")
        full_description_hindi = "\n\n".join(hindi_parts)

        # 3. Bilingual SEO Discoverability Tags
        seo_tags = [
            category.lower(),
            material.lower() if material else "handmade",
            "handmade craft",
            "artisan direct",
            "vocal_for_local",
            "sustainable",
            cat_hi,
            mat_hi
        ]

        return full_description, full_description_hindi, seo_tags

    def generate_catalog(self, req: CatalogGenerationRequest, artisan_info: Optional[Dict[str, Any]] = None) -> ProductCatalogResponse:
        """
        Synthesizes structured voice data, regional context, and images into a complete e-commerce product listing.
        """
        artisan_id = req.artisan_id or "art_001"
        art_name = artisan_info.get("name", "Master Artisan") if artisan_info else "Master Artisan"
        art_loc = artisan_info.get("location", "Andhra Pradesh") if artisan_info else "Andhra Pradesh"

        facts = req.facts
        category = facts.category or "Craft"
        material = facts.material or "Natural Materials"
        color = facts.color or "Natural"
        
        # 1. Product Title
        if req.product_name and req.product_name.strip():
            product_name = req.product_name.strip()
        else:
            product_name = f"Handmade {material} {category}" if material else f"Handcrafted Traditional {category}"

        # 2. Generate Bilingual SEO Descriptions
        full_description, full_description_hindi, tags = self.generate_bilingual_seo(
            facts=facts,
            english_translation=req.english_translation,
            product_name=product_name,
            location=art_loc
        )

        # 3. Highlight Features
        features = [
            "100% Eco-Friendly & Sustainable",
            "Handmade with Heritage Craftsmanship",
            "Direct-from-Artisan Fair Trade",
            f"Material: {material}",
            f"Craft Lineage: {art_loc}"
        ]
        if facts.crafting_time:
            features.append(f"Artisan Labor: {facts.crafting_time}")

        # 4. Tags
        tags = [
            category.lower(),
            material.lower() if material else "handmade",
            "artisan",
            "handicrafts",
            "vocal_for_local",
            "sustainable",
            art_loc.split(",")[-1].strip().lower()
        ]

        # 5. Pricing defaults if not provided
        floor_price = req.price_min if req.price_min is not None else 650.0
        rec_price = req.price_recommended if req.price_recommended is not None else 850.0
        ceil_price = req.price_max if req.price_max is not None else 1250.0

        return ProductCatalogResponse(
            id=f"prod_{uuid.uuid4().hex[:8]}",
            artisan_id=artisan_id,
            artisan_name=art_name,
            artisan_location=art_loc,
            product_name=product_name,
            category=category,
            description=full_description,
            description_hindi=full_description_hindi,
            craft_type=facts.craft_type or f"Traditional {category} Craft",
            material=facts.material,
            color=facts.color,
            dimensions=facts.dimensions,
            crafting_time=facts.crafting_time,
            usage=facts.usage,
            features=features,
            tags=tags,
            original_language=req.language,
            original_transcript=req.original_transcript or "",
            english_translation=req.english_translation,
            price_floor=floor_price,
            price_recommended=rec_price,
            price_ceiling=ceil_price,
            final_price=rec_price,
            quantity_available=15,
            monthly_capacity=60,
            original_image_url=req.image_url,
            enhanced_image_url=req.enhanced_image_url,
            status="published",
            created_at=datetime.now(timezone.utc).isoformat()
        )
