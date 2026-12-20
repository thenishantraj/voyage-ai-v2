<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=28&pause=1000&color=38BDF8&center=true&vCenter=true&width=780&lines=VoyageAI+v2.0+%E2%80%94+AI+Travel+Decision+Engine;468%2B+Curated+India+%26+Global+Destinations;7-D+Travel+DNA+%2B+Weighted+Geometric+Mean+Scoring" alt="VoyageAI v2.0 Typing Banner" />

# ✈️ VoyageAI v2.0

**A Confidence-First AI Travel Decision Engine combining 7-Dimensional Travel DNA Profiling, Weighted Geometric Mean Scoring, Interactive India & World Maps, and Instant INR/USD Itinerary Planning.**

[![Live App](https://img.shields.io/badge/Live%20App-VoyageAI%20v2.0-10B981?style=for-the-badge&logo=streamlit&logoColor=white)](https://voyage-ai-nishant.streamlit.app/)
[![Destinations](https://img.shields.io/badge/Destinations-468%2B%20Curated-38BDF8?style=for-the-badge&logo=googlemaps&logoColor=white)](https://voyage-ai-nishant.streamlit.app/)
[![India Coverage](https://img.shields.io/badge/India%20Coverage-333%2B%20Places-F97316?style=for-the-badge)](https://voyage-ai-nishant.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Gemini AI](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

</div>

---

## 🌟 Vision & Core Capabilities

Most travel apps drown users in generic top-10 lists without explaining *why* a trip fits—or what trade-offs await. **VoyageAI v2.0** transforms trip planning into a transparent, math-backed decision pipeline across **333+ Indian destinations** and **135+ global destinations**:

- **No-Sidebar Web App & Landing Experience:** Clean horizontal top navigation with an instant Landing Page, category spotlights, and adaptive Light & Dark mode contrast.
- **7-Dimensional Travel DNA Profiler:** Evaluates Adventure, Relaxation, Culture, Nature, Food & Nightlife, Budget-Friendliness, and Safety/Family alignment.
- **Weighted Geometric Mean Confidence Engine:** Balances INR budget fit, seasonal weather alignment, crowd tolerance, category match, and cosine Travel DNA similarity.
- **Honest AI Justification & Regret Previews:** Generates personalized *"Why This Trip?"* insights alongside candid *"Regret Previews"* for crowds, weather windows, and logistics.
- **Interactive India & World Map + Itinerary Builder:** Explore destinations geographically on Plotly maps, compare up to 4 places on a 7-D Radar Chart, and inspect Stay/Food/Transport INR & USD breakdowns.

---

## 🧩 Feature Matrix

| Module | What It Delivers | Key Intelligence |
| :--- | :--- | :--- |
| 🏠 **Command Landing** | Instant overview, live dataset stats & 8 travel-style spotlights | One-click category jumps across Hill Stations, Beaches, Heritage, Spiritual & Hidden Gems |
| 🧬 **Travel DNA Profiler** | 7-D slider profiling & live Plotly Radar fingerprint | Classifies traveler archetypes (*Adventure Seeker*, *Culture Connoisseur*, *Nature Immerser*, etc.) |
| 🎯 **Smart Recommender** | `India Only` / `International Only` / `Both` + State, Month & INR filters | Weighted Geometric Mean confidence scores + Gemini `2.5 Flash` explanations |
| 🗺️ **Explore Map** | Interactive India-focus & World Plotly `scatter_geo` visualization | Filter by category and daily INR budget with rich hover telemetry |
| ⚖️ **Compare & Itinerary** | Side-by-side 7-D Radar comparison + Day-by-Day trip planner | 45/25/20/10 Stay-Food-Transport-Activities budget split in INR & USD |

---

## 🔄 Decision Pipeline Architecture

```mermaid
flowchart LR
    U[Traveler Preferences & INR Budget] --> DNA[7-D Travel DNA Profiler]
    DS[(468+ India & Global Dataset)] --> F[Scope, Region, Month & Style Filter]
    DNA --> Engine[Weighted Geometric Mean Engine]
    F --> Engine
    Engine --> Rank[Ranked Confidence Recommendations]
    Rank --> AI[Gemini 2.5 Flash: Why This Trip + Regret Preview]
    Rank --> Map[Interactive India / World Scatter Map]
    Rank --> Cmp[7-D Radar Comparison & Day-by-Day Itinerary]
```

---

## 🛠️ Technology Stack

- **Frontend & Visualizations:** Streamlit (No-Sidebar Adaptive UI), Plotly Express & Graph Objects (Radar, Pie, Geo Maps)
- **Scoring & Data Science:** NumPy, Pandas, Cosine Similarity, Weighted Geometric Mean Algorithm
- **AI Narrative Engine:** Google Generative AI (`gemini-2.5-flash` / `gemini-1.5-flash` with deterministic telemetry fallback)

---

<div align="center">

### 👨‍💻 Developed By **Nishant Raj**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Nishant%20Raj-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/thenishantraj)
[![GitHub](https://img.shields.io/badge/GitHub-thenishantraj-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/thenishantraj)
[![Email](https://img.shields.io/badge/Email-nishantraj6581%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:nishantraj6581@gmail.com)

</div>
