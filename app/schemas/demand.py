from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class DemandTrendItem(BaseModel):
    category: str = Field(..., description="Craft category (e.g. Bamboo Basket, Terracotta, Silk Handloom)")
    growth_rate_percentage: float = Field(..., description="Month-on-month search/inquiry surge percentage (e.g. +300%)")
    total_buyer_inquiries_this_month: int = Field(..., description="Total bulk inquiries received")
    avg_requested_quantity: int = Field(..., description="Average units per bulk requirement")
    popular_price_range: str = Field(..., description="Commonly accepted price bracket (e.g. ₹800 - ₹1,450)")
    trending_status: str = Field("Surging Demand", description="Surging Demand / Steady / Moderate / Emerging")
    regional_hotspots: List[str] = Field(default_factory=list, description="Top requesting regions/states")
    artisan_production_advice: str = Field(..., description="Actionable recommendation for artisan workshops")

class CraftDemandSummary(BaseModel):
    category: str = Field(...)
    inquiry_share_percentage: float = Field(...)
    average_unit_budget: float = Field(...)
    fulfillment_rate_percentage: float = Field(...)
    supply_shortage_detected: bool = Field(...)

class DemandIntelligenceResponse(BaseModel):
    timeframe: str = Field("Last 30 Days (Real-time Market & Bulk Aggregation)")
    total_bulk_requirements_analyzed: int = Field(...)
    total_volume_units_demanded: int = Field(...)
    total_estimated_market_value_inr: float = Field(...)
    top_surging_trends: List[DemandTrendItem] = Field(...)
    craft_category_breakdown: List[CraftDemandSummary] = Field(...)
    market_takeaways: List[str] = Field(...)
    is_live_aggregated: bool = Field(True, description="Indicates aggregated marketplace data")
