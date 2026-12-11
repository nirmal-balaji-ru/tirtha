import os
import math
import logging
from typing import Dict, Any, List
from app.schemas.pricing import (
    PricingRequest,
    PricingResponse,
    CostBreakdown,
    MarketComparison,
    SimilarItem,
    MultilingualExplanation
)
from app.services.ml_pipeline import MarketSimilarityMatcher

logger = logging.getLogger("pricing_engine")

class PricingEngine:
    def __init__(self, catalog_path: str):
        self.matcher = MarketSimilarityMatcher(catalog_path)

    def calculate_recommendation(self, request: PricingRequest) -> PricingResponse:
        logger.info(f"Calculating pricing for category: {request.category}, material: {request.material}")

        # 1. Calculate Cost-Plus Base Price
        # Standard labor rate = Target Daily Wage / 8 hours
        labor_rate_hourly = request.target_daily_wage / 8.0
        labor_cost = request.labor_hours * labor_rate_hourly
        
        total_cost = request.material_cost + labor_cost + request.overhead_cost
        
        # Floor Price: absolute minimum to cover costs and guarantee a 10% profit margin
        floor_price = math.ceil(round(total_cost * 1.10, 4))

        # 2. Find Similar Market Items
        similar_items_raw = self.matcher.find_similar_products(
            category=request.category,
            material=request.material,
            description=request.description,
            image_base64=request.image_base64,
            top_k=3
        )

        similar_items: List[SimilarItem] = []
        prices = []
        best_similarity = 0.0

        for item, score in similar_items_raw:
            similar_items.append(
                SimilarItem(
                    id=item["id"],
                    title=item["title"],
                    category=item["category"],
                    material=item["material"],
                    price=float(item["price"]),
                    similarity_score=round(float(score), 3),
                    platform=item["platform"]
                )
            )
            prices.append(float(item["price"]))
            if score > best_similarity:
                best_similarity = score

        # 3. Handle Cold Start Cases (No relevant products or similarity scores too low)
        is_cold_start = len(similar_items) == 0 or best_similarity < 0.45

        if is_cold_start:
            # Under a cold start:
            # We recommend a standard cost-plus with a 25% profit markup.
            recommended_price = math.ceil(round(total_cost * 1.25, 4))
            
            # Confidence score is low due to lack of comparable market listings
            confidence_score = 50.0
            if request.image_base64:
                confidence_score += 10.0  # Slightly boost if image features are available
            if request.description:
                confidence_score += 5.0
                
            median_market_price = recommended_price
            price_min = recommended_price
            price_max = recommended_price
        else:
            # Standard Similarity Matching Flow:
            # Compute median market price from top matches
            sorted_prices = sorted(prices)
            n = len(sorted_prices)
            if n % 2 == 1:
                median_market_price = sorted_prices[n // 2]
            else:
                median_market_price = (sorted_prices[n // 2 - 1] + sorted_prices[n // 2]) / 2.0
            
            price_min = min(prices)
            price_max = max(prices)

            # We blend cost-plus (with a 20% margin) and median market price.
            # Blend weight depends on how strong our similarity score is.
            # Higher similarity = more weight on market price.
            market_weight = min(best_similarity, 0.70)  # Caps at 70% market weight to keep cost safety
            cost_plus_target = total_cost * 1.20
            
            recommended_price = (market_weight * median_market_price) + ((1 - market_weight) * cost_plus_target)
            
            # Add Craftsmanship Premium Markup
            if request.craftsmanship_level.lower() in ["high", "handcrafted"]:
                recommended_price *= 1.12  # +12% premium for intricate work
            elif request.craftsmanship_level.lower() in ["medium"]:
                recommended_price *= 1.04  # +4% premium
                
            recommended_price = math.ceil(round(recommended_price, 4))

            # Ensure recommended price never drops below Floor Price
            if recommended_price < floor_price:
                recommended_price = floor_price

            # Calculate confidence score based on similarity match confidence
            # base confidence is 50%
            # visual image adds 15%
            # text description adds 10%
            # max similarity score scale accounts for remaining 25%
            base_conf = 50.0
            img_bonus = 15.0 if request.image_base64 else 0.0
            text_bonus = 10.0 if request.description else 0.0
            sim_bonus = min(best_similarity * 25.0, 25.0)
            
            confidence_score = min(base_conf + img_bonus + text_bonus + sim_bonus, 98.0)
            confidence_score = round(confidence_score, 1)

        # 4. Calculate Premium Ceiling Price
        # Ceiling is for boutique buyers/luxury channels (normally 30-40% markup above recommended)
        ceiling_markup = 1.35
        if request.craftsmanship_level.lower() in ["high", "handcrafted"]:
            ceiling_markup = 1.45
        ceiling_price = math.ceil(round(recommended_price * ceiling_markup, 4))

        # 5. Formulate Cost Breakdown
        # Profit = Selling Price - Total Cost
        # Profit Margin (%) = (Profit / Selling Price) * 100
        # Markup (%) = (Profit / Total Cost) * 100
        profit_margin_rec = recommended_price - total_cost
        profit_margin_pct = (profit_margin_rec / recommended_price) * 100 if recommended_price > 0 else 0.0
        markup_pct = (profit_margin_rec / total_cost) * 100 if total_cost > 0 else 0.0

        cost_breakdown = CostBreakdown(
            material_cost=round(request.material_cost, 2),
            labor_cost=round(labor_cost, 2),
            overhead_cost=round(request.overhead_cost, 2),
            total_cost=round(total_cost, 2),
            profit_margin_at_recommended=round(profit_margin_rec, 2),
            profit_margin_percentage=round(profit_margin_pct, 2),
            markup_percentage=round(markup_pct, 2)
        )

        # 6. Formulate Market Comparison
        market_comparison = MarketComparison(
            median_market_price=round(median_market_price, 2),
            price_range_min=round(price_min, 2),
            price_range_max=round(price_max, 2),
            similar_items_found=similar_items
        )

        # 7. Formulate Explanations
        explanations = self._generate_explanations(request, cost_breakdown, market_comparison, recommended_price, is_cold_start)

        return PricingResponse(
            floor_price=floor_price,
            recommended_price=recommended_price,
            ceiling_price=ceiling_price,
            confidence_score=confidence_score,
            cost_breakdown=cost_breakdown,
            market_comparison=market_comparison,
            explanations=explanations
        )

    @staticmethod
    def compute_pricing_metrics(
        material_cost: float,
        labor_cost: float,
        other_costs: float,
        selling_price: float
    ) -> Dict[str, float]:
        """Centralized deterministic Fair-Price calculation helper."""
        total_cost = round(max(0.0, material_cost) + max(0.0, labor_cost) + max(0.0, other_costs), 2)
        profit = round(selling_price - total_cost, 2)
        profit_margin_pct = round((profit / selling_price) * 100, 2) if selling_price > 0 else 0.0
        markup_pct = round((profit / total_cost) * 100, 2) if total_cost > 0 else 0.0
        floor_cost_plus_10 = round(total_cost * 1.10, 2)
        return {
            "total_cost": total_cost,
            "profit": profit,
            "profit_margin_percentage": profit_margin_pct,
            "markup_percentage": markup_pct,
            "floor_price": floor_cost_plus_10,
        }

    def _generate_explanations(
        self,
        request: PricingRequest,
        cost: CostBreakdown,
        market: MarketComparison,
        rec_price: float,
        is_cold_start: bool
    ) -> MultilingualExplanation:
        """Generates clear, simple explanations in English and Hindi for low-literacy users, with visual breakdown data."""
        
        # Rounded numbers for user display
        rec_val = int(rec_price)
        mat_val = int(request.material_cost)
        lab_val = int(cost.labor_cost)
        hrs_val = int(request.labor_hours)
        mkt_median = int(market.median_market_price)
        profit_val = int(cost.profit_margin_at_recommended)
        profit_pct = round(cost.profit_margin_percentage, 1)
        markup_pct = round(cost.markup_percentage, 1)

        # English Explanation
        if is_cold_start:
            en_desc = (
                f"We recommend a price of ₹{rec_val:,}. This covers your material cost (₹{mat_val:,}) "
                f"and pays you a fair wage of ₹{lab_val:,} for your {hrs_val} hours of work. "
                f"We couldn't find matching items online, so we added a {markup_pct}% markup ({profit_pct}% profit margin, ₹{profit_val:,})."
            )
        else:
            en_desc = (
                f"We recommend a price of ₹{rec_val:,}. This covers your material cost (₹{mat_val:,}) "
                f"and pays you a fair wage of ₹{lab_val:,} for your {hrs_val} hours of work. "
                f"Similar items online typically sell for about ₹{mkt_median:,}, giving you a "
                f"{profit_pct}% profit margin ({markup_pct}% markup, ₹{profit_val:,}) without overpricing."
            )

        # Hindi Explanation
        if is_cold_start:
            hi_desc = (
                f"हम ₹{rec_val:,} कीमत की सलाह देते हैं। यह आपकी सामग्री की लागत (₹{mat_val:,}) को कवर करता है "
                f"और आपके {hrs_val} घंटे के काम के लिए ₹{lab_val:,} की उचित मजदूरी देता है। "
                f"हमें ऑनलाइन कोई मिलता-जुलता उत्पाद नहीं मिला, इसलिए हमने 25% का मानक मुनाफा (₹{profit_val:,}) जोड़ा है।"
            )
        else:
            hi_desc = (
                f"हम ₹{rec_val:,} कीमत की सलाह देते हैं। यह आपकी सामग्री की लागत (₹{mat_val:,}) को कवर करता है "
                f"और आपके {hrs_val} घंटे के काम के लिए ₹{lab_val:,} की उचित मजदूरी देता है। "
                f"ऑनलाइन ऐसे सामान लगभग ₹{mkt_median:,} में बिकते हैं। यह कीमत आपको बिना नुकसान के "
                f"{profit_pct}% मुनाफा (₹{profit_val:,}) दिलाएगी।"
            )

        # Simplified Visual cards data structure for low-literacy layout
        visual_breakdown = [
            {
                "key": "material_cost",
                "label_en": "Material Cost",
                "label_hi": "सामग्री की लागत",
                "value": f"₹{mat_val}",
                "status": "cost",
                "icon": "inventory_2"
            },
            {
                "key": "labor_cost",
                "label_en": f"Labor Wage ({hrs_val} hrs)",
                "label_hi": f"मजदूरी ({hrs_val} घंटे)",
                "value": f"₹{lab_val}",
                "status": "cost",
                "icon": "schedule"
            },
            {
                "key": "market_average",
                "label_en": "Online Market Average",
                "label_hi": "ऑनलाइन औसत कीमत",
                "value": "N/A" if is_cold_start else f"₹{mkt_median}",
                "status": "info",
                "icon": "trending_up"
            },
            {
                "key": "net_profit",
                "label_en": "Your Profit Earnings",
                "label_hi": "आपका मुनाफा",
                "value": f"₹{profit_val} ({profit_pct}%)",
                "status": "success",
                "icon": "payments"
            }
        ]

        return MultilingualExplanation(
            en=en_desc,
            hi=hi_desc,
            visual_breakdown=visual_breakdown
        )
