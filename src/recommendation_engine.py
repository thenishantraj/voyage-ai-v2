"""
VoyageAI Confidence Scoring Engine
Combines Weighted Geometric Mean (v1) + Multi-Factor Travel DNA Scoring (v2)
plus INR/USD Trip Cost Breakdown & Day-by-Day Itinerary Generator.
"""

from typing import Any, Dict, List, Optional
import numpy as np


class ConfidenceEngine:
    """Main engine for calculating weighted geometric mean confidence scores."""

    def __init__(self) -> None:
        self.weights: Dict[str, float] = {
            "budget_score": 0.25,
            "dna_match": 0.30,
            "weather_score": 0.20,
            "crowd_score": 0.10,
            "interest_score": 0.15,
        }

    def calculate_recommendations(
        self, destinations: List[Dict[str, Any]], user_prefs: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Score and rank destinations using Weighted Geometric Mean."""
        recommendations: List[Dict[str, Any]] = []
        trip_days = int(user_prefs.get("trip_days", 4))

        for dest in destinations:
            scores = self._calculate_individual_scores(dest, user_prefs, trip_days)
            confidence_score = self._weighted_geometric_mean(scores)

            rec = dest.copy()
            rec.update(
                {
                    "confidence_score": round(min(99.5, max(10.0, confidence_score)), 1),
                    "budget_score": round(scores["budget_score"], 1),
                    "weather_score_calc": round(scores["weather_score"], 1),
                    "crowd_score_calc": round(scores["crowd_score"], 1),
                    "dna_match": round(scores["dna_match"], 1),
                    "interest_score": round(scores["interest_score"], 1),
                    "estimated_trip_inr": int(dest.get("daily_budget_inr", 2500) * trip_days),
                    "estimated_trip_usd": round((dest.get("daily_budget_inr", 2500) * trip_days) / 84.0, 0),
                    "breakdown": scores,
                }
            )
            recommendations.append(rec)

        recommendations.sort(key=lambda x: x["confidence_score"], reverse=True)
        return recommendations

    def _calculate_individual_scores(
        self, dest: Dict[str, Any], prefs: Dict[str, Any], trip_days: int
    ) -> Dict[str, float]:
        scores: Dict[str, float] = {}

        # 1. Budget Score (INR total trip cost vs user min-max INR)
        trip_cost = float(dest.get("daily_budget_inr", 2500) * trip_days)
        b_min = float(prefs.get("budget_min", 5000))
        b_max = float(prefs.get("budget_max", 40000))

        if trip_cost <= b_min:
            scores["budget_score"] = 9.8
        elif trip_cost <= b_max:
            span = max(1.0, b_max - b_min)
            pos = (trip_cost - b_min) / span
            scores["budget_score"] = round(9.8 - (pos * 1.8), 2)
        else:
            over_ratio = min(1.0, (trip_cost - b_max) / max(1.0, b_max))
            scores["budget_score"] = round(max(2.0, 7.5 - over_ratio * 5.5), 2)

        # 2. Weather & Best Month Score
        base_weather = float(dest.get("weather_score", 8.0))
        travel_month = prefs.get("travel_month", "Any")
        best_months = dest.get("best_months", [])
        if travel_month and travel_month != "Any":
            if travel_month in best_months:
                base_weather = min(10.0, base_weather + 1.1)
            else:
                base_weather = max(3.5, base_weather - 2.2)
        w_priority = float(prefs.get("weather_priority", 7)) / 10.0
        scores["weather_score"] = round(min(10.0, max(2.0, base_weather * (0.65 + 0.35 * w_priority))), 2)

        # 3. Crowd Tolerance Score
        dest_crowd = float(dest.get("crowd_score", 5.5))
        crowd_tol = float(prefs.get("crowd_tolerance", 6))
        diff = abs(dest_crowd - crowd_tol)
        scores["crowd_score"] = round(max(2.5, 10.0 - diff * 0.85), 2)

        # 4. 7-D Travel DNA Match Score
        scores["dna_match"] = round(self._calculate_dna_match(dest, prefs.get("travel_dna")), 2)

        # 5. Category / Interest Match Score
        selected_cats = prefs.get("categories", [])
        if not selected_cats or "All" in selected_cats or dest.get("category") in selected_cats:
            scores["interest_score"] = 9.5
        else:
            scores["interest_score"] = 5.5

        return scores

    def _calculate_dna_match(
        self, dest: Dict[str, Any], user_dna: Optional[Dict[str, float]]
    ) -> float:
        affinity = dest.get("dna_affinity", {})
        if not user_dna or not affinity:
            return 8.0

        dims = [
            "adventure",
            "relaxation",
            "culture",
            "nature",
            "nightlife_food",
            "budget_friendly",
            "safety_family",
        ]
        u_vec = np.array([float(user_dna.get(d, 6.0)) for d in dims], dtype=float)
        d_vec = np.array([float(affinity.get(d, 6.0)) for d in dims], dtype=float)

        norm_u = np.linalg.norm(u_vec)
        norm_d = np.linalg.norm(d_vec)
        if norm_u == 0 or norm_d == 0:
            return 7.5

        cosine_sim = float(np.dot(u_vec, d_vec) / (norm_u * norm_d))
        # Distance penalty so high-magnitude alignment matters too
        mean_abs_diff = float(np.mean(np.abs(u_vec - d_vec)))
        combined = (cosine_sim * 6.5) + max(0.0, (10.0 - mean_abs_diff) * 0.35)
        return min(10.0, max(2.5, combined))

    def _weighted_geometric_mean(self, scores: Dict[str, float]) -> float:
        """Weighted Geometric Mean scaled to 0-100 confidence percentage."""
        log_sum = 0.0
        total_w = 0.0
        for key, weight in self.weights.items():
            val = max(1.0, min(10.0, float(scores.get(key, 6.0))))
            log_sum += weight * np.log(val)
            total_w += weight

        if total_w == 0:
            return 75.0
        gmean_10 = float(np.exp(log_sum / total_w))
        return gmean_10 * 10.0


def generate_itinerary_and_budget(dest: Dict[str, Any], trip_days: int = 4) -> Dict[str, Any]:
    """Generate a realistic cost breakdown and day-by-day itinerary for a destination."""
    days = max(1, min(14, int(trip_days)))
    daily_inr = float(dest.get("daily_budget_inr", 2500))
    total_inr = round(daily_inr * days)
    total_usd = round(total_inr / 84.0, 1)

    stay_inr = round(total_inr * 0.45)
    food_inr = round(total_inr * 0.25)
    transport_inr = round(total_inr * 0.20)
    activities_inr = total_inr - (stay_inr + food_inr + transport_inr)

    attractions = dest.get("attractions") or dest.get("highlights") or ["Local Landmark", "Old Town Walk", "Scenic Viewpoint"]
    hub = dest.get("nearest_hub", "Nearest Airport / Railway Station")
    name = dest.get("name", "Destination")
    cat = dest.get("category", "Explore")

    itinerary: List[Dict[str, str]] = []
    for day in range(1, days + 1):
        if day == 1:
            plan = f"Arrive via {hub}, check in, relax, and take an evening orientation walk around {attractions[0]}."
        elif day == days:
            last_spot = attractions[-1]
            plan = f"Sunrise leisure morning, souvenir shopping, quick visit to {last_spot}, and depart via {hub}."
        else:
            spot = attractions[(day - 1) % len(attractions)]
            next_spot = attractions[day % len(attractions)]
            plan = f"Full-day {cat.lower()} exploration covering {spot} in the morning and {next_spot} by sunset, followed by local cuisine."
        itinerary.append({"day": f"Day {day}", "plan": plan})

    return {
        "days": days,
        "total_inr": total_inr,
        "total_usd": total_usd,
        "breakdown_inr": {
            "Stay & Accommodation (45%)": stay_inr,
            "Food & Dining (25%)": food_inr,
            "Local Transport (20%)": transport_inr,
            "Activities & Entry Fees (10%)": activities_inr,
        },
        "itinerary": itinerary,
    }
