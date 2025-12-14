import logging
import pandas as pd
import numpy as np
import json
import google.generativeai as genai
from typing import Dict, List, Any
import os
from dotenv import load_dotenv
load_dotenv()

from adapters import fetch_sector_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RiskBucketingAgent:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash-lite")
        
        self.HIGH_THRESHOLD = 0.7
        self.LOW_THRESHOLD = 0.4

    def _normalize_series(self, series: pd.Series) -> pd.Series:
        """Min-Max normalization to 0-1 range."""
        if series.max() == series.min():
            return pd.Series(0, index=series.index)
        return (series - series.min()) / (series.max() - series.min())

    def _generate_narrative(self, city, sector, stats, top_drivers, worst_wards):
        """Uses LLM to write a concise risk summary."""
        prompt = f"""
        You are a Senior Urban Policy Analyst. 
        Write a SHORT, professional Executive Summary (4-6 lines) for a risk assessment report.

        DATA CONTEXT:
        - City: {city}
        - Policy Sector: {sector}
        - Total Wards Analyzed: {stats['total']}
        
        RISK DISTRIBUTION:
        - 🔴 High Risk: {stats['high_pct']}% of city ({stats['high']} wards)
        - 🟡 Medium Risk: {stats['med_pct']}% of city ({stats['med']} wards)
        - 🟢 Low Risk: {stats['low_pct']}% of city ({stats['low']} wards)

        KEY DRIVERS (Features with highest weights):
        {', '.join(top_drivers)}

        MOST VULNERABLE LOCATIONS:
        {', '.join(worst_wards)}

        YOUR TASK:
        Explain the overall risk landscape. Mention the percentage of the city at high risk. 
        Identify the key drivers as the primary cause. 
        Conclude with a brief recommendation on where to focus resources.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            return f"Error generating narrative: {e}"

    def execute(self, city: str, sector: str, weights: Dict[str, float]):
            """
            Calculates scores, buckets wards, generates summary, and prepares data for mapping.
            """
            
            print(f"\n📥 Risk Assessment Engine Loading data for {city} ({sector})...")
            try:
                gdf, df = fetch_sector_data(city, sector)
            except Exception as e:
                logger.error(f"Failed to fetch data: {e}")
                return None

            print("🧮 Risk Assessment Engine Applying weighted formula...")
            df['VULN_INDEX'] = 0.0
            used_features = []
            
            for feature, weight in weights.items():
                if feature in df.columns:
                    norm_col = self._normalize_series(df[feature])
                    df['VULN_INDEX'] += norm_col * weight
                    used_features.append(feature)
                else:
                    logger.warning(f"Feature '{feature}' not found in CSV.")

            print("⚖️  Risk Assessment Engine Bucketing wards...")
            def assign_bucket(score):
                if score >= self.HIGH_THRESHOLD: return "HIGH"
                elif score <= self.LOW_THRESHOLD: return "LOW"
                else: return "MEDIUM"

            df['RISK_CATEGORY'] = df['VULN_INDEX'].apply(assign_bucket)

            total_wards = len(df)
            high_df = df[df['RISK_CATEGORY'] == 'HIGH']
            med_df = df[df['RISK_CATEGORY'] == 'MEDIUM']
            low_df = df[df['RISK_CATEGORY'] == 'LOW']

            stats = {
                "total": total_wards,
                "high": len(high_df),
                "med": len(med_df),
                "low": len(low_df),
                "high_pct": round((len(high_df)/total_wards)*100, 1),
                "med_pct": round((len(med_df)/total_wards)*100, 1),
                "low_pct": round((len(low_df)/total_wards)*100, 1)
            }

            sorted_weights = sorted(weights.items(), key=lambda item: item[1], reverse=True)
            top_drivers = [k for k, v in sorted_weights[:3]]
            worst_wards = df.sort_values(by='VULN_INDEX', ascending=False).head(3)['Ward_Name'].tolist()

            print("🧠 Risk Assessment Engine Generating Executive Summary via LLM...")
            narrative = self._generate_narrative(city, sector, stats, top_drivers, worst_wards)

            results = {
                "metadata": {
                    "city": city, 
                    "sector": sector,
                    "thresholds": {"high": self.HIGH_THRESHOLD, "low": self.LOW_THRESHOLD}
                },
                "buckets": {
                    "HIGH_RISK": high_df['Ward_Name'].tolist(),
                    "MEDIUM_RISK": med_df['Ward_Name'].tolist(),
                    "LOW_RISK": low_df['Ward_Name'].tolist()
                },
                "ward_details": df[['Ward_Name', 'VULN_INDEX', 'RISK_CATEGORY']].to_dict(orient='records'),
                "stats": stats,
                "narrative": narrative,
                "top_drivers": top_drivers
            }

            self._print_report(results)
            return results

    def _print_report(self, results: Dict):
        """Pretty prints the risk assessment report."""
        stats = results['stats']
        buckets = results['buckets']
        
        print("\n" + "="*80)
        print("🚨RISK ASSESSMENT REPORT")
        print("="*80)
        
        print("\n📝 EXECUTIVE SUMMARY:")
        print("-" * 20)
        print(results['narrative'])
        
        print("\n📊 RISK DISTRIBUTION:")
        print("-" * 20)
        print(f"🔴 HIGH RISK   (> {self.HIGH_THRESHOLD}): {stats['high_pct']}%  ({stats['high']} wards)")
        print(f"🟡 MEDIUM RISK (0.4-0.7): {stats['med_pct']}%  ({stats['med']} wards)")
        print(f"🟢 LOW RISK    (< {self.LOW_THRESHOLD}): {stats['low_pct']}%  ({stats['low']} wards)")

        if buckets['HIGH_RISK']:
            print("\n⚠️  PRIORITY ACTION ZONES (High Risk):")
            display_list = buckets['HIGH_RISK']
            print(", ".join(display_list[:12]) + (f"... (+{len(display_list)-12} more)" if len(display_list) > 12 else ""))
            
        print("\n✅ Risk assessment complete.")

# ==========================================
# EXECUTION
# ==========================================
if __name__ == "__main__":
    MY_API_KEY = os.getenv("GOOGLE_API_KEY")

    if not MY_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in environment")
    
    input_weights = {
        "P_SC": 0.05, "P_ST": 0.05, "P_06": 0.05, "P_ILL": 0.10,
        "POVERTY_PROXY": 0.20, "MARGWORK_P": 0.15, "SEX_RATIO": 0.05,
        "TOT_F": 0.05, "welfare_eligible_pct": 0.10,
        "gender_vulnerability_index": 0.05, "social_exclusion_score": 0.10,
        "ration_card_holders": 0.05
    }

    risk_agent = RiskBucketingAgent(api_key=MY_API_KEY)
    
    report = risk_agent.execute(
        city="Hyderabad",
        sector="SOCIAL_WELFARE",
        weights=input_weights
    )
    
    print(report['ward_details'])