import folium
import geopandas as gpd
import pandas as pd
import json
import os
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MapVisualizerAgent:
    def __init__(self):
        self.COLORS = {
            "HIGH": "#FF3333",
            "MEDIUM": "#FFA500",
            "LOW": "#33CC33",     
            "DEFAULT": "#808080"  
        }

    def generate_map(self, ward_details: list, geojson_path: str, output_file: str = "risk_map.html"):
        """
        Merges analysis data with GeoJSON and creates an interactive map.
        """
        print(f"\n🗺️  [Agent 4] Generating map from {len(ward_details)} analysis records...")

        df_analysis = pd.DataFrame(ward_details)
        
        if not os.path.exists(geojson_path):
            logger.error(f"GeoJSON file not found: {geojson_path}")
            return
        
        try:
            gdf = gpd.read_file(geojson_path)
            print(f"📍 Loaded GeoJSON with {len(gdf)} features.")
        except Exception as e:
            logger.error(f"Error reading GeoJSON: {e}")
            return
        
        gdf['join_key'] = gdf['ward_name'].astype(str).str.lower().str.strip()
        df_analysis['join_key'] = df_analysis['Ward_Name'].astype(str).str.lower().str.strip()
        
        merged_gdf = gdf.merge(df_analysis, on='join_key', how='left')

        merged_gdf['RISK_CATEGORY'] = merged_gdf['RISK_CATEGORY'].fillna('DEFAULT')
        merged_gdf['VULN_INDEX'] = merged_gdf['VULN_INDEX'].fillna(0)

        # 4. Initialize Map
        center_lat = merged_gdf.geometry.centroid.y.mean()
        center_lon = merged_gdf.geometry.centroid.x.mean()
        
        m = folium.Map(location=[center_lat, center_lon], zoom_start=11, tiles="CartoDB positron")

        def style_function(feature):
            risk = feature['properties'].get('RISK_CATEGORY', 'DEFAULT')
            return {
                'fillColor': self.COLORS.get(risk, self.COLORS['DEFAULT']),
                'color': 'black',
                'weight': 1,
                'fillOpacity': 0.6
            }

        folium.GeoJson(
            merged_gdf,
            name="Vulnerability Risk",
            style_function=style_function,
            tooltip=folium.GeoJsonTooltip(
                fields=['ward_name', 'RISK_CATEGORY', 'VULN_INDEX'],
                aliases=['Ward:', 'Risk Level:', 'Score:'],
                localize=True
            )
        ).add_to(m)

        legend_html = '''
             <div style="position: fixed; 
             bottom: 50px; left: 50px; width: 150px; height: 130px; 
             border:2px solid grey; z-index:9999; font-size:14px;
             background-color:white; opacity: 0.9; padding: 10px;">
             <b>Risk Legend</b><br>
             <i style="background:#FF3333;width:10px;height:10px;display:inline-block;margin-right:5px;"></i> High Risk<br>
             <i style="background:#FFA500;width:10px;height:10px;display:inline-block;margin-right:5px;"></i> Medium Risk<br>
             <i style="background:#33CC33;width:10px;height:10px;display:inline-block;margin-right:5px;"></i> Low Risk<br>
             <i style="background:#808080;width:10px;height:10px;display:inline-block;margin-right:5px;"></i> No Data
             </div>
             '''
        m.get_root().html.add_child(folium.Element(legend_html))

        m.save(output_file)
        print(f"✅ Map saved successfully to: {output_file}")
        print(f"👉 Open '{output_file}' in your browser to view the interactive map.")

# ==========================================
# EXECUTION (Simulated)
# ==========================================
if __name__ == "__main__":
    
    sample_analysis_data = [{'Ward_Name': 'A', 'VULN_INDEX': 0.49738806920671097, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'B', 'VULN_INDEX': 0.41770898755423524, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'C', 'VULN_INDEX': 0.44065071516724924, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'D', 'VULN_INDEX': 0.29609262393551583, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'E', 'VULN_INDEX': 0.3583484672849334, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'F/S', 'VULN_INDEX': 0.566070243835507, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'G/S', 'VULN_INDEX': 0.4913739598997317, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'F/N', 'VULN_INDEX': 0.725452939875002, 'RISK_CATEGORY': 'HIGH'}, {'Ward_Name': 'G/N', 'VULN_INDEX': 0.2027257769663868, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'N', 'VULN_INDEX': 0.3962408694239341, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'R/C', 'VULN_INDEX': 0.5817317398080616, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'S', 'VULN_INDEX': 0.5131066744300488, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'T', 'VULN_INDEX': 0.4402143314969257, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'K/W', 'VULN_INDEX': 0.1411834604934087, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'R/N', 'VULN_INDEX': 0.5425393431743581, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'M/E', 'VULN_INDEX': 0.719212517067866, 'RISK_CATEGORY': 'HIGH'}, {'Ward_Name': 'M/W', 'VULN_INDEX': 0.22860940307480287, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'H/E', 'VULN_INDEX': 0.5088060018407355, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'K/E', 'VULN_INDEX': 0.4174447007579537, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'P/S', 'VULN_INDEX': 0.6739239799943201, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'P/N', 'VULN_INDEX': 0.6687261201170632, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'R/S', 'VULN_INDEX': 0.5456952276201835, 'RISK_CATEGORY': 'MEDIUM'}, {'Ward_Name': 'H/W', 'VULN_INDEX': 0.3844935399893602, 'RISK_CATEGORY': 'LOW'}, {'Ward_Name': 'L', 'VULN_INDEX': 0.590042647756416, 'RISK_CATEGORY': 'MEDIUM'}]

    # 2. Your GeoJSON Path
    geojson_file = "geo_census_data/mumbai_wards_standardized.geojson" 
    
    # 3. Run Visualizer
    viz_agent = MapVisualizerAgent()
    viz_agent.generate_map(
        ward_details=sample_analysis_data,
        geojson_path=geojson_file,
        output_file="mumbai_risk_map.html"
    )