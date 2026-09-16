"""
VoyageAI - Main Application
A confidence-first travel discovery platform
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.travel_dna import TravelDNAProfiler, TRAVEL_PERSONALITIES
from src.recommendation_engine import ConfidenceEngine
from src.gemini_client import GeminiExplainer
from src.synthetic_data import generate_destinations, DESTINATION_CATEGORIES
from src.utils import load_css, display_glass_card, format_currency

# Page configuration
st.set_page_config(
    page_title="VoyageAI | Discover with Confidence",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load custom CSS
load_css()


# ---------------------------------------------------------------------------
# Small helpers for reading/writing URL query params across Streamlit versions
# ---------------------------------------------------------------------------
def _get_query_params() -> dict:
    """Read query params in a way that works on old & new Streamlit APIs"""
    try:
        return dict(st.query_params)
    except Exception:
        try:
            raw = st.experimental_get_query_params()
            return {k: (v[0] if isinstance(v, list) and v else v) for k, v in raw.items()}
        except Exception:
            return {}


def _clear_query_params():
    """Clear query params in a way that works on old & new Streamlit APIs"""
    try:
        st.query_params.clear()
    except Exception:
        try:
            st.experimental_set_query_params()
        except Exception:
            pass


class VoyageAIApp:
    def __init__(self):
        """Initialize the VoyageAI application"""
        self.dna_profiler = TravelDNAProfiler()
        self.confidence_engine = ConfidenceEngine()
        self.gemini_explainer = GeminiExplainer()
        self.destinations = generate_destinations()
        self.user_profile = None
        self.recommendations = None

        # ---- Core quiz / planner session state (unchanged) ----
        if 'quiz_completed' not in st.session_state:
            st.session_state.quiz_completed = False
        if 'user_responses' not in st.session_state:
            st.session_state.user_responses = {}
        if 'current_step' not in st.session_state:
            st.session_state.current_step = 0

        # ---- Auth / navigation session state ----
        if 'is_authenticated' not in st.session_state:
            st.session_state.is_authenticated = False
        if 'current_page' not in st.session_state:
            st.session_state.current_page = 'landing'  # 'landing' | 'login' | 'dashboard'
        if 'auth_mode' not in st.session_state:
            st.session_state.auth_mode = 'login'  # 'login' | 'signup'

        # Pick up navigation requests that arrive as URL query params, e.g.
        # an <a href="?auth=login"> click from the landing page markdown.
        params = _get_query_params()
        if params.get('auth') == 'login' and not st.session_state.is_authenticated:
            st.session_state.current_page = 'login'
            st.session_state.auth_mode = 'login'
            _clear_query_params()
        elif params.get('auth') == 'signup' and not st.session_state.is_authenticated:
            st.session_state.current_page = 'login'
            st.session_state.auth_mode = 'signup'
            _clear_query_params()

        if st.session_state.is_authenticated:
            st.session_state.current_page = 'dashboard'

    # =========================================================================
    # NAVBAR (shared across landing + login states)
    # =========================================================================
    def render_navbar(self):
        """Render the top navigation bar for logged-out states"""
        st.markdown("""
        <div class="vy-navbar">
            <div class="vy-navbar-brand">✈️ Voyage<span class="gradient-text">AI</span></div>
            <div class="vy-navbar-links">
                <a href="#features" class="vy-nav-link">Explore Features</a>
                <a href="#why-voyageai" class="vy-nav-link">Why VoyageAI</a>
                <a href="#testimonials" class="vy-nav-link">Testimonials</a>
                <a href="?auth=login" target="_self" class="vy-nav-cta">Login / Get Started</a>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # =========================================================================
    # LANDING PAGE (State 1: Public / Unauthenticated)
    # =========================================================================
    def render_landing_page(self):
        """Render the full pre-login marketing / preview landing page"""
        self.render_navbar()
        self._render_landing_hero()
        self._render_how_it_works()
        self._render_feature_showcase()
        self._render_demo_preview()
        self._render_testimonials()
        self._render_final_cta()
        self._render_landing_footer()

    def _render_landing_hero(self):
        st.markdown("""
        <div class="hero-container vy-fade-in">
            <div class="hero-content">
                <div class="vy-hero-badge">🚀 Confidence-First Travel Discovery</div>
                <h1 class="hero-title">Discover Your Next Journey with <span class="gradient-text">Confidence</span></h1>
                <p class="hero-subtitle">VoyageAI uses psychological profiling to eliminate decision anxiety and match you with destinations that truly resonate — before you ever pack a bag.</p>
                <div class="vy-hero-cta-group">
                    <a href="#features" class="vy-btn vy-btn-secondary">Explore Features</a>
                    <a href="?auth=signup" target="_self" class="vy-btn vy-btn-primary">Get Started — It's Free</a>
                </div>
                <div class="hero-stats">
                    <div class="stat">
                        <span class="stat-number">98.7%</span>
                        <span class="stat-label">Confidence Score Accuracy</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">25+</span>
                        <span class="stat-label">Global Destinations</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">5-Min</span>
                        <span class="stat-label">Travel DNA Quiz</span>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    def _render_how_it_works(self):
        st.markdown('<div id="why-voyageai"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-header vy-fade-in">✨ How It Works</div>', unsafe_allow_html=True)

        steps = [
            ("1", "🧬", "Take the 5-Min Quiz", "Answer a short psychological assessment that maps your travel personality across seven core dimensions."),
            ("2", "🎯", "Get Your Confidence Match", "Our AI-powered engine scores every destination against your Travel DNA — no more decision fatigue."),
            ("3", "🗺️", "Explore & Plan Without Regret", "Preview honest trade-offs with our Regret Preview before you book, so every trip fits who you are."),
        ]

        cols = st.columns(3)
        for col, (num, icon, title, desc) in zip(cols, steps):
            with col:
                st.markdown(f"""
                <div class="glass-card vy-step-card vy-fade-in">
                    <div class="vy-step-number">{num}</div>
                    <div class="vy-step-icon">{icon}</div>
                    <div class="card-title">{title}</div>
                    <div class="vy-step-desc">{desc}</div>
                </div>
                """, unsafe_allow_html=True)

    def _render_feature_showcase(self):
        st.markdown('<div id="features"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-header vy-fade-in">🌟 Everything You Need to Travel With Confidence</div>', unsafe_allow_html=True)

        features = [
            ("🧬", "Psychological Travel DNA Profiling",
             "A 5-minute quiz classifies you into one of seven travel archetypes — from Adventure Seeker to Relaxation Chaser — using real psychological dimensions."),
            ("🤖", "AI-Powered Confidence Engine & Regret Preview",
             "Every recommendation ships with a confidence score and an honest 'Regret Preview' generated by Gemini, so you know the trade-offs before you commit."),
            ("🌍", "Interactive Destination Explorer",
             "Filter 25+ curated global destinations by category, budget, and season, with rich cards covering cost, climate, and highlights."),
        ]

        cols = st.columns(3)
        for col, (icon, title, desc) in zip(cols, features):
            with col:
                st.markdown(f"""
                <div class="glass-card vy-feature-card vy-fade-in">
                    <div class="vy-feature-icon">{icon}</div>
                    <div class="card-title">{title}</div>
                    <div class="vy-step-desc">{desc}</div>
                    <a href="?auth=login" target="_self" class="vy-feature-link">Try it now →</a>
                </div>
                """, unsafe_allow_html=True)

    def _render_demo_preview(self):
        """Read-only preview of the quiz result + destination cards for guests"""
        st.markdown('<div class="section-header vy-fade-in">👀 See It In Action</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="hero-subtitle" style="margin-bottom:2rem;">A sneak peek at what unlocks the moment you sign in — this is sample data, not your results.</p>',
            unsafe_allow_html=True
        )

        col1, col2 = st.columns([1, 1.3])

        with col1:
            st.markdown("""
            <div class="glass-card vy-demo-card vy-fade-in">
                <span class="vy-demo-badge">SAMPLE RESULT</span>
                <div class="card-title">✨ Your Travel DNA: Adventure Seeker</div>
                <div class="vy-step-desc">
                    <strong>Primary Traits</strong>: Thrill-seeking, Spontaneous, Risk-tolerant<br><br>
                    <strong>Travel Style</strong>: Active exploration, off-the-beaten-path, physical challenges<br><br>
                    <strong>DNA Match Score</strong>: 94.2%
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            sample_dests = self.destinations[:3]
            dcols = st.columns(3)
            for dcol, dest in zip(dcols, sample_dests):
                with dcol:
                    st.markdown(f"""
                    <div class="glass-card vy-demo-card vy-fade-in" style="height: 220px;">
                        <span class="vy-demo-badge">PREVIEW</span>
                        <div class="card-title">{dest['name']}</div>
                        <div class="vy-step-desc">
                            {dest['country']} • {dest['category']}<br><br>
                            Avg cost: ${dest['average_cost']}<br>
                            Best season: {dest['best_season']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("""
        <div style="text-align:center; margin-top: 1.5rem;">
            <a href="?auth=signup" target="_self" class="vy-btn vy-btn-primary">Unlock My Real Results</a>
        </div>
        """, unsafe_allow_html=True)

    def _render_testimonials(self):
        st.markdown('<div id="testimonials"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-header vy-fade-in">💬 Loved By Confident Travelers</div>', unsafe_allow_html=True)

        testimonials = [
            ("🧗", "Priya S.", "Adventure Seeker", "The Regret Preview alone saved me from booking a luxury resort I would've hated. Spot on."),
            ("🎨", "Marco D.", "Culture Connoisseur", "Five minutes of quiz questions and it nailed my travel personality better than years of trial and error."),
            ("🏖️", "Aisha K.", "Relaxation Chaser", "I finally trust my travel choices. The confidence score isn't just a gimmick — it's genuinely accurate."),
        ]

        cols = st.columns(3)
        for col, (avatar, name, tag, quote) in zip(cols, testimonials):
            with col:
                st.markdown(f"""
                <div class="glass-card vy-testimonial-card vy-fade-in">
                    <div class="vy-testimonial-avatar">{avatar}</div>
                    <div class="vy-step-desc" style="font-style: italic;">"{quote}"</div>
                    <div class="vy-testimonial-name">{name}</div>
                    <div class="vy-testimonial-tag">{tag}</div>
                </div>
                """, unsafe_allow_html=True)

    def _render_final_cta(self):
        st.markdown("""
        <div class="glass-card vy-final-cta vy-fade-in">
            <div class="section-header" style="border:none; padding-left:0;">Ready to travel without second-guessing yourself?</div>
            <p class="hero-subtitle">Join VoyageAI and get your Travel DNA, confidence-backed matches, and a personalized planner — free to start.</p>
            <a href="?auth=signup" target="_self" class="vy-btn vy-btn-primary">Get Started / Login</a>
        </div>
        """, unsafe_allow_html=True)

    def _render_landing_footer(self):
        st.markdown("---")
        st.markdown("""
        <div class="footer">
            <p>VoyageAI | Confidence-First Travel Discovery • Built for VOYAGEHACK 3.0</p>
            <p class="footer-note">Using psychological profiling to eliminate decision anxiety since 2024</p>
        </div>
        """, unsafe_allow_html=True)

    # =========================================================================
    # LOGIN / REGISTRATION (State 2)
    # =========================================================================
    def render_login_section(self):
        """Render the login / registration section"""
        self.render_navbar()

        st.markdown('<div class="vy-auth-wrap vy-fade-in">', unsafe_allow_html=True)
        _, center, _ = st.columns([1, 1.1, 1])

        with center:
            st.markdown('<div class="glass-card vy-auth-card">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title" style="justify-content:center; font-size:1.5rem;">✈️ Welcome to VoyageAI</div>',
                unsafe_allow_html=True
            )

            default_tab = 0 if st.session_state.auth_mode == 'login' else 1
            tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

            with tab_login:
                with st.form("login_form"):
                    st.text_input("Email", placeholder="you@example.com", key="login_email")
                    st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
                    submitted = st.form_submit_button("Log In", type="primary", use_container_width=True)
                    if submitted:
                        # NOTE: demo-only mock authentication — no real backend/user store yet.
                        st.session_state.is_authenticated = True
                        st.session_state.current_page = 'dashboard'
                        st.rerun()

                st.markdown('<div class="vy-auth-divider">or continue with</div>', unsafe_allow_html=True)
                soc1, soc2 = st.columns(2)
                with soc1:
                    st.button("🔵 Google", use_container_width=True, key="google_login", disabled=True,
                               help="Social login coming soon")
                with soc2:
                    st.button("⬛ Apple", use_container_width=True, key="apple_login", disabled=True,
                               help="Social login coming soon")

            with tab_signup:
                with st.form("signup_form"):
                    st.text_input("Full Name", placeholder="Jane Traveler", key="signup_name")
                    st.text_input("Email", placeholder="you@example.com", key="signup_email")
                    st.text_input("Password", type="password", placeholder="••••••••", key="signup_password")
                    submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
                    if submitted:
                        # NOTE: demo-only mock registration — no real backend/user store yet.
                        st.session_state.is_authenticated = True
                        st.session_state.current_page = 'dashboard'
                        st.rerun()

                st.markdown('<div class="vy-auth-divider">or continue with</div>', unsafe_allow_html=True)
                soc1, soc2 = st.columns(2)
                with soc1:
                    st.button("🔵 Google", use_container_width=True, key="google_signup", disabled=True,
                               help="Social login coming soon")
                with soc2:
                    st.button("⬛ Apple", use_container_width=True, key="apple_signup", disabled=True,
                               help="Social login coming soon")

            st.markdown('</div>', unsafe_allow_html=True)

            back_col1, back_col2, back_col3 = st.columns([1, 1, 1])
            with back_col2:
                if st.button("← Back to Home", use_container_width=True, key="back_to_landing"):
                    st.session_state.current_page = 'landing'
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # =========================================================================
    # AUTHENTICATED DASHBOARD (State 3: existing app content, unchanged)
    # =========================================================================
    def render_hero_section(self):
        """Render a compact welcome header for authenticated users"""
        st.markdown("""
        <div class="hero-container">
            <div class="hero-content">
                <h1 class="hero-title">Discover Your Next Journey with <span class="gradient-text">Confidence</span></h1>
                <p class="hero-subtitle">VoyageAI uses psychological profiling to eliminate decision anxiety and match you with destinations that truly resonate</p>
                <div class="hero-stats">
                    <div class="stat">
                        <span class="stat-number">98.7%</span>
                        <span class="stat-label">Confidence Score Accuracy</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">25+</span>
                        <span class="stat-label">Global Destinations</span>
                    </div>
                    <div class="stat">
                        <span class="stat-number">5-Min</span>
                        <span class="stat-label">Travel DNA Quiz</span>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    def render_travel_dna_quiz(self):
        """Render the interactive Travel DNA quiz"""
        with st.container():
            st.markdown('<div class="section-header">📊 Discover Your Travel DNA</div>', unsafe_allow_html=True)

            col1, col2 = st.columns([2, 1])

            with col1:
                if not st.session_state.quiz_completed:
                    self._render_quiz_questions()
                else:
                    self._render_dna_results()

            with col2:
                self._render_quiz_progress()

    def _render_quiz_questions(self):
        """Render quiz questions based on current step"""
        questions = self.dna_profiler.get_quiz_questions()

        if st.session_state.current_step < len(questions):
            q = questions[st.session_state.current_step]

            with st.form(f"question_{st.session_state.current_step}"):
                st.markdown(f'<div class="question-text">{q["question"]}</div>', unsafe_allow_html=True)

                # Handle different question types
                if q["type"] == "multiple_choice":
                    selected = st.radio(
                        "Select your preference:",
                        options=q["options"],
                        key=f"q_{st.session_state.current_step}"
                    )
                elif q["type"] == "slider":
                    selected = st.slider(
                        "Rate your preference (1-10):",
                        min_value=1,
                        max_value=10,
                        value=5,
                        key=f"q_{st.session_state.current_step}"
                    )
                elif q["type"] == "selectbox":
                    selected = st.selectbox(
                        "Choose one:",
                        options=q["options"],
                        key=f"q_{st.session_state.current_step}"
                    )

                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    if st.session_state.current_step > 0:
                        if st.form_submit_button("← Previous"):
                            st.session_state.current_step -= 1
                            st.rerun()

                with col3:
                    submit_label = "Next →" if st.session_state.current_step < len(questions) - 1 else "Get Results"
                    if st.form_submit_button(submit_label):
                        st.session_state.user_responses[q["id"]] = selected
                        st.session_state.current_step += 1

                        if st.session_state.current_step == len(questions):
                            st.session_state.quiz_completed = True
                            self.user_profile = self.dna_profiler.analyze_responses(st.session_state.user_responses)
                        st.rerun()

    def _render_dna_results(self):
        """Render Travel DNA analysis results"""
        if not self.user_profile:
            return

        personality = self.user_profile['personality_type']
        personality_info = TRAVEL_PERSONALITIES.get(personality, {})

        display_glass_card(
            title=f"✨ Your Travel DNA: {personality}",
            content=f"""
            **Primary Traits**: {personality_info.get('traits', '')}

            **Travel Style**: {personality_info.get('style', '')}

            **Perfect For**: {personality_info.get('perfect_for', '')}

            **DNA Match Score**: {self.user_profile['match_score']}%
            """
        )

        # Visualize personality dimensions
        dimensions = self.user_profile['dimensions']
        fig = go.Figure(data=go.Scatterpolar(
            r=[dimensions['adventure'], dimensions['comfort'], dimensions['culture'],
               dimensions['luxury'], dimensions['nature']],
            theta=['Adventure', 'Comfort', 'Culture', 'Luxury', 'Nature'],
            fill='toself',
            line_color='#636efa'
        ))

        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )),
            showlegend=False,
            height=300,
            margin=dict(l=20, r=20, t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

    def _render_quiz_progress(self):
        """Render quiz progress indicator"""
        questions = self.dna_profiler.get_quiz_questions()
        progress = (st.session_state.current_step / len(questions)) * 100

        st.markdown("""
        <div class="progress-container">
            <div class="progress-text">Your Journey Profile</div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {}%"></div>
            </div>
            <div class="progress-stats">
                <span>Question {}/{}</span>
                <span>{:.0f}% Complete</span>
            </div>
        </div>
        """.format(progress, st.session_state.current_step + 1, len(questions), progress),
        unsafe_allow_html=True)

        # Display personality insights
        st.markdown('<div class="insights-title">📈 What Your DNA Reveals</div>', unsafe_allow_html=True)
        insights = [
            "Your travel preferences shape unique destination matches",
            "We analyze 5 psychological dimensions for precision",
            "Real-time confidence scoring eliminates decision fatigue",
            "Personalized trade-off analysis prevents travel regret"
        ]

        for insight in insights:
            st.markdown(f'<div class="insight-item">• {insight}</div>', unsafe_allow_html=True)

    def render_trip_planner(self):
        """Render the interactive trip planning section"""
        st.markdown('<div class="section-header">🧭 Plan Your Perfect Trip</div>', unsafe_allow_html=True)

        col1, col2 = st.columns([1, 1])

        with col1:
            with st.container():
                st.markdown('<div class="card-title">📍 Trip Preferences</div>', unsafe_allow_html=True)

                # Travel preferences
                travel_style = st.selectbox(
                    "Travel Style",
                    ["Solo", "Couple", "Family", "Friends", "Business"],
                    help="Who are you traveling with?"
                )

                budget = st.slider(
                    "Budget Range (USD)",
                    min_value=500,
                    max_value=10000,
                    value=(1000, 3000),
                    step=500,
                    format="$%d"
                )

                travel_dates = st.date_input(
                    "Travel Dates",
                    value=(datetime.now(), datetime.now() + timedelta(days=7)),
                    min_value=datetime.now(),
                    help="Select your travel window"
                )

                duration = st.select_slider(
                    "Trip Duration",
                    options=["3-5 days", "1 week", "2 weeks", "3+ weeks"],
                    value="1 week"
                )

                interests = st.multiselect(
                    "Key Interests",
                    ["Beaches", "Mountains", "Cities", "History", "Food", "Adventure", "Wellness", "Shopping"],
                    default=["Beaches", "Food"]
                )

        with col2:
            with st.container():
                st.markdown('<div class="card-title">⚙️ Confidence Factors</div>', unsafe_allow_html=True)

                # Confidence factors
                weather_priority = st.slider(
                    "Weather Priority",
                    min_value=1,
                    max_value=10,
                    value=8,
                    help="How important is perfect weather?"
                )

                crowd_tolerance = st.slider(
                    "Crowd Tolerance",
                    min_value=1,
                    max_value=10,
                    value=5,
                    help="1 = Prefer solitude, 10 = Enjoy crowds"
                )

                flexibility = st.slider(
                    "Schedule Flexibility",
                    min_value=1,
                    max_value=10,
                    value=7,
                    help="1 = Fixed plans, 10 = Spontaneous"
                )

                # Generate recommendations
                if st.button("🎯 Find My Confident Matches", type="primary", use_container_width=True):
                    with st.spinner("Analyzing 25+ destinations with confidence scoring..."):
                        # Prepare user preferences
                        user_prefs = {
                            "travel_style": travel_style,
                            "budget_min": budget[0],
                            "budget_max": budget[1],
                            "travel_dates": travel_dates,
                            "duration": duration,
                            "interests": interests,
                            "weather_priority": weather_priority,
                            "crowd_tolerance": crowd_tolerance,
                            "flexibility": flexibility,
                            "travel_dna": self.user_profile if self.user_profile else None
                        }

                        # Get recommendations
                        self.recommendations = self.confidence_engine.calculate_recommendations(
                            self.destinations, user_prefs
                        )

                        st.success(f"Found {len(self.recommendations)} confident matches!")
                        st.session_state.show_recommendations = True

    def render_recommendations(self):
        """Render destination recommendations with confidence scores"""
        if not hasattr(st.session_state, 'show_recommendations') or not st.session_state.show_recommendations:
            return

        st.markdown('<div class="section-header">🎯 Your Confidence-Backed Matches</div>', unsafe_allow_html=True)

        # Sort by confidence score
        sorted_recs = sorted(self.recommendations, key=lambda x: x['confidence_score'], reverse=True)

        for i, rec in enumerate(sorted_recs[:5]):  # Show top 5
            with st.container():
                col1, col2 = st.columns([2, 1])

                with col1:
                    # Confidence score indicator
                    confidence_color = "#10b981" if rec['confidence_score'] >= 80 else (
                        "#f59e0b" if rec['confidence_score'] >= 60 else "#ef4444"
                    )

                    st.markdown(f"""
                    <div class="recommendation-header">
                        <h3>{rec['name']}, {rec['country']}</h3>
                        <div class="confidence-badge" style="border-color: {confidence_color};">
                            <span class="confidence-score">{rec['confidence_score']}%</span>
                            <span class="confidence-label">Confidence</span>
                        </div>
                    </div>
                    <p class="destination-description">{rec['description']}</p>
                    """, unsafe_allow_html=True)

                    # Key metrics
                    cols = st.columns(4)
                    metrics = [
                        ("💰 Budget Fit", f"${rec['budget_score']}/10", "#8b5cf6"),
                        ("🌤️ Weather", f"{rec['weather_score']}/10", "#0ea5e9"),
                        ("👥 Crowds", f"{rec['crowd_score']}/10", "#f59e0b"),
                        ("🎭 DNA Match", f"{rec['dna_match']}/10", "#10b981")
                    ]

                    for idx, (label, value, color) in enumerate(metrics):
                        with cols[idx]:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">{label}</div>
                                <div class="metric-value" style="color: {color};">{value}</div>
                            </div>
                            """, unsafe_allow_html=True)

                with col2:
                    # Quick facts
                    display_glass_card(
                        title="📊 Quick Facts",
                        content=f"""
                        **Best Season**: {rec['best_season']}

                        **Avg Cost**: ${rec['average_cost']}

                        **Travel Time**: {rec['travel_time']} hours

                        **Category**: {rec['category']}
                        """,
                        height="200px"
                    )

                    # AI Explanation button
                    if st.button(f"🤖 Why This Trip?", key=f"explain_{i}", use_container_width=True):
                        with st.spinner("Generating personalized explanation..."):
                            explanation = self.gemini_explainer.generate_trip_explanation(
                                destination=rec,
                                user_profile=self.user_profile,
                                preferences=st.session_state.user_responses
                            )

                            with st.expander("AI-Powered Justification", expanded=True):
                                st.markdown(f"""
                                <div class="ai-explanation">
                                    {explanation['justification']}

                                    <div class="regret-preview">
                                        <strong>⚠️ Regret Preview:</strong> {explanation['regret_preview']}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)

                st.markdown("---")

    def render_destination_explorer(self):
        """Render the interactive destination explorer"""
        st.markdown('<div class="section-header">🌍 Destination Explorer</div>', unsafe_allow_html=True)

        # Filter options
        col1, col2, col3 = st.columns(3)

        with col1:
            category_filter = st.multiselect(
                "Categories",
                DESTINATION_CATEGORIES,
                default=DESTINATION_CATEGORIES[:3]
            )

        with col2:
            budget_filter = st.slider(
                "Max Budget (USD)",
                min_value=500,
                max_value=10000,
                value=5000,
                step=500
            )

        with col3:
            season_filter = st.selectbox(
                "Best Season",
                ["All", "Spring", "Summer", "Fall", "Winter"]
            )

        # Filter destinations
        filtered_dests = self.destinations

        if category_filter:
            filtered_dests = [d for d in filtered_dests if d['category'] in category_filter]

        filtered_dests = [d for d in filtered_dests if d['average_cost'] <= budget_filter]

        if season_filter != "All":
            filtered_dests = [d for d in filtered_dests if season_filter in d['best_season']]

        # Display as cards
        cols = st.columns(3)
        for idx, dest in enumerate(filtered_dests[:9]):  # Show first 9
            with cols[idx % 3]:
                display_glass_card(
                    title=f"{dest['name']}, {dest['country']}",
                    content=f"""
                    **Category**: {dest['category']}

                    **Best Time**: {dest['best_season']}

                    **Avg Cost**: ${dest['average_cost']}

                    **Highlights**: {dest['highlights'][0]}
                    """,
                    height="180px"
                )

    def render_dashboard_topbar(self):
        """Small authenticated-state top bar with a logout control"""
        left, right = st.columns([5, 1])
        with left:
            st.markdown(
                '<div style="font-weight:700; font-size:1.1rem; padding-top:0.4rem;">✈️ Voyage<span class="gradient-text">AI</span> Dashboard</div>',
                unsafe_allow_html=True
            )
        with right:
            if st.button("Log Out", use_container_width=True, key="logout_btn"):
                st.session_state.is_authenticated = False
                st.session_state.current_page = 'landing'
                st.session_state.quiz_completed = False
                st.session_state.user_responses = {}
                st.session_state.current_step = 0
                if hasattr(st.session_state, 'show_recommendations'):
                    st.session_state.show_recommendations = False
                st.rerun()

    def render_dashboard(self):
        """Main authenticated application view (State 3)"""
        self.render_dashboard_topbar()

        # Render hero section
        self.render_hero_section()

        # Main content tabs
        tab1, tab2, tab3 = st.tabs(["🧬 Travel DNA Quiz", "🧭 Trip Planner", "🌍 Destination Explorer"])

        with tab1:
            self.render_travel_dna_quiz()

        with tab2:
            self.render_trip_planner()
            if hasattr(st.session_state, 'show_recommendations') and st.session_state.show_recommendations:
                self.render_recommendations()

        with tab3:
            self.render_destination_explorer()

        # Footer
        st.markdown("---")
        st.markdown("""
        <div class="footer">
            <p>VoyageAI | Confidence-First Travel Discovery • Built for VOYAGEHACK 3.0</p>
            <p class="footer-note">Using psychological profiling to eliminate decision anxiety since 2024</p>
        </div>
        """, unsafe_allow_html=True)

    # =========================================================================
    # ROUTER
    # =========================================================================
    def run(self):
        """Main application runner — routes based on auth / page state"""
        if st.session_state.current_page == 'dashboard' and st.session_state.is_authenticated:
            self.render_dashboard()
        elif st.session_state.current_page == 'login':
            self.render_login_section()
        else:
            self.render_landing_page()


def main():
    """Application entry point"""
    try:
        app = VoyageAIApp()
        app.run()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Please refresh the page or try again later.")

if __name__ == "__main__":
    main()
