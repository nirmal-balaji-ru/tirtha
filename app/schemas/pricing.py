from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class PricingRequest(BaseModel):
    image_base64: Optional[str] = Field(
        None, 
        description="Base64 encoded string of the product image for visual feature extraction."
    )
    category: str = Field(
        ..., 
        description="Category of the craft (e.g., Saree, Pottery, Woodwork, Brassware, Shawl).",
        examples=["Saree"]
    )
    material: str = Field(
        ..., 
        description="Primary material used (e.g., Silk, Clay, Teak Wood, Brass, Wool, Jute).",
        examples=["Silk"]
    )
    craftsmanship_level: str = Field(
        "High", 
        description="Craftsmanship complexity or technique (e.g., High, Medium, Low or Handcrafted, Machine-assisted).",
        examples=["High"]
    )
    region_origin: Optional[str] = Field(
        None, 
        description="Region or origin town of the craft (e.g., Banaras, Jaipur, Kondapalli).",
        examples=["Banaras"]
    )
    material_cost: float = Field(
        ..., 
        gt=0, 
        description="Raw material cost in INR (Indian Rupee).",
        examples=[1200.0]
    )
    labor_hours: float = Field(
        ..., 
        gt=0, 
        description="Estimated labor hours spent crafting the product.",
        examples=[40.0]
    )
    target_daily_wage: float = Field(
        450.0, 
        gt=0, 
        description="Target fair daily wage in INR for 8 hours of labor (default is 450 INR).",
        examples=[500.0]
    )
    overhead_cost: float = Field(
        0.0, 
        ge=0, 
        description="Other overhead costs in INR (e.g., logistics, electricity, packing).",
        examples=[150.0]
    )
    description: Optional[str] = Field(
        None, 
        description="Description of the product, e.g. text transcribed from regional voice notes.",
        examples=["Handcrafted Banarasi silk saree with floral borders and gold zari work."]
    )

class SimilarItem(BaseModel):
    id: str = Field(..., description="ID of the matched catalog product.")
    title: str = Field(..., description="Name of the matched product.")
    category: str = Field(..., description="Category of the matched product.")
    material: str = Field(..., description="Material of the matched product.")
    price: float = Field(..., description="Retail price in INR.")
    similarity_score: float = Field(..., description="Calculated similarity score (0.0 to 1.0).")
    platform: str = Field(..., description="Source e-commerce platform.")

class MarketComparison(BaseModel):
    median_market_price: float = Field(..., description="Median price of matched online items.")
    price_range_min: float = Field(..., description="Minimum price among matched online items.")
    price_range_max: float = Field(..., description="Maximum price among matched online items.")
    similar_items_found: List[SimilarItem] = Field(..., description="List of top matched similar products.")

class CostBreakdown(BaseModel):
    material_cost: float = Field(..., description="Raw material cost.")
    labor_cost: float = Field(..., description="Calculated labor cost.")
    overhead_cost: float = Field(..., description="Overhead costs.")
    total_cost: float = Field(..., description="Sum of materials, labor, and overhead (floor cost).")
    profit_margin_at_recommended: float = Field(..., description="Absolute profit in INR at recommended price (Selling Price - Total Cost).")
    profit_margin_percentage: float = Field(..., description="Profit Margin % = (Profit / Selling Price) * 100.")
    markup_percentage: float = Field(0.0, description="Markup % = (Profit / Total Cost) * 100.")

class MultilingualExplanation(BaseModel):
    en: str = Field(..., description="English explanation of the price recommendation.")
    hi: str = Field(..., description="Hindi explanation of the price recommendation.")
    visual_breakdown: List[Dict[str, Any]] = Field(
        ..., 
        description="Simplified key-value steps for low-literacy UI visualization cards."
    )

class PricingResponse(BaseModel):
    floor_price: float = Field(..., description="Minimum non-exploitative price to cover costs and 10% margin.")
    recommended_price: float = Field(..., description="Optimal market-competitive price recommended.")
    ceiling_price: float = Field(..., description="Premium ceiling price for luxury/exclusive markets.")
    confidence_score: float = Field(..., description="Confidence score of recommendation as percentage (0-100%).")
    cost_breakdown: CostBreakdown = Field(..., description="Itemized cost calculations.")
    market_comparison: MarketComparison = Field(..., description="Market analysis details.")
    explanations: MultilingualExplanation = Field(..., description="Textual and visual explanations for the UI.")
