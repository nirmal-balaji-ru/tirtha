import os
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import requests

logger = logging.getLogger("supabase_service")

# Supabase Credentials from Environment (resolved dynamically after load_dotenv)
def _get_supabase_creds() -> tuple[str, str, Dict[str, str]]:
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = (
        os.environ.get("SUPABASE_KEY")
        or os.environ.get("SUPABASE_ANON_KEY")
        or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        or ""
    ).strip()
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    } if key else {}
    return url, key, headers


def is_supabase_enabled() -> bool:
    """Returns True if live Supabase connection is configured."""
    url, key, _ = _get_supabase_creds()
    return bool(url and key and "your-project-ref" not in url)


# ======================================================================
# ARTISAN REPOSITORY
# ======================================================================
def get_all_artisans() -> List[Dict[str, Any]]:
    """Fetches all master artisans from Supabase or local store."""
    if is_supabase_enabled():
        try:
            sb_url, _, sb_headers = _get_supabase_creds()
            url = f"{sb_url}/rest/v1/artisans?select=*"
            res = requests.get(url, headers=sb_headers, timeout=4)
            if res.status_code == 200:
                data = res.json()
                if data and len(data) > 0:
                    return data
        except Exception as e:
            logger.warning(f"Error fetching from Supabase artisans: {e}")
    
    # Fallback to local JSON
    data_path = Path(__file__).parent.parent / "data" / "artisans.json"
    if data_path.exists():
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


# ======================================================================
# PRODUCT REPOSITORY
# ======================================================================
def insert_product(product: Dict[str, Any]) -> Dict[str, Any]:
    """Inserts a generated catalog product into Supabase or local store."""
    if is_supabase_enabled():
        try:
            sb_url, _, sb_headers = _get_supabase_creds()
            url = f"{sb_url}/rest/v1/products"
            # Format payload for PostgreSQL
            clean_product = {
                "id": product.get("id"),
                "artisan_id": product.get("artisan_id", "art_001"),
                "product_name": product.get("product_name", "Handmade Craft"),
                "category": product.get("category", "Craft"),
                "language": product.get("original_language", "telugu"),
                "original_transcript": product.get("original_transcript", ""),
                "english_translation": product.get("english_translation", ""),
                "description": product.get("description", ""),
                "description_hindi": product.get("description_hindi", ""),
                "price_recommended": float(product.get("price_recommended", 850.0)),
                "enhanced_image_url": product.get("enhanced_image_url", ""),
                "raw_image_url": product.get("raw_image_url", "")
            }
            res = requests.post(url, headers=sb_headers, json=clean_product, timeout=4)
            if res.status_code in [200, 201]:
                return res.json()[0] if isinstance(res.json(), list) and len(res.json()) > 0 else clean_product
        except Exception as e:
            logger.warning(f"Error inserting into Supabase products table: {e}")
    
    # Fallback to local JSON
    data_path = Path(__file__).parent.parent / "data" / "products.json"
    data = []
    if data_path.exists():
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
    data.append(product)
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return product


def get_all_products() -> List[Dict[str, Any]]:
    """Fetches all cataloged products from Supabase or local store."""
    if is_supabase_enabled():
        try:
            sb_url, _, sb_headers = _get_supabase_creds()
            url = f"{sb_url}/rest/v1/products?select=*"
            res = requests.get(url, headers=sb_headers, timeout=4)
            if res.status_code == 200:
                return res.json()
        except Exception as e:
            logger.warning(f"Error reading Supabase products table: {e}")
    
    data_path = Path(__file__).parent.parent / "data" / "products.json"
    if data_path.exists():
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


# ======================================================================
# CONTACT INQUIRY REPOSITORY
# ======================================================================
def save_contact_inquiry(inquiry: Dict[str, Any]) -> Dict[str, Any]:
    """Saves a direct B2B proposal into Supabase or local store."""
    if is_supabase_enabled():
        try:
            sb_url, _, sb_headers = _get_supabase_creds()
            url = f"{sb_url}/rest/v1/contact_inquiries"
            clean_inq = {
                "id": inquiry.get("inquiry_id") or inquiry.get("id"),
                "buyer_id": inquiry.get("buyer_id", "buyer_001"),
                "buyer_name": inquiry.get("buyer_name", "Enterprise Buyer"),
                "buyer_email": inquiry.get("buyer_email", ""),
                "buyer_phone": inquiry.get("buyer_phone", ""),
                "artisan_id": inquiry.get("artisan_id", "art_001"),
                "artisan_name": inquiry.get("artisan_name", "Master Artisan"),
                "product_name": inquiry.get("product_name", "Handmade Craft"),
                "quantity": int(inquiry.get("quantity", 500)),
                "proposed_unit_price": float(inquiry.get("proposed_unit_price", 850.0)),
                "message": inquiry.get("message", ""),
                "status": inquiry.get("status", "pending_artisan_consent")
            }
            res = requests.post(url, headers=sb_headers, json=clean_inq, timeout=4)
            if res.status_code in [200, 201]:
                return res.json()[0] if isinstance(res.json(), list) and len(res.json()) > 0 else clean_inq
        except Exception as e:
            logger.warning(f"Error saving inquiry to Supabase: {e}")
            
    data_path = Path(__file__).parent.parent / "data" / "contact_inquiries.json"
    data = []
    if data_path.exists():
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
    data.append(inquiry)
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return inquiry
