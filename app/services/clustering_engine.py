import math
import uuid
import logging
from typing import List, Dict, Any, Optional
from app.schemas.buyer_matching import (
    BuyerRequirement,
    ArtisanMatchResult,
    CapacityClusterResult,
    ArtisanClusterMember
)

logger = logging.getLogger("clustering_engine")

class ArtisanClusteringEngine:
    def __init__(self):
        pass

    def form_capacity_clusters(
        self,
        requirement: BuyerRequirement,
        matched_artisans: List[ArtisanMatchResult],
        max_clusters: int = 2
    ) -> List[CapacityClusterResult]:
        """
        Forms collaborative artisan capacity clusters when individual artisan capacity
        is insufficient to satisfy a large B2B bulk order within the requested timeline.
        """
        target_qty = requirement.quantity_required
        
        # Filter candidate artisans who have high craft compatibility (match score >= 60%)
        candidates = [a for a in matched_artisans if a.scores.product_similarity_score >= 60.0]
        if len(candidates) < 2:
            # Expand with top-ranked artisans so collaborative guilds can still form for niche/rare crafts
            seen_ids = {c.artisan_id for c in candidates}
            for a in matched_artisans:
                if a.artisan_id not in seen_ids:
                    candidates.append(a)
                    seen_ids.add(a.artisan_id)
                if len(candidates) >= 4:
                    break

        clusters: List[CapacityClusterResult] = []

        # Strategy 1: Geographic / Regional Affinity Cluster (Group artisans in same state/cluster hub)
        state_groups: Dict[str, List[ArtisanMatchResult]] = {}
        for c in candidates:
            state_groups.setdefault(c.state, []).append(c)

        for state, state_artisans in state_groups.items():
            if len(state_artisans) >= 2 or sum(a.monthly_capacity for a in state_artisans) >= target_qty * 0.7:
                cluster = self._build_cluster(
                    requirement=requirement,
                    artisan_subset=state_artisans,
                    cluster_name=f"{state} Regional {requirement.category} Artisans Collective",
                    target_qty=target_qty
                )
                if cluster:
                    clusters.append(cluster)
                    if len(clusters) >= max_clusters:
                        break

        # Strategy 2: High-Score Complementary Capacity Cluster (Top ranked artisans pooled)
        if len(clusters) < max_clusters and len(candidates) >= 2:
            top_ranked = candidates[:3]
            cluster = self._build_cluster(
                requirement=requirement,
                artisan_subset=top_ranked,
                cluster_name=f"All-India Master {requirement.category} Guild",
                target_qty=target_qty
            )
            if cluster and not any(c.cluster_name == cluster.cluster_name for c in clusters):
                clusters.append(cluster)

        return clusters

    def _build_cluster(
        self,
        requirement: BuyerRequirement,
        artisan_subset: List[ArtisanMatchResult],
        cluster_name: str,
        target_qty: int
    ) -> Optional[CapacityClusterResult]:
        if not artisan_subset:
            return None

        total_available_cap = sum(a.monthly_capacity for a in artisan_subset)
        if total_available_cap == 0:
            return None

        members: List[ArtisanClusterMember] = []
        allocated_so_far = 0
        weighted_price_sum = 0.0
        weighted_score_sum = 0.0

        for i, a in enumerate(artisan_subset):
            # Proportional allocation based on artisan capacity share
            cap_share = a.monthly_capacity / total_available_cap
            if i == len(artisan_subset) - 1:
                # Last artisan takes remainder
                alloc = max(target_qty - allocated_so_far, 1)
            else:
                alloc = min(math.ceil(target_qty * cap_share), a.monthly_capacity)

            allocated_so_far += alloc
            unit_price = a.sample_product_price or requirement.max_unit_budget
            weighted_price_sum += (unit_price * alloc)
            weighted_score_sum += (a.scores.overall_match_score * alloc)

            members.append(
                ArtisanClusterMember(
                    artisan_id=a.artisan_id,
                    artisan_name=a.artisan_name,
                    location=a.location,
                    allocated_units=alloc,
                    individual_monthly_capacity=a.monthly_capacity,
                    unit_price=float(unit_price),
                    sub_score=float(a.scores.overall_match_score)
                )
            )

        total_fulfilled = sum(m.allocated_units for m in members)
        blended_price = round(weighted_price_sum / max(total_fulfilled, 1), 2)
        blended_score = round(weighted_score_sum / max(total_fulfilled, 1), 1)

        # Parallel crafting turnaround: time = max individual time across parallel workers
        max_worker_days = max(
            math.ceil((m.allocated_units / max(m.individual_monthly_capacity, 1)) * 30)
            for m in members
        )
        lead_time = max(max_worker_days, 7)

        # Cluster explanation
        member_allocations_str = ", ".join([f"{m.artisan_name} ({m.allocated_units} units)" for m in members])
        explanation = (
            f"Artisan Cluster '{cluster_name}' combines {len(members)} master workshops with pooled capacity of "
            f"{total_available_cap} units/month. Fulfills the entire order of {target_qty} {requirement.category} units "
            f"via parallel crafting in ~{lead_time} days at a blended rate of ₹{blended_price:,.0f}/unit. "
            f"Allocations: {member_allocations_str}."
        )

        return CapacityClusterResult(
            cluster_id=f"cluster_{uuid.uuid4().hex[:6]}",
            cluster_name=cluster_name,
            total_cluster_capacity=total_available_cap,
            target_quantity_fulfilled=total_fulfilled,
            blended_unit_price=blended_price,
            overall_cluster_match_score=blended_score,
            estimated_cluster_lead_time_days=lead_time,
            members=members,
            cluster_explanation=explanation
        )
