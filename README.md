Here is a concise `README.md` for your project.

```markdown
# 🏙️ Urban Policy Impact Analysis System

A Multi-Agent AI system that analyzes public policy documents, correlates them with ward-level census data, and generates geospatial vulnerability risk assessments.

## 📂 Project Structure

```text
test_data/
├── adapters.py                  # Data interface for CSV/GeoJSON
├── agent_policy_analyzer.py     # Agent 1: Extracts rules & sector from Policy PDF/Text
├── agent_vulnerability.py       # Agent 2: Calculates weighted vulnerability scores
├── agent_risk_bucketing.py      # Agent 3: Classifies wards (High/Med/Low) & Generates Summary
├── agent_visualizer.py          # Agent 4: Generates interactive HTML maps & Recommendations but its a script file
├── master_agent.py              # Master Agent Orchestrator to run the full pipeline
├── geo_census_data/             # Ward-level Census CSVs & GeoJSONs (Required)
├── policy_data/                 # Input Policy PDFs
└── visualization_output/        # Output HTML Risk Maps
```

## ⚙️ Setup

1. **Install Dependencies**
   ```bash
   pip install pandas geopandas folium google-generativeai pymupdf
   ```

2. **API Key**
   You need a Google Gemini API Key. Set it in your environment or paste it into `master_agent.py`.

## 🤖 The Agents

| Agent | File | Function |
| :--- | :--- | :--- |
| **Data Layer** | `adapters.py` | Standardized interface to fetch data for supported cities (Mumbai, Bangalore, etc.). |
| **Agent 1** | `agent_policy_analyzer.py` | Reads PDF/Text, determines the **Sector** (e.g., Housing), and extracts policy rules. |
| **Agent 2** | `agent_vulnerability.py` | Uses LLM to determine **Feature Weights** based on policy logic and calculates a raw vulnerability index for every ward. |
| **Agent 3** | `agent_risk_bucketing.py` | Applies thresholds (High > 0.7), calculates statistics, and generates an Executive Risk Summary. |
| **Agent 4** | `master_agent.py` | Merges risk data with GeoJSON geometries to produce an **Interactive HTML Map** and detailed policy recommendations. |

## 🚀 Usage

**To run the full pipeline:**

1. Ensure your city data is in `geo_census_data/`.
2. Place your policy document in `policy_data/` (or use raw text).
3. Run the individual scripts for agents

**Output:**
*   Console logs showing analysis steps.
```