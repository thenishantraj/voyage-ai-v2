"""
Curated Destination Dataset Loader (460+ India & Global Destinations)
"""

import json
import os
from typing import Any, Dict, List

DESTINATION_CATEGORIES: List[str] = [
    "Hill Station",
    "Beach",
    "Heritage",
    "Spiritual",
    "Adventure",
    "Wildlife",
    "City/Luxury",
    "Hidden Gem",
]


def _get_dataset_path() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "destinations.json")


def generate_destinations() -> List[Dict[str, Any]]:
    """Load the curated 468-destination India & Global dataset from data/destinations.json."""
    path = _get_dataset_path()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def get_dataset_summary(destinations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Return high-level dataset counts for landing page stats and filters."""
    india = [d for d in destinations if d.get("scope") == "India"]
    intl = [d for d in destinations if d.get("scope") == "International"]
    states = sorted({d.get("state_region", "") for d in india if d.get("state_region")})
    countries = sorted({d.get("country", "") for d in destinations if d.get("country")})
    return {
        "total": len(destinations),
        "india_count": len(india),
        "intl_count": len(intl),
        "india_states": len(states),
        "countries": len(countries),
    }
