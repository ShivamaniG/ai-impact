import folium
import geopandas as gpd
import pandas as pd
import json
import os
import logging
import google.generativeai as genai
from typing import Dict, List, Any

from dotenv import load_dotenv
load_dotenv()

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PolicyRecommendationAgent:
    def __init__(self, api_key: str):
        # 1. Configure Gemini
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash-lite")
        
        self.COLORS = {
            "HIGH": "#E74C3C",    # Red
            "MEDIUM": "#F39C12",  # Orange
            "LOW": "#27AE60",     # Green
            "DEFAULT": "#95A5A6"  # Grey
        }

    def _generate_policy_analysis(self, policy_text, city, stats, top_drivers, high_risk_wards):
        """
        Internal method: Uses LLM to generate strategic policy recommendations.
        """
        print("🧠 [Agent 4] Generating strategic policy analysis via LLM...")
        
        prompt = f"""
        You are a Senior Urban Policy Strategist for {city}.
        
        CONTEXT:
        We are analyzing the impact of the following policy:
        "{policy_text}"
        
        RISK ASSESSMENT DATA:
        - High Risk Wards: {stats.get('high_pct', 0)}% of the city (Count: {stats.get('high', 0)})
        - Key Vulnerability Drivers: {', '.join(top_drivers)}
        - Most Affected Areas: {', '.join(high_risk_wards[:5])}...
        
        TASK:
        Provide a structured strategic response in 4 distinct sections. 
        Be specific, actionable, and refer to the data.

        OUTPUT FORMAT:
        
        ### 1. Implementation Pathway
        (How should this be rolled out? e.g., Phased approach starting with Low risk?)
        
        ### 2. Recommended Modifications
        (Specific clauses to add/remove to protect the vulnerable in High Risk zones)
        
        ### 3. Equity Impact Analysis
        (Who bears the burden? Refer to the Key Drivers provided above)
        
        ### 4. Key Monitoring Metrics
        (3 specific quantitative metrics to track success/failure in High Risk wards)
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating analysis: {e}"

    def _create_map(self, ward_details: List[Dict], geojson_path: str, output_file: str):
        """
        Internal method: Generates the HTML map.
        """
        print(f"🗺️  [Agent 4] Generating interactive map at: {output_file}")
        
        # Load Data
        df = pd.DataFrame(ward_details)
        
        if not os.path.exists(geojson_path):
            return f"Error: GeoJSON not found at {geojson_path}"
            
        try:
            gdf = gpd.read_file(geojson_path)
        except Exception as e:
            return f"Error reading GeoJSON: {e}"

        gdf_cols = [c.lower() for c in gdf.columns]
        name_col = 'ward_name' if 'ward_name' in gdf_cols else gdf.columns[0] # Fallback
        
        gdf['join_key'] = gdf[name_col].astype(str).str.lower().str.strip()
        df['join_key'] = df['Ward_Name'].astype(str).str.lower().str.strip()
        
        # Merge
        merged = gdf.merge(df, on='join_key', how='left')
        
        # Fill missing
        merged['RISK_CATEGORY'] = merged['RISK_CATEGORY'].fillna('DEFAULT')
        merged['VULN_INDEX'] = merged['VULN_INDEX'].fillna(0)
        
        # Create Map
        center_lat = merged.geometry.centroid.y.mean()
        center_lon = merged.geometry.centroid.x.mean()
        m = folium.Map(location=[center_lat, center_lon], zoom_start=11, tiles="CartoDB positron")
        
        # Style
        def style_fn(feature):
            risk = feature['properties'].get('RISK_CATEGORY', 'DEFAULT')
            return {
                'fillColor': self.COLORS.get(risk, self.COLORS['DEFAULT']),
                'color': 'black', 'weight': 1, 'fillOpacity': 0.7
            }
            
        # Add Layer
        folium.GeoJson(
            merged,
            name="Vulnerability Map",
            style_function=style_fn,
            tooltip=folium.GeoJsonTooltip(
                fields=[name_col, 'RISK_CATEGORY', 'VULN_INDEX'],
                aliases=['Ward:', 'Risk:', 'Score:'],
                localize=True
            )
        ).add_to(m)
        
        # Add Legend
        legend_html = f'''
             <div style="position: fixed; bottom: 50px; left: 50px; width: 160px; height: 130px; 
             border:2px solid grey; z-index:9999; font-size:14px;
             background-color:white; opacity: 0.9; padding: 10px;">
             <b>Vulnerability Legend</b><br>
             <i style="background:{self.COLORS['HIGH']};width:10px;height:10px;display:inline-block;margin-right:5px;"></i> High Risk<br>
             <i style="background:{self.COLORS['MEDIUM']};width:10px;height:10px;display:inline-block;margin-right:5px;"></i> Medium Risk<br>
             <i style="background:{self.COLORS['LOW']};width:10px;height:10px;display:inline-block;margin-right:5px;"></i> Low Risk<br>
             <i style="background:{self.COLORS['DEFAULT']};width:10px;height:10px;display:inline-block;margin-right:5px;"></i> No Data
             </div>
             '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        m.save(output_file)
        return "Success"

    def execute(self, 
                agent3_output: Dict, 
                policy_text: str, 
                geojson_path: str, 
                map_output_path: str = "policy_risk_map.html"):
        """
        Main execution method.
        """
        print("\n" + "="*60)
        print("🚀 AGENT 4: POLICY RECOMMENDATION & VISUALIZATION")
        print("="*60)

        # Extract Data from Agent 3 Output
        stats = agent3_output.get('stats', {})
        top_drivers = agent3_output.get('top_drivers', [])
        ward_details = agent3_output.get('ward_details', [])
        high_risk_wards = agent3_output['buckets'].get('HIGH_RISK', [])
        city = agent3_output['metadata'].get('city', 'Unknown City')

        # 1. PART A: LLM Policy Reasoning
        analysis_text = self._generate_policy_analysis(
            policy_text, city, stats, top_drivers, high_risk_wards
        )

        # 2. PART B: Visualization
        map_status = self._create_map(ward_details, geojson_path, map_output_path)

        # 3. Construct Final Output
        final_output = {
            "policy_analysis": analysis_text,
            "visualization": {
                "status": map_status,
                "file_path": map_output_path
            }
        }

        self._print_summary(final_output)
        return final_output

    def _print_summary(self, output):
        print("\n📄 POLICY ANALYSIS GENERATED:")
        print("-" * 30)
        print(output['policy_analysis'])
        print("-" * 30)
        
        if output['visualization']['status'] == "Success":
            print(f"\n✅ Interactive Map Generated: {output['visualization']['file_path']}")
        else:
            print(f"\n❌ Map Generation Failed: {output['visualization']['status']}")

# ==========================================
# EXECUTION EXAMPLE
# ==========================================
if __name__ == "__main__":
    MY_API_KEY = os.getenv("GOOGLE_API_KEY")

    if not MY_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in environment")
    
    mock_agent3_output = {
        "metadata": {"city": "Bangalore", "sector": "SOCIAL_WELFARE"},
        "stats": {"high_pct": 15.5, "high": 5, "total": 100},
        "top_drivers": ["POVERTY_PROXY", "MARGWORK_P", "slum_households_pct"],
        "buckets": {"HIGH_RISK": ["Kempegowda Ward", "Chowdeswari Ward"]},
        "ward_details": [
            {'Ward_Name': 'Kempegowda Ward', 'VULN_INDEX': 0.85, 'RISK_CATEGORY': 'HIGH'},
            {'Ward_Name': 'Chowdeswari Ward', 'VULN_INDEX': 0.72, 'RISK_CATEGORY': 'HIGH'},
            {'Ward_Name': 'Hebbal', 'VULN_INDEX': 0.30, 'RISK_CATEGORY': 'LOW'}
        ]
    }

    policy_input = "Strict zoning laws prohibiting street vendors in commercial zones."
    geojson_input = "geo_census_data/bangalore_wards_standardized.geojson"

    # 2. Run Agent
    agent = PolicyRecommendationAgent(api_key=MY_API_KEY)
    
    agent.execute(
        agent3_output=mock_agent3_output,
        policy_text=policy_input,
        geojson_path=geojson_input
    )