import os
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from app.schemas.artisan import ArtisanProfile, ArtisanCreateRequest
from app.schemas.voice_catalog import ProductCatalogResponse
from app.schemas.buyer_matching import BuyerRequirement, DirectContactInquiry

try:
    from app.services.supabase_service import (
        is_supabase_enabled,
        get_all_artisans as supabase_get_artisans,
        insert_product as supabase_insert_product,
        save_contact_inquiry as supabase_save_inquiry
    )
except ImportError:
    is_supabase_enabled = lambda: False
    supabase_get_artisans = None
    supabase_insert_product = None
    supabase_save_inquiry = None

logger = logging.getLogger("artisan_registry")

class ArtisanRegistry:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            self.data_dir = Path(__file__).resolve().parent.parent / "data"
        else:
            self.data_dir = Path(data_dir)
            
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        self.artisans_file = self.data_dir / "artisans.json"
        self.products_file = self.data_dir / "products.json"
        self.requirements_file = self.data_dir / "buyer_requirements.json"
        self.inquiries_file = self.data_dir / "contact_inquiries.json"

        self.artisans: Dict[str, ArtisanProfile] = {}
        self.products: Dict[str, Dict[str, Any]] = {}
        self.buyer_requirements: List[BuyerRequirement] = []
        self.inquiries: List[DirectContactInquiry] = []

        self._load_or_seed_data()

    def _load_or_seed_data(self):
        """Loads persistent data or seeds with authentic craft clusters across India."""
        # 1. Artisans
        if self.artisans_file.exists():
            try:
                with open(self.artisans_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        profile = ArtisanProfile(**item)
                        self.artisans[profile.id] = profile
            except Exception as e:
                logger.warning(f"Error loading artisans.json: {e}")

        if not self.artisans:
            self._seed_default_artisans()

        # 2. Products
        if self.products_file.exists():
            try:
                with open(self.products_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        self.products[item["id"]] = item
            except Exception as e:
                logger.warning(f"Error loading products.json: {e}")

        if not self.products:
            self._seed_default_products()

        # 3. Buyer Requirements
        if self.requirements_file.exists():
            try:
                with open(self.requirements_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.buyer_requirements = [BuyerRequirement(**item) for item in data]
            except Exception as e:
                logger.warning(f"Error loading buyer_requirements.json: {e}")

        if not self.buyer_requirements:
            self._seed_default_buyer_requirements()

    def _seed_default_artisans(self):
        """Seeds authentic artisan masters across key craft disciplines."""
        seed_list = [
            ArtisanProfile(
                id="art_001",
                name="Rameshwaram Naidu",
                craft="Bamboo Weaving & Basketry",
                experience_years=28,
                location="Kondapalli, Krishna District",
                state="Andhra Pradesh",
                story="Third-generation master artisan carrying forward 80-year-old family legacy in eco-friendly bamboo basketry and organic storage crafts.",
                skills=["Traditional Weaving", "Bamboo Seasoning", "Lattice Patterning", "Natural Dyes"],
                monthly_capacity=150,
                current_capacity_available=120,
                languages=["Telugu", "Hindi"],
                contact_phone="+91 98480 12345",
                contact_email="rameshwaram.bamboo@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.9,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_bamboo_01"]
            ),
            ArtisanProfile(
                id="art_002",
                name="Lakshmi Narayana & Weavers Guild",
                craft="Bamboo & Cane Craft",
                experience_years=22,
                location="Rajahmundry, East Godavari",
                state="Andhra Pradesh",
                story="Leads a cooperative of 15 women bamboo weavers specializing in sturdy, decorative hampers and utility packaging.",
                skills=["Fine Bamboo Split Weaving", "Handles & Lid Crafting", "Natural Polish"],
                monthly_capacity=230,
                current_capacity_available=190,
                languages=["Telugu"],
                contact_phone="+91 94401 54321",
                contact_email="lakshmi.coop@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.8,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_bamboo_02"]
            ),
            ArtisanProfile(
                id="art_003",
                name="Venkatachalam Murugan",
                craft="Bamboo & Palm Leaf Artistry",
                experience_years=35,
                location="Madurai",
                state="Tamil Nadu",
                story="State award-winning artisan specializing in intricate lightweight bamboo gift baskets and temple utility wares.",
                skills=["Intricate Bamboo Braiding", "Palm Splitting", "Waterproofing"],
                monthly_capacity=120,
                current_capacity_available=95,
                languages=["Tamil", "English"],
                contact_phone="+91 98410 98765",
                contact_email="v.murugan@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.95,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_bamboo_03"]
            ),
            ArtisanProfile(
                id="art_004",
                name="Kashinath Ansari",
                craft="Banarasi Silk Handloom",
                experience_years=30,
                location="Varanasi",
                state="Uttar Pradesh",
                story="Master weaver practicing traditional Kadwa and Kadiyal weaving techniques with pure zari and mulberry silk.",
                skills=["Zari Brocade", "Jacquard Handloom", "Silk Dyeing", "Traditional Motifs"],
                monthly_capacity=25,
                current_capacity_available=15,
                languages=["Hindi", "Urdu"],
                contact_phone="+91 94152 33445",
                contact_email="kashinath.silk@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.9,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_silk_01"]
            ),
            ArtisanProfile(
                id="art_005",
                name="Ramji Prajapati",
                craft="Terracotta & Clay Pottery",
                experience_years=24,
                location="Alwar",
                state="Rajasthan",
                story="Dedicated clay potter creating natural porous water vessels, decorative terracotta lamps, and traditional cookware.",
                skills=["Potter Wheel Shaping", "Kiln Firing", "Clay Blending", "Engobe Burnishing"],
                monthly_capacity=300,
                current_capacity_available=250,
                languages=["Hindi", "Rajasthani"],
                contact_phone="+91 97840 55667",
                contact_email="ramji.clay@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.75,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_clay_01"]
            ),
            ArtisanProfile(
                id="art_006",
                name="Devaki Gowda",
                craft="Channapatna Wooden Toys & Handicrafts",
                experience_years=18,
                location="Channapatna, Ramanagara",
                state="Karnataka",
                story="GI-certified artisan carving traditional non-toxic wooden toys and home accents using ivory wood and natural vegetable dyes.",
                skills=["Wood Lathe Turning", "Lacquer Polishing", "Natural Pigment Application"],
                monthly_capacity=200,
                current_capacity_available=160,
                languages=["Kannada", "Telugu", "Hindi"],
                contact_phone="+91 99800 88776",
                contact_email="devaki.toys@artisanlink.in",
                contact_preference="Direct Phone / WhatsApp",
                rating=4.85,
                verified=True,
                avatar_url="https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=150&auto=format&fit=crop&q=80",
                product_ids=["prod_wood_01"]
            )
        ]
        for a in seed_list:
            self.artisans[a.id] = a
        self._save_artisans()

    def _seed_default_products(self):
        """Seeds initial marketplace catalog."""
        default_prods = [
            {
                "id": "prod_bamboo_01",
                "artisan_id": "art_001",
                "artisan_name": "Rameshwaram Naidu",
                "artisan_location": "Kondapalli, Andhra Pradesh",
                "product_name": "Handmade Bamboo Storage Basket",
                "category": "Basket",
                "description": "Authentic hand-woven bamboo basket crafted with sustainably harvested natural bamboo. Features traditional interlocking weave patterns for maximum durability. Ideal for household storage, organizing, and eco-friendly gift hampers.",
                "craft_type": "Bamboo Weaving",
                "material": "Bamboo",
                "color": "Natural Light Brown",
                "dimensions": "30 cm diameter x 25 cm height",
                "crafting_time": "3 days",
                "usage": "Household storage and gift packaging",
                "features": ["100% Biodegradable", "Handcrafted in Kondapalli", "Durable Interlocking Weave"],
                "tags": ["basket", "bamboo", "handmade", "andhra_pradesh", "eco_friendly"],
                "original_language": "telugu",
                "original_transcript": "నా ఉత్పత్తి పేరు వెదురు బుట్ట, ఇది పూర్తిగా వెదురుతో చేతితో తయారు చేసిన బుట్ట.",
                "english_translation": "My product is called a bamboo basket, a completely handmade basket made of bamboo.",
                "price_floor": 650.0,
                "price_recommended": 850.0,
                "price_ceiling": 1250.0,
                "final_price": 850.0,
                "quantity_available": 35,
                "monthly_capacity": 150,
                "enhanced_image_url": "/static/images/basket_enhanced.jpg",
                "status": "published",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "prod_bamboo_02",
                "artisan_id": "art_002",
                "artisan_name": "Lakshmi Narayana & Weavers Guild",
                "artisan_location": "Rajahmundry, Andhra Pradesh",
                "product_name": "Handcrafted Bamboo Multi-Utility Hamper",
                "category": "Basket",
                "description": "Sturdy cylindrical bamboo hamper handcrafted by artisan cooperative. Treated with natural oils for long life.",
                "craft_type": "Bamboo & Cane Craft",
                "material": "Bamboo",
                "color": "Natural Golden Brown",
                "dimensions": "35 cm x 30 cm",
                "crafting_time": "2 days",
                "usage": "Utility storage and hampers",
                "features": ["Artisan Guild Certified", "Reinforced Base"],
                "tags": ["basket", "bamboo", "hamper"],
                "original_language": "telugu",
                "original_transcript": "వెదురుతో చేసిన పెద్ద బుట్ట.",
                "english_translation": "Large basket made of bamboo.",
                "price_floor": 720.0,
                "price_recommended": 920.0,
                "price_ceiling": 1350.0,
                "final_price": 920.0,
                "quantity_available": 50,
                "monthly_capacity": 230,
                "status": "published",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "prod_silk_01",
                "artisan_id": "art_004",
                "artisan_name": "Kashinath Ansari",
                "artisan_location": "Varanasi, Uttar Pradesh",
                "product_name": "Handwoven Banarasi Pure Silk Saree",
                "category": "Saree",
                "description": "Exquisite handloom Banarasi silk saree featuring intricate golden floral zari work across pallu and borders.",
                "craft_type": "Silk Handloom",
                "material": "Pure Silk",
                "color": "Deep Maroon & Gold",
                "dimensions": "6.3 meters with blouse piece",
                "crafting_time": "15 days",
                "usage": "Bridal and festive occasions",
                "features": ["Silk Mark Certified", "Pure Zari", "Handloom Weave"],
                "tags": ["saree", "silk", "banaras", "zari"],
                "original_language": "hindi",
                "original_transcript": "यह शुद्ध रेशम की बनारसी साड़ी है जिसे हाथ से बुना गया है।",
                "english_translation": "This is a pure silk Banarasi saree woven entirely by hand.",
                "price_floor": 6500.0,
                "price_recommended": 8500.0,
                "price_ceiling": 12500.0,
                "final_price": 8500.0,
                "quantity_available": 8,
                "monthly_capacity": 25,
                "status": "published",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "prod_clay_01",
                "artisan_id": "art_005",
                "artisan_name": "Ramji Prajapati",
                "artisan_location": "Alwar, Rajasthan",
                "product_name": "Terracotta Handcrafted Clay Water Pot",
                "category": "Pot",
                "description": "Traditional natural clay matka handcrafted on potter wheel. Naturally cools drinking water.",
                "craft_type": "Terracotta Pottery",
                "material": "Clay",
                "color": "Terracotta Red",
                "dimensions": "25 cm height x 22 cm width",
                "crafting_time": "1 day",
                "usage": "Natural water cooling and storage",
                "features": ["100% Natural River Clay", "No Chemical Glazes"],
                "tags": ["pot", "clay", "terracotta", "eco"],
                "original_language": "hindi",
                "original_transcript": "मिट्टी का पारंपरिक मटका।",
                "english_translation": "Traditional earthen clay pot.",
                "price_floor": 280.0,
                "price_recommended": 420.0,
                "price_ceiling": 650.0,
                "final_price": 420.0,
                "quantity_available": 80,
                "monthly_capacity": 300,
                "status": "published",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        for p in default_prods:
            self.products[p["id"]] = p
        self._save_products()

    def _seed_default_buyer_requirements(self):
        """Seeds realistic B2B requirements for demonstration."""
        req1 = BuyerRequirement(
            id="req_001",
            buyer_id="buyer_001",
            buyer_name="FabIndia Sourcing Hub",
            product_query="Need 500 handmade bamboo baskets under ₹1,500/unit",
            category="Basket",
            quantity_required=500,
            max_unit_budget=1500.0,
            preferred_location="Andhra Pradesh",
            required_timeline_days=30,
            material_preference="Bamboo",
            craft_type="Bamboo Weaving",
            additional_notes="For festive corporate gifting hampers. Must be sturdy with smooth handles.",
            created_at=datetime.now(timezone.utc).isoformat()
        )
        req2 = BuyerRequirement(
            id="req_002",
            buyer_id="buyer_002",
            buyer_name="Heritage Craft Boutique Mumbai",
            product_query="Pure silk handloom Banarasi sarees with traditional zari work",
            category="Saree",
            quantity_required=30,
            max_unit_budget=9000.0,
            preferred_location="Uttar Pradesh",
            required_timeline_days=45,
            material_preference="Pure Silk",
            craft_type="Banarasi Silk Weaving",
            additional_notes="Wedding collection assortment in pastel and royal shades.",
            created_at=datetime.now(timezone.utc).isoformat()
        )
        self.buyer_requirements = [req1, req2]
        self._save_requirements()

    def _save_artisans(self):
        try:
            with open(self.artisans_file, "w", encoding="utf-8") as f:
                json.dump([a.model_dump() for a in self.artisans.values()], f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save artisans: {e}")

    def _save_products(self):
        try:
            with open(self.products_file, "w", encoding="utf-8") as f:
                json.dump(list(self.products.values()), f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save products: {e}")

    def _save_requirements(self):
        try:
            with open(self.requirements_file, "w", encoding="utf-8") as f:
                json.dump([r.model_dump() for r in self.buyer_requirements], f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save buyer requirements: {e}")

    def _save_inquiries(self):
        try:
            with open(self.inquiries_file, "w", encoding="utf-8") as f:
                json.dump([iq.model_dump() for iq in self.inquiries], f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save contact inquiries: {e}")

    # Public API methods
    def get_all_artisans(self) -> List[ArtisanProfile]:
        return list(self.artisans.values())

    def get_artisan_by_id(self, artisan_id: str) -> Optional[ArtisanProfile]:
        return self.artisans.get(artisan_id)

    def create_artisan(self, req: ArtisanCreateRequest) -> ArtisanProfile:
        art_id = f"art_{uuid.uuid4().hex[:6]}"
        profile = ArtisanProfile(
            id=art_id,
            name=req.name,
            craft=req.craft,
            experience_years=req.experience_years,
            location=req.location,
            state=req.state,
            story=req.story,
            skills=req.skills,
            monthly_capacity=req.monthly_capacity,
            current_capacity_available=req.monthly_capacity,
            languages=req.languages,
            contact_phone=req.contact_phone,
            contact_email=req.contact_email,
            contact_preference=req.contact_preference,
            rating=5.0,
            verified=True,
            product_ids=[]
        )
        self.artisans[art_id] = profile
        self._save_artisans()
        return profile

    def get_all_products(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        prods = list(self.products.values())
        if category and category.lower() != "all":
            prods = [p for p in prods if p.get("category", "").lower() == category.lower()]
        if search:
            q = search.lower()
            prods = [p for p in prods if q in p.get("product_name", "").lower() or q in p.get("description", "").lower() or q in p.get("material", "").lower()]
        return prods

    def save_product(self, product: ProductCatalogResponse) -> Dict[str, Any]:
        p_dict = product.model_dump()
        self.products[product.id] = p_dict
        
        # Link to artisan
        art = self.artisans.get(product.artisan_id)
        if art and product.id not in art.product_ids:
            art.product_ids.append(product.id)
            self._save_artisans()
            
        self._save_products()

        # Cloud sync to Supabase if connected
        if is_supabase_enabled() and supabase_insert_product:
            try:
                supabase_insert_product(p_dict)
            except Exception as e:
                logger.warning(f"Supabase product sync warning: {e}")

        return p_dict

    def add_buyer_requirement(self, req: BuyerRequirement) -> BuyerRequirement:
        if not req.id:
            req.id = f"req_{uuid.uuid4().hex[:6]}"
        if not req.created_at:
            req.created_at = datetime.now(timezone.utc).isoformat()
        self.buyer_requirements.insert(0, req)
        self._save_requirements()
        return req

    def get_all_buyer_requirements(self) -> List[BuyerRequirement]:
        return self.buyer_requirements

    def add_contact_inquiry(self, inq: DirectContactInquiry) -> DirectContactInquiry:
        if not inq.inquiry_id:
            inq.inquiry_id = f"inq_{uuid.uuid4().hex[:6]}"
        if not inq.created_at:
            inq.created_at = datetime.now(timezone.utc).isoformat()
        self.inquiries.insert(0, inq)
        self._save_inquiries()

        # Cloud sync to Supabase if connected
        if is_supabase_enabled() and supabase_save_inquiry:
            try:
                supabase_save_inquiry(inq.model_dump())
            except Exception as e:
                logger.warning(f"Supabase inquiry sync warning: {e}")

        return inq

    def get_inquiries(self, artisan_id: Optional[str] = None) -> List[DirectContactInquiry]:
        if artisan_id:
            return [iq for iq in self.inquiries if iq.artisan_id == artisan_id]
        return self.inquiries
