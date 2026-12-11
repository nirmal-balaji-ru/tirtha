import math
import logging
from typing import List, Dict, Any, Tuple, Optional
from app.schemas.buyer_matching import (
    BuyerRequirement,
    MatchScoreBreakdown,
    ArtisanMatchResult,
    MatchResponse
)
from app.schemas.artisan import ArtisanProfile

logger = logging.getLogger("matching_engine")

class AIMatchingEngine:
    def __init__(self):
        pass

    def evaluate_artisan_match(
        self,
        requirement: BuyerRequirement,
        artisan: ArtisanProfile,
        sample_product: Optional[Dict[str, Any]] = None
    ) -> ArtisanMatchResult:
        """
        Calculates multi-factor explainable match score for an individual artisan against buyer requirements.
        Factors:
        1. Product & Craft Category/Material Match (40%)
        2. Price Compatibility (25%)
        3. Production Capacity (20%)
        4. Location Proximity (10%)
        5. Quantity Feasibility (5%)
        """
        key_strengths = []
        risk_factors = []

        # ----------------------------------------------------
        # 1. Product & Craft Category/Material Match (0 - 100)
        # ----------------------------------------------------
        craft_str = f"{artisan.craft} {' '.join(artisan.skills)} {sample_product.get('description', '') if sample_product else ''} {sample_product.get('category', '') if sample_product else ''}".lower()
        query_terms = requirement.product_query.lower().split()
        req_cat = requirement.category.lower()
        
        # Primary category check
        cat_match = req_cat in craft_str or (sample_product and req_cat == sample_product.get("category", "").lower())
        
        # Word overlap count
        overlap = sum(1 for w in query_terms if w in craft_str and len(w) > 3)
        overlap_ratio = overlap / max(len(query_terms), 1)
        
        if cat_match:
            prod_sim = 75.0 + min(overlap_ratio * 20.0, 20.0)
            key_strengths.append(f"Direct category match: {artisan.craft}")
        else:
            prod_sim = max(min(overlap_ratio * 40.0, 35.0), 10.0)
            risk_factors.append(f"Artisan craft ({artisan.craft}) does not match requested category ({requirement.category})")
        
        if requirement.material_preference:
            mat_pref = requirement.material_preference.lower()
            if mat_pref in craft_str:
                prod_sim = min(prod_sim + 10.0, 99.0)
                key_strengths.append(f"Specialized in requested material: {requirement.material_preference}")
            elif cat_match:
                prod_sim -= 5.0
                
        prod_score = max(min(prod_sim, 99.0), 5.0)

        # ----------------------------------------------------
        # 2. Price Compatibility (0 - 100)
        # ----------------------------------------------------
        artisan_price = sample_product.get("price", sample_product.get("final_price", 850.0)) if sample_product else 850.0
        budget = requirement.max_unit_budget
        
        if artisan_price <= budget:
            savings_pct = (budget - artisan_price) / budget
            price_score = min(85.0 + (savings_pct * 15.0), 100.0)
            key_strengths.append(f"Unit price ₹{artisan_price:.0f} is within budget of ₹{budget:.0f}")
        else:
            over_pct = (artisan_price - budget) / budget
            if over_pct <= 0.15:
                price_score = max(80.0 - (over_pct * 150.0), 55.0)
                risk_factors.append(f"Artisan price (₹{artisan_price:.0f}) slightly exceeds budget (₹{budget:.0f})")
            else:
                price_score = max(50.0 - (over_pct * 100.0), 15.0)
                risk_factors.append(f"Price gap of {over_pct*100:.1f}% requires bulk negotiation")

        # ----------------------------------------------------
        # 3. Production Capacity (0 - 100)
        # ----------------------------------------------------
        order_qty = requirement.quantity_required
        monthly_cap = artisan.monthly_capacity
        
        if monthly_cap >= order_qty:
            cap_ratio = order_qty / monthly_cap
            capacity_score = 95.0 if cap_ratio <= 0.8 else 88.0
            key_strengths.append(f"Monthly capacity ({monthly_cap} units) covers required {order_qty} units")
            can_fulfill_solo = True
        else:
            cap_ratio = monthly_cap / order_qty
            capacity_score = max(min(cap_ratio * 90.0, 85.0), 30.0)
            risk_factors.append(f"Artisan capacity ({monthly_cap}/mo) covers {cap_ratio*100:.0f}% of required {order_qty} units")
            can_fulfill_solo = False

        # ----------------------------------------------------
        # 4. Location Proximity (0 - 100)
        # ----------------------------------------------------
        pref_loc = (requirement.preferred_location or "").lower()
        if not pref_loc or "all india" in pref_loc:
            location_score = 90.0
        elif artisan.state.lower() in pref_loc or pref_loc in artisan.location.lower():
            location_score = 98.0
            key_strengths.append(f"Direct regional match: {artisan.location}")
        else:
            location_score = 75.0
            risk_factors.append(f"Located in {artisan.state}, transit required")

        # ----------------------------------------------------
        # 5. Quantity & Timeline Feasibility (0 - 100)
        # ----------------------------------------------------
        timeline_days = requirement.required_timeline_days
        est_days = max(math.ceil((order_qty / max(monthly_cap, 1)) * 30), 5)
        
        if est_days <= timeline_days:
            qty_score = 95.0
            key_strengths.append(f"Estimated turnaround {est_days} days satisfies {timeline_days}-day deadline")
        else:
            delay = est_days - timeline_days
            qty_score = max(90.0 - (delay * 2.0), 30.0)
            risk_factors.append(f"Estimated fulfillment ({est_days} days) exceeds requested timeline ({timeline_days} days)")

        # ----------------------------------------------------
        # Composite Weighted Score with Category Guardrail
        # ----------------------------------------------------
        if not cat_match:
            # If craft category does not match at all, heavily cap overall score
            overall = min((prod_score * 0.5) + (price_score * 0.2) + (capacity_score * 0.2) + (location_score * 0.1), 45.0)
        else:
            overall = (
                (prod_score * 0.40) +
                (price_score * 0.25) +
                (capacity_score * 0.20) +
                (location_score * 0.10) +
                (qty_score * 0.05)
            )
            
        overall_round = round(overall, 1)

        # Human-readable explanation summary
        explanation = (
            f"{overall_round}% Match Score: {artisan.name} specializes in {artisan.craft} ({prod_score:.0f}% craft fit) "
            f"at ₹{artisan_price:.0f}/unit vs ₹{budget:.0f} budget ({price_score:.0f}% price fit) "
            f"with {monthly_cap} monthly capacity ({capacity_score:.0f}% capacity fit) located in {artisan.location}."
        )

        breakdown = MatchScoreBreakdown(
            product_similarity_score=round(prod_score, 1),
            price_compatibility_score=round(price_score, 1),
            capacity_score=round(capacity_score, 1),
            location_score=round(location_score, 1),
            quantity_score=round(qty_score, 1),
            overall_match_score=overall_round,
            explanation_summary=explanation,
            key_strengths=key_strengths,
            risk_factors=risk_factors
        )

        return ArtisanMatchResult(
            artisan_id=artisan.id,
            artisan_name=artisan.name,
            craft=artisan.craft,
            location=artisan.location,
            state=artisan.state,
            experience_years=artisan.experience_years,
            monthly_capacity=artisan.monthly_capacity,
            rating=artisan.rating,
            verified=artisan.verified,
            sample_product_id=sample_product.get("id") if sample_product else None,
            sample_product_name=sample_product.get("product_name", sample_product.get("title", f"Handcrafted {artisan.craft}")) if sample_product else f"Handcrafted {artisan.craft}",
            sample_product_price=float(artisan_price),
            scores=breakdown,
            estimated_fulfillment_days=est_days,
            can_fulfill_solo=can_fulfill_solo
        )

    def match_artisans_for_requirement(
        self,
        requirement: BuyerRequirement,
        artisans: List[ArtisanProfile],
        products_map: Dict[str, Dict[str, Any]]
    ) -> List[ArtisanMatchResult]:
        """
        Ranks all artisans against buyer requirement using explainable multi-factor scoring.
        """
        results = []
        for artisan in artisans:
            sample_prod = None
            for p in products_map.values():
                if p.get("artisan_id") == artisan.id:
                    sample_prod = p
                    break
                    
            match_res = self.evaluate_artisan_match(requirement, artisan, sample_prod)
            results.append(match_res)

        # Sort descending by overall match score
        results.sort(key=lambda x: x.scores.overall_match_score, reverse=True)
        return results
