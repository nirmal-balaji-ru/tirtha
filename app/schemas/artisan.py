from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ArtisanProfile(BaseModel):
    id: str = Field(..., description="Unique artisan identifier (e.g. art_001)")
    name: str = Field(..., description="Full name of the artisan")
    craft: str = Field(..., description="Primary craft discipline (e.g. Bamboo Weaving, Terracotta Pottery, Handloom Silk)")
    experience_years: int = Field(..., ge=0, description="Years of active craft practice")
    location: str = Field(..., description="Village / City and State (e.g. Kondapalli, Andhra Pradesh)")
    state: str = Field(..., description="State of origin in India")
    story: str = Field(..., description="Artisan heritage background and craft lineage")
    skills: List[str] = Field(default_factory=list, description="Specific artisanal skills and techniques")
    monthly_capacity: int = Field(..., gt=0, description="Maximum monthly production capacity in units")
    current_capacity_available: int = Field(..., ge=0, description="Available production capacity for new orders")
    languages: List[str] = Field(default_factory=list, description="Languages spoken by the artisan")
    contact_phone: Optional[str] = Field(None, description="Contact phone / WhatsApp number")
    contact_email: Optional[str] = Field(None, description="Contact email address")
    contact_preference: str = Field("Direct Phone / WhatsApp", description="Preferred contact mode")
    rating: float = Field(4.8, description="Artisan craft quality rating (1.0 to 5.0)")
    verified: bool = Field(True, description="Artisan identity verification status")
    avatar_url: Optional[str] = Field(None, description="Profile photo URL or placeholder")
    product_ids: List[str] = Field(default_factory=list, description="IDs of products created by this artisan")

class ArtisanCreateRequest(BaseModel):
    name: str = Field(..., description="Full name of the artisan")
    craft: str = Field(..., description="Craft discipline")
    experience_years: int = Field(..., ge=0)
    location: str = Field(...)
    state: str = Field(...)
    story: str = Field(...)
    skills: List[str] = Field(default_factory=list)
    monthly_capacity: int = Field(..., gt=0)
    languages: List[str] = Field(default_factory=list)
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    contact_preference: str = "Direct Phone / WhatsApp"
