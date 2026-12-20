"""
VoyageAI v2.0 — Confidence-First AI Travel Decision Engine
No-Sidebar Web App with Landing Page, 468+ India & Global Destinations,
7-D Travel DNA, Weighted Geometric Mean Scoring, Interactive Map & Itinerary Planner.
"""

import os
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from src.gemini_client import GeminiExplainer
from src.recommendation_engine import ConfidenceEngine, generate_itinerary_and_budget
from src.synthetic_data import (
    DESTINATION_CATEGORIES,
    generate_destinations,
    get_dataset_summary,
)
from src.travel_dna import TRAVEL_PERSONALITIES, TravelPersonality

load_dotenv()

st.set_page_config(
    page_title="VoyageAI v2.0 | AI Travel Decision Engine",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_css() -> None:
    css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()


@st.cache_data(show_spinner=False)
def get_all_destinations() -> List[Dict[str, Any]]:
    return generate_destinations()


def init_state() -> None:
    defaults: Dict[str, Any] = {
        "page": "Home",
        "scope_filter": "India Only",
        "selected_categories": ["All"],
        "travel_dna": {
            "adventure": 7.0,
            "relaxation": 7.5,
            "culture": 7.5,
            "nature": 8.0,
            "nightlife_food": 6.5,
            "budget_friendly": 8.0,
            "safety_family": 8.0,
        },
        "personality_type": "Balanced Explorer",
        "compare_ids": [],
        "active_dest_id": None,
        "trip_days": 4,
        "budget_range": (6000, 35000),
        "travel_month": "Any",
        "weather_priority": 8,
        "crowd_tolerance": 6,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def go_to(page_name: str) -> None:
    st.session_state.page = page_name
    st.rerun()


def render_top_navbar() -> None:
    """Horizontal top navigation bar (no sidebar)."""
    st.markdown(
        """
        <div class="voyage-navbar">
            <div>
                <div class="voyage-brand">✈️ VoyageAI <span style="opacity:0.65;font-weight:500;">v2.0</span></div>
                <div class="voyage-sub">Confidence-First Travel Decision Engine • India & Global</div>
            </div>
            <div class="voyage-sub">🧬 7-D Travel DNA • 📊 Weighted Geometric Mean • 🇮🇳 333+ India & 🌍 135+ Global</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pages = [
        ("Home", "🏠 Home"),
        ("DNA", "🧬 Travel DNA"),
        ("Recommender", "🎯 Trip Recommender"),
        ("Map", "🗺️ Explore Map"),
        ("Compare", "⚖️ Compare & Itinerary"),
    ]
    cols = st.columns(len(pages))
    for col, (key, label) in zip(cols, pages):
        btn_type = "primary" if st.session_state.page == key else "secondary"
        if col.button(label, key=f"nav_{key}", type=btn_type, use_container_width=True):
            go_to(key)
    st.markdown("")


def _plot_dna_radar(
    series_list: List[Dict[str, Any]], title: str = "7-D Travel DNA Fingerprint"
) -> go.Figure:
    dims = [
        ("adventure", "Adventure"),
        ("relaxation", "Relaxation"),
        ("culture", "Culture"),
        ("nature", "Nature"),
        ("nightlife_food", "Food & Nightlife"),
        ("budget_friendly", "Budget Friendly"),
        ("safety_family", "Safety & Family"),
    ]
    labels = [d[1] for d in dims] + [dims[0][1]]
    fig = go.Figure()
    colors = ["#38bdf8", "#10b981", "#f59e0b", "#a855f7"]

    for idx, item in enumerate(series_list):
        vals = [float(item["dna"].get(d[0], 6.0)) for d in dims]
        vals.append(vals[0])
        fig.add_trace(
            go.Scatterpolar(
                r=vals,
                theta=labels,
                fill="toself",
                name=item["name"],
                line=dict(color=colors[idx % len(colors)], width=2.5),
            )
        )

    fig.update_layout(
        title=title,
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 10], gridcolor="rgba(128,128,128,0.25)"),
            angularaxis=dict(gridcolor="rgba(128,128,128,0.25)"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        margin=dict(l=40, r=40, t=55, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
    )
    return fig


def landing_page(destinations: List[Dict[str, Any]]) -> None:
    """Modern Landing Page with hero, stats, quick CTAs, and category explorer."""
    summary = get_dataset_summary(destinations)

    st.markdown(
        f"""
        <div class="voyage-hero">
            <span class="voyage-badge">✨ CONFIDENCE-FIRST TRAVEL INTELLIGENCE</span>
            <h1>Stop Guessing Destinations. Travel With Mathematical Confidence.</h1>
            <p>
                VoyageAI profiles your <strong>7-Dimensional Travel DNA</strong>, scores <strong>{summary['total']}+ curated destinations</strong>
                across India and the world using a <strong>Weighted Geometric Mean</strong> engine, previews honest trade-offs, and builds instant
                INR/USD budgets & day-by-day itineraries.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.3, 1.3, 1.4])
    with cta1:
        if st.button("🚀 Start Planning Your Trip", type="primary", use_container_width=True):
            go_to("Recommender")
    with cta2:
        if st.button("🧬 Take 7-D Travel DNA Quiz", use_container_width=True):
            go_to("DNA")
    with cta3:
        if st.button("🗺️ Open Interactive India & World Map", use_container_width=True):
            go_to("Map")

    st.markdown("")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(f'<div class="stat-box"><div class="stat-label">Total Destinations</div><div class="stat-value">{summary["total"]}+</div><div class="stat-sub">Curated & verified dataset</div></div>', unsafe_allow_html=True)
    with s2:
        st.markdown(f'<div class="stat-box"><div class="stat-label">Indian Destinations</div><div class="stat-value">🇮🇳 {summary["india_count"]}+</div><div class="stat-sub">Across {summary["india_states"]} States & UTs</div></div>', unsafe_allow_html=True)
    with s3:
        st.markdown(f'<div class="stat-box"><div class="stat-label">Global Destinations</div><div class="stat-value">🌍 {summary["intl_count"]}+</div><div class="stat-sub">Across {summary["countries"]} countries</div></div>', unsafe_allow_html=True)
    with s4:
        st.markdown('<div class="stat-box"><div class="stat-label">Scoring Engine</div><div class="stat-value">7-D DNA</div><div class="stat-sub">Weighted Geometric Mean + AI</div></div>', unsafe_allow_html=True)

    st.markdown("### 🧭 Explore by Travel Style")
    cat_icons = {
        "Hill Station": ("🏔️", "Misty peaks, tea gardens & cool mountain escapes"),
        "Beach": ("🏖️", "Coral islands, golden cliffs & turquoise lagoons"),
        "Heritage": ("🏛️", "UNESCO forts, ancient temples & timeless palaces"),
        "Spiritual": ("🕉️", "Sacred ghats, monasteries & soulful retreats"),
        "Adventure": ("🧗", "High passes, rafting, paragliding & treks"),
        "Wildlife": ("🐅", "Tiger reserves, rhinos & untouched rainforests"),
        "City/Luxury": ("🌆", "Skylines, food capitals & boutique experiences"),
        "Hidden Gem": ("💎", "Offbeat valleys, islands & zero-crowd wonders"),
    }

    row1 = st.columns(4)
    row2 = st.columns(4)
    for idx, cat in enumerate(DESTINATION_CATEGORIES):
        col = row1[idx] if idx < 4 else row2[idx - 4]
        icon, desc = cat_icons.get(cat, ("✈️", "Curated destinations"))
        with col:
            st.markdown(
                f'<div class="voyage-card"><div class="voyage-card-title">{icon} {cat}</div><p class="voyage-card-desc">{desc}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Explore {cat} →", key=f"cat_btn_{cat}", use_container_width=True):
                st.session_state.selected_categories = [cat]
                go_to("Recommender")


def dna_quiz_page() -> None:
    """7-Dimensional Travel DNA Profiler."""
    st.markdown(
        """
        <div class="voyage-hero">
            <span class="voyage-badge">🧬 PSYCHOLOGICAL TRAVEL PROFILER</span>
            <h1>Discover Your 7-Dimensional Travel DNA</h1>
            <p>Fine-tune how you actually like to travel so VoyageAI ranks destinations that truly fit your personality.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.15, 1])
    with c1:
        with st.form("dna_quiz_form"):
            dna = st.session_state.travel_dna
            adv = st.slider("🧗 Adventure & Thrill (Treks, Water Sports, Offbeat)", 1.0, 10.0, float(dna["adventure"]), 0.5)
            rel = st.slider("🧘 Relaxation & Comfort (Slow Pace, Resorts, Calm)", 1.0, 10.0, float(dna["relaxation"]), 0.5)
            cul = st.slider("🏛️ Culture, Heritage & Spirituality", 1.0, 10.0, float(dna["culture"]), 0.5)
            nat = st.slider("🌲 Nature, Wildlife & Landscapes", 1.0, 10.0, float(dna["nature"]), 0.5)
            nf = st.slider("🍜 Food, Cafes, Urban & Nightlife", 1.0, 10.0, float(dna["nightlife_food"]), 0.5)
            bud = st.slider("💰 Budget-Friendliness Priority", 1.0, 10.0, float(dna["budget_friendly"]), 0.5)
            saf = st.slider("🛡️ Safety & Family-Friendly Comfort", 1.0, 10.0, float(dna["safety_family"]), 0.5)

            if st.form_submit_button("💾 Save My Travel DNA & Find Trips", type="primary", use_container_width=True):
                new_dna = {
                    "adventure": adv,
                    "relaxation": rel,
                    "culture": cul,
                    "nature": nat,
                    "nightlife_food": nf,
                    "budget_friendly": bud,
                    "safety_family": saf,
                }
                st.session_state.travel_dna = new_dna

                # Determine closest archetype
                top_dim = max(new_dna, key=new_dna.get)
                mapping = {
                    "adventure": TravelPersonality.ADVENTURE_SEEKER,
                    "culture": TravelPersonality.CULTURE_CONNOISSEUR,
                    "nature": TravelPersonality.NATURE_IMMERSER,
                    "relaxation": TravelPersonality.RELAXATION_CHASER,
                    "nightlife_food": TravelPersonality.URBAN_EXPLORER,
                    "budget_friendly": TravelPersonality.SOCIAL_CONNECTOR,
                    "safety_family": TravelPersonality.LUXURY_ESCAPIST,
                }
                arch = mapping.get(top_dim, TravelPersonality.ADVENTURE_SEEKER)
                st.session_state.personality_type = arch.value
                st.success(f"Travel DNA Saved! Your Archetype: **{arch.value}**")

    with c2:
        st.plotly_chart(
            _plot_dna_radar([{"name": "Your Travel DNA", "dna": st.session_state.travel_dna}]),
            use_container_width=True,
        )
        st.info(f"**Current Archetype:** {st.session_state.personality_type}")


def _filter_destinations(
    destinations: List[Dict[str, Any]],
    scope_choice: str,
    region_choice: str,
    categories: List[str],
    search_q: str,
) -> List[Dict[str, Any]]:
    filtered = destinations
    if scope_choice == "India Only":
        filtered = [d for d in filtered if d.get("scope") == "India"]
    elif scope_choice == "International Only":
        filtered = [d for d in filtered if d.get("scope") == "International"]

    if region_choice and region_choice != "All":
        filtered = [
            d for d in filtered
            if d.get("state_region") == region_choice or d.get("country") == region_choice
        ]

    if categories and "All" not in categories:
        filtered = [d for d in filtered if d.get("category") in categories]

    if search_q.strip():
        q = search_q.lower().strip()
        filtered = [
            d for d in filtered
            if q in d.get("name", "").lower()
            or q in d.get("state_region", "").lower()
            or q in d.get("country", "").lower()
            or q in d.get("description", "").lower()
            or any(q in a.lower() for a in d.get("attractions", []))
        ]
    return filtered


def recommender_page(destinations: List[Dict[str, Any]]) -> None:
    """Smart India vs Global Trip Recommender with Weighted Geometric Mean + AI Explanations."""
    st.markdown("## 🎯 Smart Trip Recommender")

    f1, f2, f3, f4 = st.columns([1.2, 1.2, 1.2, 1.4])
    with f1:
        scope_options = ["India Only", "International Only", "Both"]
        scope_choice = st.radio(
            "Destination Scope",
            scope_options,
            index=scope_options.index(st.session_state.scope_filter) if st.session_state.scope_filter in scope_options else 0,
            horizontal=True,
        )
        st.session_state.scope_filter = scope_choice

    with f2:
        if scope_choice == "India Only":
            reg_opts = ["All"] + sorted({d["state_region"] for d in destinations if d["scope"] == "India"})
            reg_label = "State / UT (India)"
        elif scope_choice == "International Only":
            reg_opts = ["All"] + sorted({d["country"] for d in destinations if d["scope"] == "International"})
            reg_label = "Country"
        else:
            reg_opts = ["All"] + sorted({d["state_region"] if d["scope"] == "India" else d["country"] for d in destinations})
            reg_label = "State / Country"
        region_choice = st.selectbox(reg_label, reg_opts)

    with f3:
        cat_opts = ["All"] + DESTINATION_CATEGORIES
        default_cats = [c for c in st.session_state.selected_categories if c in cat_opts] or ["All"]
        categories = st.multiselect("Trip Style / Category", cat_opts, default=default_cats)
        st.session_state.selected_categories = categories or ["All"]

    with f4:
        search_q = st.text_input("Instant Search", placeholder="e.g., Manali, Bali, Tiger, Snow, Goa...")

    b1, b2, b3, b4 = st.columns([1.6, 1, 1, 1])
    with b1:
        budget_range = st.slider(
            "Total Trip Budget (INR ₹)",
            min_value=3000,
            max_value=200000,
            value=st.session_state.budget_range,
            step=1000,
        )
        st.session_state.budget_range = budget_range
    with b2:
        trip_days = st.slider("Trip Duration (Days)", 1, 14, int(st.session_state.trip_days))
        st.session_state.trip_days = trip_days
    with b3:
        months = ["Any", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        travel_month = st.selectbox("Travel Month", months, index=months.index(st.session_state.travel_month))
        st.session_state.travel_month = travel_month
    with b4:
        crowd_tol = st.slider("Crowd Tolerance (1=Quiet, 10=Lively)", 1, 10, int(st.session_state.crowd_tolerance))
        st.session_state.crowd_tolerance = crowd_tol

    pool = _filter_destinations(destinations, scope_choice, region_choice, categories, search_q)
    if not pool:
        st.warning("No destinations match those filters. Try widening your category or search keyword.")
        return

    engine = ConfidenceEngine()
    user_prefs = {
        "budget_min": budget_range[0],
        "budget_max": budget_range[1],
        "trip_days": trip_days,
        "travel_month": travel_month,
        "weather_priority": st.session_state.weather_priority,
        "crowd_tolerance": crowd_tol,
        "travel_dna": st.session_state.travel_dna,
        "categories": categories,
    }
    ranked = engine.calculate_recommendations(pool, user_prefs)

    st.success(f"Found **{len(ranked)}** matching destinations • Showing top **12** ranked by Weighted Geometric Mean Confidence.")

    explainer = GeminiExplainer()
    user_profile = {"personality_type": st.session_state.personality_type, "dimensions": st.session_state.travel_dna}

    for dest in ranked[:12]:
        scope_badge = (
            '<span class="scope-pill-india">🇮🇳 INDIA</span>'
            if dest["scope"] == "India"
            else '<span class="scope-pill-intl">🌍 INTERNATIONAL</span>'
        )
        attractions_str = " • ".join(dest.get("attractions", [])[:4])
        st.markdown(
            f"""
            <div class="voyage-card">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                    <div class="voyage-card-title">{dest['name']} <span style="opacity:0.7;font-weight:500;">({dest['state_region']}, {dest['country']})</span></div>
                    <div>
                        {scope_badge}
                        <span class="score-pill">Confidence: {dest['confidence_score']}%</span>
                    </div>
                </div>
                <div class="voyage-card-meta">
                    🏷️ {dest['category']} • 🗓️ Best: {dest['best_season']} • 🚆 Hub: {dest['nearest_hub']} •
                    💰 ~₹{dest['estimated_trip_inr']:,} ({trip_days} days | ₹{dest['daily_budget_inr']:,}/day / ${dest['daily_budget_usd']}/day)
                </div>
                <p class="voyage-card-desc">{dest['description']}<br><strong>Top Attractions:</strong> {attractions_str}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        a1, a2, a3 = st.columns([1.2, 1.2, 1.6])
        with a1:
            if st.button("📋 View Itinerary & Budget", key=f"itin_{dest['id']}", use_container_width=True):
                st.session_state.active_dest_id = dest["id"]
                go_to("Compare")
        with a2:
            in_cmp = dest["id"] in st.session_state.compare_ids
            lbl = "✓ Added to Compare" if in_cmp else "⚖️ Add to Compare"
            if st.button(lbl, key=f"cmp_{dest['id']}", use_container_width=True):
                if in_cmp:
                    st.session_state.compare_ids.remove(dest["id"])
                elif len(st.session_state.compare_ids) < 4:
                    st.session_state.compare_ids.append(dest["id"])
                else:
                    st.warning("Compare supports up to 4 destinations at once.")
                st.rerun()
        with a3:
            with st.expander("🤖 AI Why This Trip & Regret Preview"):
                exp = explainer.generate_trip_explanation(dest, user_profile, user_prefs)
                st.markdown(f'<div class="ai-box-why"><strong>✅ Why This Trip?</strong><br>{exp["justification"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="ai-box-regret"><strong>⚠️ Regret Preview</strong><br>{exp["regret_preview"]}</div>', unsafe_allow_html=True)


def map_page(destinations: List[Dict[str, Any]]) -> None:
    """Interactive India & World Scatter Map using Plotly."""
    st.markdown("## 🗺️ Interactive India & Global Destination Map")

    m1, m2, m3 = st.columns(3)
    with m1:
        map_scope = st.radio("Map View", ["India Focus", "World View"], horizontal=True)
    with m2:
        map_cat = st.selectbox("Filter Category", ["All"] + DESTINATION_CATEGORIES)
    with m3:
        max_daily = st.slider("Max Daily Budget (₹)", 1500, 25000, 15000, 500)

    pts = destinations
    if map_scope == "India Focus":
        pts = [d for d in pts if d["scope"] == "India"]
    if map_cat != "All":
        pts = [d for d in pts if d["category"] == map_cat]
    pts = [d for d in pts if d["daily_budget_inr"] <= max_daily]

    if not pts:
        st.info("No destinations match the current map filters.")
        return

    df = pd.DataFrame(pts)
    fig = px.scatter_geo(
        df,
        lat="lat",
        lon="lon",
        hover_name="name",
        color="category",
        size="weather_score",
        size_max=14,
        hover_data={
            "state_region": True,
            "country": True,
            "daily_budget_inr": ":,.0f",
            "best_season": True,
            "lat": False,
            "lon": False,
            "weather_score": False,
        },
        title=f"Showing {len(df)} Curated Destinations ({map_scope})",
    )
    if map_scope == "India Focus":
        fig.update_geos(
            scope="asia",
            center=dict(lat=22.5, lon=80.0),
            projection_scale=4.2,
            showland=True,
            landcolor="rgba(128,128,128,0.12)",
            showcountries=True,
            countrycolor="rgba(128,128,128,0.35)",
            bgcolor="rgba(0,0,0,0)",
        )
    else:
        fig.update_geos(
            projection_type="natural earth",
            showland=True,
            landcolor="rgba(128,128,128,0.12)",
            showcountries=True,
            countrycolor="rgba(128,128,128,0.35)",
            bgcolor="rgba(0,0,0,0)",
        )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=600,
        margin=dict(l=0, r=0, t=48, b=0),
    )
    st.plotly_chart(fig, use_container_width=True)


def compare_and_itinerary_page(destinations: List[Dict[str, Any]]) -> None:
    """Side-by-Side Comparison Radar + Cost Estimator & Day-by-Day Itinerary."""
    st.markdown("## ⚖️ Side-by-Side Comparison & Day-by-Day Itinerary")

    by_id = {d["id"]: d for d in destinations}
    all_names = {f"{d['name']} ({d['state_region']}, {d['country']})": d["id"] for d in destinations}
    label_list = list(all_names.keys())

    # 1. Side-by-Side Comparison
    st.markdown("### 📡 Compare Destinations (7-D DNA Radar)")
    default_labels = [lbl for lbl, did in all_names.items() if did in st.session_state.compare_ids]
    if not default_labels:
        default_labels = label_list[:3]

    chosen_labels = st.multiselect(
        "Select 2 to 4 destinations to compare side-by-side",
        label_list,
        default=default_labels[:4],
        max_selections=4,
    )
    chosen_dests = [by_id[all_names[lbl]] for lbl in chosen_labels if lbl in all_names]

    if chosen_dests:
        c_left, c_right = st.columns([1.15, 1])
        with c_left:
            series = [{"name": d["name"], "dna": d["dna_affinity"]} for d in chosen_dests]
            st.plotly_chart(_plot_dna_radar(series, title="7-D Destination Comparison"), use_container_width=True)
        with c_right:
            rows = [
                {
                    "Destination": d["name"],
                    "Scope": d["scope"],
                    "Category": d["category"],
                    "Daily (₹)": f"₹{d['daily_budget_inr']:,}",
                    "Daily ($)": f"${d['daily_budget_usd']}",
                    "Ideal Days": d["ideal_duration"],
                    "Best Season": d["best_season"],
                }
                for d in chosen_dests
            ]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### 🗓️ Trip Cost Estimator & Day-by-Day Itinerary")

    active_default_idx = 0
    if st.session_state.active_dest_id and st.session_state.active_dest_id in by_id:
        active_d = by_id[st.session_state.active_dest_id]
        active_lbl = f"{active_d['name']} ({active_d['state_region']}, {active_d['country']})"
        if active_lbl in label_list:
            active_default_idx = label_list.index(active_lbl)

    ic1, ic2 = st.columns([2, 1])
    with ic1:
        selected_lbl = st.selectbox("Choose Destination for Itinerary", label_list, index=active_default_idx)
    with ic2:
        days = st.slider("Itinerary Days", 1, 10, int(st.session_state.trip_days), key="itin_days_slider")

    target_dest = by_id[all_names[selected_lbl]]
    plan = generate_itinerary_and_budget(target_dest, trip_days=days)

    k1, k2, k3 = st.columns(3)
    k1.metric("Estimated Total (INR)", f"₹{plan['total_inr']:,}", f"₹{target_dest['daily_budget_inr']:,}/day")
    k2.metric("Estimated Total (USD)", f"${plan['total_usd']:,.0f}", f"${target_dest['daily_budget_usd']}/day")
    k3.metric("Nearest Transit Hub", target_dest["nearest_hub"], target_dest["best_season"])

    p_left, p_right = st.columns([1, 1.3])
    with p_left:
        bd = plan["breakdown_inr"]
        pie = px.pie(
            names=list(bd.keys()),
            values=list(bd.values()),
            title=f"{days}-Day Cost Breakdown (INR)",
            hole=0.45,
        )
        pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=340)
        st.plotly_chart(pie, use_container_width=True)

    with p_right:
        st.markdown(f"#### 📍 {days}-Day Suggested Itinerary for {target_dest['name']}")
        for item in plan["itinerary"]:
            st.markdown(
                f'<div class="voyage-card" style="padding:14px 16px;margin-bottom:10px;"><strong>{item["day"]}</strong><br><span style="opacity:0.88;">{item["plan"]}</span></div>',
                unsafe_allow_html=True,
            )


def main() -> None:
    init_state()
    destinations = get_all_destinations()
    render_top_navbar()

    page = st.session_state.page
    if page == "Home":
        landing_page(destinations)
    elif page == "DNA":
        dna_quiz_page()
    elif page == "Recommender":
        recommender_page(destinations)
    elif page == "Map":
        map_page(destinations)
    elif page == "Compare":
        compare_and_itinerary_page(destinations)
    else:
        landing_page(destinations)

    st.markdown(
        '<div class="voyage-footer">VoyageAI v2.0 • Confidence-First AI Travel Decision Engine • Developed by Nishant Raj</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
