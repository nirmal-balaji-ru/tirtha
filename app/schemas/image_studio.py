from pydantic import BaseModel, Field
from typing import Optional

class ImageEnhanceRequest(BaseModel):
    image_base64: str = Field(..., description="Base64 encoded input product photograph")
    padding: int = Field(40, description="Pixel padding around product bounding box")
    brightness: float = Field(1.0, description="Reserved (exact product RGB colors preserved by default)")
    contrast: float = Field(1.0, description="Reserved (exact product RGB colors preserved by default)")
    sharpness: float = Field(1.0, description="Reserved (exact product RGB colors preserved by default)")
    target_canvas_size: int = Field(1080, description="Standard square canvas width/height")
    keep_mask_base64: Optional[str] = Field(None, description="Optional user foreground-keep mask overlay (white = force keep)")
    erase_mask_base64: Optional[str] = Field(None, description="Optional user background-erase mask overlay (white = force remove)")

class ImageEnhanceResponse(BaseModel):
    success: bool = Field(True, description="Whether enhancement succeeded")
    enhanced_image_base64: str = Field(..., description="Base64 encoded enhanced transparent PNG image")
    original_dimensions: list[int] = Field(..., description="Original [width, height]")
    canvas_dimensions: list[int] = Field([1080, 1080], description="Standardized canvas dimensions")
    background_removed: bool = Field(True, description="Whether AI background removal was applied")
    segmentation_model: Optional[str] = Field(None, description="Active ONNX BiRefNet/rembg model used")
    enhancements_applied: list[str] = Field(
        default_factory=lambda: [
            "BiRefNet ONNX AI Segmentation (Transparent Alpha)",
            "Original-Resolution Mask & Edge Refinement",
            "Exact Product RGB Color Preservation",
            "Aspect-Ratio Preserving 1080x1080 Centered PNG",
            "Computer Vision Entity & SEO Extraction"
        ]
    )
    detected_category: Optional[str] = Field(None, description="Category detected from image visual features")
    detected_material: Optional[str] = Field(None, description="Primary material detected from visual features")
    detected_color: Optional[str] = Field(None, description="Dominant craft color detected")
    detected_colors: list[str] = Field(default_factory=list, description="List of dominant color hues")
    suggested_title: Optional[str] = Field(None, description="Vision-generated product title")
    suggested_description_en: Optional[str] = Field(None, description="Vision-generated English SEO description")
    suggested_description_hi: Optional[str] = Field(None, description="Vision-generated Hindi SEO description")
    visual_seo_tags: list[str] = Field(default_factory=list, description="SEO tags derived from product visuals")
    estimated_labor_hours: Optional[float] = Field(16.0, description="Estimated artisan labor hours based on craft type")
    estimated_material_cost: Optional[float] = Field(250.0, description="Estimated raw material cost in INR")
    dimensions: Optional[str] = Field("30 cm x 25 cm", description="Estimated physical dimensions")
    esg_score: Optional[int] = Field(None, description="Eco-Handmade ESG sustainability score (0-100)")
    carbon_offset_kg: Optional[float] = Field(None, description="Estimated CO2 saved vs factory alternative (kg)")
    vision_engine: Optional[str] = Field("Local MobileNetV3 + Colorimetry", description="Vision engine used")

