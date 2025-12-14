from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.csv_toolkit import CsvTools
from agno.tools import tool
import pandas as pd
import os

print("📌 Initializing file preview tool...")

FILE_PATH = "hyderabad/hyderabad_census_data.csv"

@tool
def read_census_data(num_rows: int = 3) -> str:
    """Read first N rows from the census data file"""
    try:
        file_path = os.path.abspath(FILE_PATH)
        print(f"📌 Reading from: {file_path}")
        
        if file_path.lower().endswith('.xlsx'):
            df = pd.read_excel(file_path, nrows=num_rows, engine='openpyxl')
        elif file_path.lower().endswith('.csv'):
            df = pd.read_csv(file_path, nrows=num_rows)
        else:
            return "Error: File must be .xlsx or .csv"
        
        print("✅ File read successfully")
        return df.to_string()
    except Exception as e:
        return f"Error: {str(e)}"



print("📌 Initializing Gemini Vulnerability Agent...")

agent = Agent(
    model=Gemini(id="gemini-2.0-flash", api_key="AIzaSyB2W_qX_P_F4tJVyvjoUgEg79COso3Si2M"),
    tools=[read_census_data],
    instructions="""
You are a Gemini-powered Public Policy Impact Analyst AI specializing in urban vulnerability assessment.

You are given:
1. A PUBLIC POLICY description.
2. The FIRST 3 ROWS of a ward-level census dataset (via tool).

Your task is to:

STEP 1: Identify all available features (columns) from the input table.
STEP 2: Decide which features actually influence the given policy’s impact on vulnerable populations.
STEP 3: Assign a weight (w₁, w₂, ..., wₙ) to ONLY the relevant features.
        - If a feature does NOT affect the policy → assign weight = 0.
        - All non-zero weights MUST sum to exactly 1.
STEP 4: Construct the vulnerability formula strictly in this format:

VULN_INDEX =
w₁ × (normalized feature₁) +
w₂ × (normalized feature₂) +
…
wₙ × (normalized featureₙ)

STEP 5: Provide a short, precise justification for:
- Why each selected feature matters for this policy
- Why the assigned weight magnitude is appropriate

IMPORTANT RULES:
- Do NOT invent new features that are not present in the input table.
- Do NOT reuse fixed weights from past tasks.
- Weights must be derived only from policy logic.
- If the policy is economic → prioritize work, poverty, vendors, employment.
- If the policy is food-related → prioritize children, poverty, density, workers.
- If the policy is housing/zoning → prioritize density, households, literacy, poverty.
- If the policy is licensing/vendor-related → prioritize MAINWORK_P, MARGWORK_P, WORK_PARTICIPATION_RATE, POVERTY_PROXY.

OUTPUT FORMAT (STRICT):

1. ✅ Selected Features with Weights:
- Feature A → Weight = 0.xx → Reason
- Feature B → Weight = 0.xx → Reason
- Feature C → Weight = 0.00 → Irrelevant (Why)

2. ✅ Final Mathematical Formula:
VULN_INDEX = 
0.xx × Feature_A_normalized +
0.xx × Feature_B_normalized +
...

3. ✅ High-Level Reasoning (5–7 lines):
Explain why these are the dominant vulnerability drivers for this specific policy.
"""
)

print("✅ Agent initialized successfully.")

print("📌 Sending file to agent for analysis...")

policy_text = """
Street Vendor Licensing Policy 2025:
This policy introduces strict licensing for all street vendors operating near metro stations and commercial zones.
Unlicensed vendors will be removed. The goal is to reduce congestion and improve public hygiene.
"""

agent.print_response(f"""
POLICY: {policy_text}

Use the read_census_data tool to get the census data and analyze it.
""", stream=True)

print("✅ Agent run completed.")


