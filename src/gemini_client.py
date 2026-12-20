"""
Google Gemini API Integration for VoyageAI
Generates personalized trip justifications and honest regret previews.
"""

import json
import os
from typing import Any, Dict, Optional

import google.generativeai as genai
import streamlit as st


class GeminiExplainer:
    """AI-powered trip explanation generator using Gemini 2.5 Flash / 1.5 Flash."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or self._resolve_api_key()
        self.model = None
        self.mock_mode = True

        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                for model_name in ("gemini-2.5-flash", "gemini-1.5-flash"):
                    try:
                        self.model = genai.GenerativeModel(model_name)
                        self.mock_mode = False
                        break
                    except Exception:
                        continue
            except Exception:
                self.mock_mode = True

    @staticmethod
    def _resolve_api_key() -> str:
        try:
            if hasattr(st, "secrets"):
                for k in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
                    val = str(st.secrets.get(k, "")).strip()
                    if val:
                        return val
        except Exception:
            pass
        return (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()

    def generate_trip_explanation(
        self,
        destination: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]],
        preferences: Dict[str, Any],
    ) -> Dict[str, str]:
        """Generate 'Why This Trip?' and 'Regret Preview' for a recommended destination."""
        if self.mock_mode or self.model is None:
            return self._generate_smart_fallback(destination, user_profile, preferences)

        try:
            prompt = self._build_prompt(destination, user_profile, preferences)
            response = self.model.generate_content(prompt)
            if getattr(response, "text", None):
                return self._parse_response(response.text, destination, user_profile, preferences)
        except Exception:
            pass
        return self._generate_smart_fallback(destination, user_profile, preferences)

    def _build_prompt(
        self,
        dest: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]],
        prefs: Dict[str, Any],
    ) -> str:
        personality = (user_profile or {}).get("personality_type", "Balanced Explorer")
        dna = (user_profile or {}).get("dimensions", {})
        attractions = ", ".join((dest.get("attractions") or dest.get("highlights") or [])[:4])
        return f"""You are a Travel Decision Psychologist for VoyageAI.
Traveler Profile:
- Archetype: {personality}
- 7-D DNA Scores: {json.dumps(dna)}
- Budget Range (INR): ₹{prefs.get('budget_min', 5000):,.0f} - ₹{prefs.get('budget_max', 40000):,.0f}

Destination: {dest.get('name')}, {dest.get('state_region', '')}, {dest.get('country')}
- Category: {dest.get('category')}
- Best Season: {dest.get('best_season')}
- Daily Budget: ₹{dest.get('daily_budget_inr', 2500):,.0f}/day
- Attractions: {attractions}
- Confidence Score: {dest.get('confidence_score', 85)}%

Produce two crisp sections:
JUSTIFICATION: 100-140 words explaining why this destination aligns with their Travel DNA, budget, and timing.
REGRET_PREVIEW: 60-90 words honestly highlighting potential trade-offs (crowds, travel fatigue, weather, or cost)."""

    def _parse_response(
        self,
        text: str,
        dest: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]],
        prefs: Dict[str, Any],
    ) -> Dict[str, str]:
        just_lines, reg_lines = [], []
        section = None
        for line in text.strip().splitlines():
            clean = line.strip()
            if clean.upper().startswith("JUSTIFICATION:"):
                section = "j"
                rest = clean.split(":", 1)[1].strip()
                if rest:
                    just_lines.append(rest)
            elif clean.upper().startswith("REGRET_PREVIEW:"):
                section = "r"
                rest = clean.split(":", 1)[1].strip()
                if rest:
                    reg_lines.append(rest)
            elif section == "j" and clean:
                just_lines.append(clean)
            elif section == "r" and clean:
                reg_lines.append(clean)

        if just_lines and reg_lines:
            return {"justification": " ".join(just_lines), "regret_preview": " ".join(reg_lines)}
        return self._generate_smart_fallback(dest, user_profile, prefs)

    def _generate_smart_fallback(
        self,
        dest: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]],
        prefs: Dict[str, Any],
    ) -> Dict[str, str]:
        personality = (user_profile or {}).get("personality_type", "Balanced Explorer")
        name = dest.get("name", "this destination")
        cat = dest.get("category", "curated")
        attractions = ", ".join((dest.get("attractions") or [])[:3]) or "its signature landmarks"
        daily_inr = dest.get("daily_budget_inr", 2500)
        best_season = dest.get("best_season", "peak season")
        crowd = float(dest.get("crowd_score", 6.0))
        hub = dest.get("nearest_hub", "its nearest transit hub")

        justification = (
            f"As a **{personality}**, **{name}** scores **{dest.get('confidence_score', 85)}%** for your Travel DNA. "
            f"Its {cat.lower()} profile shines through {attractions}, while keeping daily expenses near ₹{daily_inr:,.0f}/day. "
            f"Connectivity via {hub} makes a {dest.get('ideal_duration', 4)}-day trip smooth and high-value."
        )

        if crowd >= 7.5:
            crowd_note = "popular spots get crowded during peak hours, so early-morning visits are essential"
        elif crowd <= 4.0:
            crowd_note = "remote infrastructure means fewer nightlife options and simpler transit connections"
        else:
            crowd_note = "booking stays in advance is wise during prime weekends"

        regret_preview = (
            f"Watch out for timing: {name} is best experienced in **{best_season}**. "
            f"Also, {crowd_note}. If your chosen month falls outside this window, weather or transit delays could trim outdoor plans."
        )
        return {"justification": justification, "regret_preview": regret_preview}
