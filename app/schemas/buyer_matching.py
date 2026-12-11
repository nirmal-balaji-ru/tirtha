from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class BuyerRequirement(BaseModel):
    id: Optional[str] = Field(None, description="Auto-generated requirement ID")
    buyer_id: str = Field("buyer_001", description="Buyer ID or Company Name")
    buyer_name: str = Field("Heritage Retailers Ltd.", description="Buyer Name / Organisation")
    product_query: str = Field(..., description="Product query or natural language description (e.g. Handmade bamboo baskets)")
    category: str = Field(..., description="Target product category (e.g. Basket, Shawl, Pot, Bag, Saree, Woodwork)")
    quantity_required: int = Field(..., gt=0, description="Total units required for bulk order (e.g. 500)")
    max_unit_budget: float = Field(..., gt=0, description="Maximum budget per unit in INR (e.g. 1500)")
    preferred_location: Optional[str] = Field(None, description="Preferred state or region (e.g. Andhra Pradesh, Karnataka, All India)")
    required_timeline_days: int = Field(30, gt=0, description="Delivery deadline in days")
    material_preference: Optional[str] = Field(None, description="Material requirement (e.g. Bamboo, Silk, Clay)")
    craft_type: Optional[str] = Field(None, description="Craft technique required")
    additional_notes: Optional[str] = Field(None, description="Special instructions or specifications")
    created_at: Optional[str] = None

class MatchScoreBreakdown(BaseModel):
    product_similarity_score: float = Field(..., description="Product & craft textual/embedding match (0-100%)")
    price_compatibility_score: float = Field(..., description="Budget vs artisan price compatibility (0-100%)")
    capacity_score: float = Field(..., description="Artisan production capacity fulfillment (0-100%)")
    location_score: float = Field(..., description="Geographic proximity / preference score (0-100%)")
    quantity_score: float = Field(..., description="Quantity satisfaction capability (0-100%)")
    overall_match_score: float = Field(..., description="Weighted composite match score (0-100%)")
    explanation_summary: str = Field(..., description="Transparent, human-readable rationale for the score")
    key_strengths: List[str] = Field(default_factory=list, description="Top positive match factors")
    risk_factors: List[str] = Field(default_factory=list, description="Potential constraints (e.g. lead time, distance)")

class ArtisanMatchResult(BaseModel):
    artisan_id: str = Field(..., description="Matched artisan ID")
    artisan_name: str = Field(..., description="Artisan name")
    craft: str = Field(..., description="Craft specialty")
    location: str = Field(..., description="Artisan location")
    state: str = Field(..., description="State")
    experience_years: int = Field(...)
    monthly_capacity: int = Field(..., description="Monthly capacity")
    rating: float = Field(4.8)
    verified: bool = Field(True)
    sample_product_id: Optional[str] = None
    sample_product_name: Optional[str] = None
    sample_product_price: Optional[float] = None
    scores: MatchScoreBreakdown = Field(..., description="Explainable multi-factor score breakdown")
    estimated_fulfillment_days: int = Field(..., description="Estimated timeline to fulfill required quantity")
    can_fulfill_solo: bool = Field(True, description="Whether this single artisan can satisfy the entire bulk quantity")

class ArtisanClusterMember(BaseModel):
    artisan_id: str = Field(...)
    artisan_name: str = Field(...)
    location: str = Field(...)
    allocated_units: int = Field(..., description="Quantity allocated to this artisan")
    individual_monthly_capacity: int = Field(...)
    unit_price: float = Field(...)
    sub_score: float = Field(...)

class CapacityClusterResult(BaseModel):
    cluster_id: str = Field(..., description="Unique cluster identifier")
    cluster_name: str = Field(..., description="Cluster designation (e.g. Kondapalli Bamboo Artisans Guild)")
    total_cluster_capacity: int = Field(..., description="Summed capacity of cluster members")
    target_quantity_fulfilled: int = Field(..., description="Total units fulfilled by cluster")
    blended_unit_price: float = Field(..., description="Weighted average unit price across cluster")
    overall_cluster_match_score: float = Field(..., description="Aggregate cluster match percentage")
    estimated_cluster_lead_time_days: int = Field(..., description="Parallel crafting turnaround in days")
    members: List[ArtisanClusterMember] = Field(..., description="Artisans participating in this pooled capacity order")
    cluster_explanation: str = Field(..., description="Explanation of how pooling fulfills the bulk requirement")

class MatchResponse(BaseModel):
    requirement: BuyerRequirement = Field(...)
    total_artisans_evaluated: int = Field(...)
    individual_matches: List[ArtisanMatchResult] = Field(..., description="Ranked individual artisan matches")
    recommended_clusters: List[CapacityClusterResult] = Field(default_factory=list, description="Artisan clusters for large bulk pooling")

class DirectContactInquiry(BaseModel):
    inquiry_id: Optional[str] = Field(None, description="Auto-generated inquiry reference")
    buyer_id: str = Field(...)
    buyer_name: str = Field(...)
    buyer_company: Optional[str] = None
    buyer_email: str = Field(...)
    buyer_phone: str = Field(...)
    artisan_id: str = Field(...)
    artisan_name: str = Field(...)
    cluster_id: Optional[str] = None
    product_name: str = Field(...)
    quantity: int = Field(...)
    proposed_unit_price: float = Field(...)
    message: str = Field(..., description="Direct message or negotiation proposal to the artisan")
    status: str = Field("Pending Artisan Consent", description="Status: Pending Artisan Consent, Accepted, In Negotiation")
    created_at: Optional[str] = None
