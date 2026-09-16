# ✈️ VoyageAI — Discover Travel with Confidence

**A confidence-first travel discovery platform** that uses psychological profiling to eliminate decision anxiety and match you with destinations that truly resonate — before you ever pack a bag.

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](#-license)
[![GitHub stars](https://img.shields.io/github/stars/thenishantraj/voyage-ai?style=social)](https://github.com/thenishantraj/voyage-ai/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/thenishantraj/voyage-ai?style=social)](https://github.com/thenishantraj/voyage-ai/network/members)

---

## 🌟 Overview

VoyageAI eliminates travel decision fatigue by combining **psychological profiling**, an **AI-powered confidence engine**, and an **interactive destination explorer** into one seamless Streamlit experience — wrapped in a modern glassmorphism UI with a full pre-login landing page, login/signup flow, and an authenticated dashboard.

---

## ✨ Features

### 🧬 Psychological Travel DNA Profiling
A 5-minute quiz classifies travelers into one of **seven travel archetypes** — Adventure Seeker, Culture Connoisseur, Luxury Escapist, Nature Immerser, Urban Explorer, Relaxation Chaser, and Social Connector — based on seven core psychological dimensions.

### 🤖 AI-Powered Confidence Engine & Regret Preview
Every destination match ships with a **confidence score** and an honest, LLM-generated **"Regret Preview"**, so travelers know the trade-offs before they commit — not just the highlights.

### 🌍 Interactive Destination Explorer
Filter 25+ curated global destinations by category, budget, and season, with rich cards covering cost, climate, highlights, and DNA affinity.

### 🚪 Pre-Login Landing Page & Auth Flow
- **Public landing page** — hero section, animated stats, "How It Works", feature showcase, a read-only demo preview, testimonials, and a final CTA — all visible before signing in.
- **Login / Sign-up section** — clean glassmorphism auth card with email/password forms and social-login placeholders.
- **Authenticated dashboard** — the full Travel DNA Quiz, Trip Planner, and Destination Explorer unlock only after login, with session-based routing (`st.session_state`) and a logout control.

### 🎨 Glassmorphism Design System
Custom CSS with `backdrop-filter` blur effects, gradient text, smooth hover animations, a responsive layout, and scroll-friendly navigation — no external UI framework required.

---

## 🧠 Tech Stack

| Layer            | Technology                                      |
|-------------------|--------------------------------------------------|
| Frontend/App      | [Streamlit](https://streamlit.io/)               |
| Language          | Python 3.9+                                       |
| Data & Scoring    | pandas, numpy, scikit-learn                       |
| Visualizations    | Plotly (radar charts, gauges)                     |
| AI Explanations   | LLMs (trip justifications & regret previews)      |
| Styling           | Custom CSS (Glassmorphism / Gradient design system) |
| Config            | python-dotenv                                     |

---

## 📂 Project Structure

```
voyage-ai/
├── app.py                     # Main Streamlit app — landing page, auth flow, dashboard
├── styles.css                 # Glassmorphism design system + landing page styles
├── requirements.txt           # Python dependencies
├── src/
│   ├── __init__.py
│   ├── travel_dna.py          # Psychological profiling engine (Travel DNA quiz)
│   ├── recommendation_engine.py  # Confidence scoring & recommendation logic
│   ├── gemini_client.py       # LLM-powered trip justifications & regret previews
│   ├── synthetic_data.py      # 25+ destination dataset
│   └── utils.py                # Shared UI helpers (glass cards, gauges, formatting)
└── README.md
```

> **Note:** `app.py`, `styles.css`, and `requirements.txt` live at the project root; everything else sits inside `src/`, since `app.py` imports via `from src.<module> import ...`.

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/thenishantraj/voyage-ai.git
cd voyage-ai
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your API key
Create a `.streamlit/secrets.toml` file in the project root:
```toml
GEMINI_API_KEY = "your-llm-api-key-here"
```
> If no key is provided, the app automatically falls back to high-quality **mock explanations** — so it works out of the box for demos too.

### 5. Run the app
```bash
streamlit run app.py
```
The app will open at `http://localhost:8501`.

---

## 🖥️ App Flow

1. **Landing Page** — explore features, "How It Works", and a read-only demo preview without signing in.
2. **Login / Sign Up** — create an account or log in via the glassmorphism auth card.
3. **Dashboard** — take the Travel DNA Quiz → get confidence-backed destination matches → explore all destinations.

---

## 🗺️ Roadmap

- [ ] Real authentication backend (currently demo/mock auth for UI flow)
- [ ] Persistent user profiles & saved trips
- [ ] Social login integration (Google / Apple)
- [ ] More destinations & richer filtering
- [ ] Trip booking integrations

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!
Feel free to check the [issues page](https://github.com/thenishantraj/voyage-ai/issues) or open a pull request.

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use, modify, and share.

---

## 👨‍💻 Developer

Made with ❤️ and 🤖 by **Nishant Raj**

*"Optimize Your Life, Amplify Your Potential"*

[![GitHub stars](https://img.shields.io/github/stars/thenishantraj/voyage-ai?style=social)](https://github.com/thenishantraj/voyage-ai/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/thenishantraj/voyage-ai?style=social)](https://github.com/thenishantraj/voyage-ai/network/members)

🔗 [GitHub](https://github.com/thenishantraj) • 📦 [Repository](https://github.com/thenishantraj/voyage-ai)
