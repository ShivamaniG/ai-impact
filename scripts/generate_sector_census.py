import geopandas as gpd
import pandas as pd
import numpy as np
import json
from pathlib import Path

# Sector Configuration
SECTOR_FIELD_CONFIG = {
    "HEALTHCARE": {
        "description": "Access to healthcare services and health vulnerabilities",
        "census_fields": [
            "TOT_P", "P_06", "P_SC", "P_ST", "P_ILL", "POVERTY_PROXY", "POP_DENSITY"
        ],
        "derived_metrics": [
            "child_population_ratio", "marginalized_population_pct",
            "health_literacy_gap", "healthcare_demand_index"
        ],
        "external_data": [
            "hospitals_count", "primary_health_centers", "ambulance_response_time_min"
        ]
    },
    "HOUSING": {
        "description": "Housing affordability and living conditions",
        "census_fields": [
            "No_HH", "TOT_P", "P_SC", "P_ST", "POVERTY_PROXY", 
            "MAINWORK_P", "MARGWORK_P", "POP_DENSITY"
        ],
        "derived_metrics": [
            "persons_per_household", "precarious_employment_pct",
            "housing_affordability_risk", "vulnerable_households_pct"
        ],
        "external_data": [
            "slum_households_pct", "avg_rent_per_sqft", "informal_settlements_count"
        ]
    },
    "TRANSPORTATION": {
        "description": "Mobility access and infrastructure quality",
        "census_fields": [
            "TOT_WORK_P", "MAINWORK_P", "MARGWORK_P", "P_SC", "P_ST",
            "POVERTY_PROXY", "POP_DENSITY"
        ],
        "derived_metrics": [
            "commuter_density", "transport_dependent_pct",
            "mobility_poverty_risk", "equity_gap_score"
        ],
        "external_data": [
            "bus_stops_count", "metro_stations_within_1km",
            "avg_commute_time_min", "road_quality_index"
        ]
    },
    "EDUCATION": {
        "description": "Educational access and digital divide",
        "census_fields": [
            "P_06", "P_LIT", "P_ILL", "P_SC", "P_ST", "TOT_P",
            "POVERTY_PROXY", "MAINWORK_P"
        ],
        "derived_metrics": [
            "literacy_rate", "child_population_pct",
            "educational_exclusion_risk", "intergenerational_mobility"
        ],
        "external_data": [
            "schools_count", "schools_per_1000_children",
            "student_teacher_ratio", "digital_infrastructure_score"
        ]
    },
    "EMPLOYMENT": {
        "description": "Labor market vulnerability and economic stability",
        "census_fields": [
            "TOT_WORK_P", "MAINWORK_P", "MARGWORK_P", "NON_WORK_P",
            "WORK_PARTICIPATION_RATE", "MAIN_CL_P", "MAIN_AL_P",
            "MAIN_OT_P", "P_SC", "P_ST", "POVERTY_PROXY"
        ],
        "derived_metrics": [
            "employment_precarity_index", "dependency_ratio",
            "sectoral_vulnerability", "economic_marginalization"
        ],
        "external_data": [
            "avg_daily_wage_inr", "informal_sector_pct", "unemployment_rate"
        ]
    },
    "SOCIAL_WELFARE": {
        "description": "Social protection and systemic exclusion",
        "census_fields": [
            "P_SC", "P_ST", "P_06", "P_ILL", "POVERTY_PROXY",
            "MARGWORK_P", "SEX_RATIO", "TOT_F"
        ],
        "derived_metrics": [
            "welfare_eligible_pct", "gender_vulnerability_index",
            "social_exclusion_score", "policy_reach_priority"
        ],
        "external_data": [
            "ration_card_holders", "aadhaar_penetration_pct",
            "bank_account_coverage_pct"
        ]
    }
}

def calculate_derived_metrics(row):
    """Calculate all derived metrics based on census fields"""
    metrics = {}
    
    # HEALTHCARE metrics
    metrics['child_population_ratio'] = round(row['P_06'] / row['TOT_P'], 4)
    metrics['marginalized_population_pct'] = round((row['P_SC'] + row['P_ST']) / row['TOT_P'] * 100, 2)
    metrics['health_literacy_gap'] = round(row['P_ILL'] / row['TOT_P'], 4)
    
    # Healthcare demand index (composite)
    child_ratio = row['P_06'] / row['TOT_P']
    elderly_proxy = 0.1  # Placeholder - would need age data
    poverty = row['POVERTY_PROXY']
    metrics['healthcare_demand_index'] = round(
        (child_ratio * 0.3 + elderly_proxy * 0.3 + poverty * 0.4), 4
    )
    
    # HOUSING metrics
    metrics['persons_per_household'] = round(row['TOT_P'] / row['No_HH'], 2)
    
    tot_work = row['TOT_WORK_P'] if row['TOT_WORK_P'] > 0 else 1
    metrics['precarious_employment_pct'] = round(row['MARGWORK_P'] / tot_work * 100, 2)
    
    # Housing affordability risk
    margwork_ratio = row['MARGWORK_P'] / tot_work
    density_norm = min(row['POP_DENSITY'] / 50000, 1)  # Normalize to 0-1
    metrics['housing_affordability_risk'] = round(
        (row['POVERTY_PROXY'] * 0.5 + margwork_ratio * 0.3 + density_norm * 0.2), 4
    )
    
    metrics['vulnerable_households_pct'] = round((row['P_SC'] + row['P_ST']) / row['TOT_P'] * 100, 2)
    
    # TRANSPORTATION metrics
    area_km2 = row.get('area_km2', 1)
    metrics['commuter_density'] = round(row['TOT_WORK_P'] / area_km2, 2)
    
    # Transport dependent (workers without assumed private vehicle)
    metrics['transport_dependent_pct'] = round(
        (row['MARGWORK_P'] + row['P_SC'] * 0.5) / row['TOT_P'] * 100, 2
    )
    
    metrics['mobility_poverty_risk'] = round(
        (row['POVERTY_PROXY'] * 0.4 + margwork_ratio * 0.3 + density_norm * 0.3), 4
    )
    
    metrics['equity_gap_score'] = round((row['P_SC'] + row['P_ST']) / row['TOT_P'], 4)
    
    # EDUCATION metrics
    total_lit = row['P_LIT'] + row['P_ILL']
    metrics['literacy_rate'] = round(row['P_LIT'] / total_lit * 100, 2) if total_lit > 0 else 0
    
    metrics['child_population_pct'] = round(row['P_06'] / row['TOT_P'] * 100, 2)
    
    ill_rate = row['P_ILL'] / row['TOT_P']
    margin_rate = (row['P_SC'] + row['P_ST']) / row['TOT_P']
    metrics['educational_exclusion_risk'] = round(
        (ill_rate * 0.4 + row['POVERTY_PROXY'] * 0.3 + margin_rate * 0.3), 4
    )
    
    # Interaction term
    metrics['intergenerational_mobility'] = round(
        metrics['literacy_rate'] * (1 - row['POVERTY_PROXY']), 2
    )
    
    # EMPLOYMENT metrics
    metrics['employment_precarity_index'] = round(row['MARGWORK_P'] / tot_work, 4)
    
    metrics['dependency_ratio'] = round(row['NON_WORK_P'] / tot_work, 2)
    
    # Agricultural workers in urban context (vulnerability)
    agri_workers = row['MAIN_CL_P'] + row['MAIN_AL_P']
    metrics['sectoral_vulnerability'] = round(agri_workers / row['MAINWORK_P'], 4)
    
    # Economic marginalization (composite)
    metrics['economic_marginalization'] = round(
        (row['POVERTY_PROXY'] * 0.4 + margin_rate * 0.3 + margwork_ratio * 0.3), 4
    )
    
    # SOCIAL WELFARE metrics
    high_poverty = 1 if row['POVERTY_PROXY'] > 0.4 else 0
    metrics['welfare_eligible_pct'] = round(
        (row['P_SC'] + row['P_ST'] + high_poverty * row['TOT_P'] * 0.2) / row['TOT_P'] * 100, 2
    )
    
    # Gender vulnerability
    sex_ratio_gap = (1000 - row['SEX_RATIO']) / 1000
    metrics['gender_vulnerability_index'] = round(
        (sex_ratio_gap * 0.5 + row['POVERTY_PROXY'] * 0.3 + ill_rate * 0.2), 4
    )
    
    # Multi-dimensional deprivation
    metrics['social_exclusion_score'] = round(
        (margin_rate * 0.3 + row['POVERTY_PROXY'] * 0.3 + 
         ill_rate * 0.2 + sex_ratio_gap * 0.2), 4
    )
    
    # Policy priority ranking (higher = more urgent)
    metrics['policy_reach_priority'] = round(
        metrics['social_exclusion_score'] * 10, 2
    )
    
    return metrics

def generate_external_data(row):
    """Generate synthetic external data for each sector"""
    external = {}
    
    # HEALTHCARE external data
    pop_thousands = row['TOT_P'] / 1000
    external['hospitals_count'] = np.random.randint(1, max(2, int(pop_thousands / 5)))
    external['primary_health_centers'] = np.random.randint(1, max(2, int(pop_thousands / 3)))
    external['ambulance_response_time_min'] = round(np.random.uniform(8, 25), 1)
    
    # HOUSING external data
    external['slum_households_pct'] = round(np.random.uniform(10, 40), 2)
    external['avg_rent_per_sqft'] = round(np.random.uniform(15, 50), 2)
    external['informal_settlements_count'] = np.random.randint(0, 5)
    
    # TRANSPORTATION external data
    area_factor = row.get('area_km2', 1)
    external['bus_stops_count'] = max(1, int(area_factor * np.random.randint(3, 8)))
    external['metro_stations_within_1km'] = np.random.randint(0, 3)
    external['avg_commute_time_min'] = round(np.random.uniform(20, 60), 1)
    external['road_quality_index'] = round(np.random.uniform(3, 8), 1)  # 0-10 scale
    
    # EDUCATION external data
    children = row['P_06']
    external['schools_count'] = max(1, int(children / 500))
    external['schools_per_1000_children'] = round(external['schools_count'] / (children / 1000), 2) if children > 0 else 0
    external['student_teacher_ratio'] = round(np.random.uniform(25, 45), 1)
    external['digital_infrastructure_score'] = round(np.random.uniform(4, 9), 1)  # 0-10 scale
    
    # EMPLOYMENT external data
    external['avg_daily_wage_inr'] = round(np.random.uniform(300, 800), 2)
    external['informal_sector_pct'] = round(np.random.uniform(40, 75), 2)
    external['unemployment_rate'] = round(np.random.uniform(3, 12), 2)
    
    # SOCIAL WELFARE external data
    external['ration_card_holders'] = int(row['TOT_P'] * np.random.uniform(0.3, 0.7))
    external['aadhaar_penetration_pct'] = round(np.random.uniform(75, 95), 2)
    external['bank_account_coverage_pct'] = round(np.random.uniform(60, 90), 2)
    
    return external

def generate_census_data(geojson_path, output_csv='sector_census_data.csv'):
    """
    Generate synthetic census data with all sector metrics
    
    Args:
        geojson_path: Path to ward GeoJSON file
        output_csv: Output CSV file name
    """
    np.random.seed(42)
    
    print("📌 Loading ward GeoJSON...")
    wards = gpd.read_file(geojson_path)
    print(f"✅ Loaded {len(wards)} wards")
    
    # Auto-detect state and town codes
    if "state_code" in wards.columns:
        STATE_CODE = int(wards["state_code"].iloc[0])
    else:
        STATE_CODE = 900000 + np.random.randint(10000, 99999)
    
    if "town_code" in wards.columns:
        TOWN_CODE = int(wards["town_code"].iloc[0])
    else:
        TOWN_CODE = 800000 + np.random.randint(10000, 99999)
    
    print(f"🆔 State Code: {STATE_CODE}")
    print(f"🆔 Town Code: {TOWN_CODE}")
    
    data = []
    
    for idx, row in wards.iterrows():
        # Extract ward name
        if "name" in row:
            ward_name = row["name"]
        elif "ward_name" in row:
            ward_name = row["ward_name"]
        elif "WARD_NAME" in row:
            ward_name = row["WARD_NAME"]
        elif isinstance(row.get("properties"), dict):
            ward_name = row["properties"].get("name", f"Ward_{idx+1}")
        else:
            ward_name = f"Ward_{idx+1}"
        
        # Generate base census fields
        No_HH = np.random.randint(3000, 12000)
        TOT_P = No_HH * np.random.randint(3, 5)
        
        TOT_M = int(TOT_P * np.random.uniform(0.50, 0.53))
        TOT_F = TOT_P - TOT_M
        SEX_RATIO = int((TOT_F / TOT_M) * 1000)
        
        P_06 = int(TOT_P * np.random.uniform(0.08, 0.13))
        P_SC = int(TOT_P * np.random.uniform(0.12, 0.30))
        P_ST = int(TOT_P * np.random.uniform(0.02, 0.08))
        
        P_LIT = int(TOT_P * np.random.uniform(0.65, 0.90))
        P_ILL = TOT_P - P_LIT
        
        TOT_WORK_P = int(TOT_P * np.random.uniform(0.35, 0.55))
        MAINWORK_P = int(TOT_WORK_P * np.random.uniform(0.65, 0.85))
        MARGWORK_P = TOT_WORK_P - MAINWORK_P
        NON_WORK_P = TOT_P - TOT_WORK_P
        
        WORK_PARTICIPATION_RATE = round(TOT_WORK_P / TOT_P * 100, 2)
        
        MAIN_CL_P = int(MAINWORK_P * np.random.uniform(0.05, 0.15))
        MAIN_AL_P = int(MAINWORK_P * np.random.uniform(0.10, 0.25))
        MAIN_OT_P = MAINWORK_P - MAIN_CL_P - MAIN_AL_P
        
        # Calculate area and density
        area_km2 = row.geometry.area * 111 * 111 if row.geometry else 1
        POP_DENSITY = int(TOT_P / area_km2)
        
        POVERTY_PROXY = round(np.random.uniform(0.2, 0.6), 2)
        
        # Create row dictionary with all census fields
        ward_data = {
            "State_Code": STATE_CODE,
            "Town_Code": TOWN_CODE,
            "Ward_Name": ward_name,
            "No_HH": No_HH,
            "TOT_P": TOT_P,
            "TOT_M": TOT_M,
            "TOT_F": TOT_F,
            "SEX_RATIO": SEX_RATIO,
            "P_06": P_06,
            "P_SC": P_SC,
            "P_ST": P_ST,
            "P_LIT": P_LIT,
            "P_ILL": P_ILL,
            "TOT_WORK_P": TOT_WORK_P,
            "MAINWORK_P": MAINWORK_P,
            "MARGWORK_P": MARGWORK_P,
            "NON_WORK_P": NON_WORK_P,
            "WORK_PARTICIPATION_RATE": WORK_PARTICIPATION_RATE,
            "MAIN_CL_P": MAIN_CL_P,
            "MAIN_AL_P": MAIN_AL_P,
            "MAIN_OT_P": MAIN_OT_P,
            "POP_DENSITY": POP_DENSITY,
            "POVERTY_PROXY": POVERTY_PROXY,
            "area_km2": round(area_km2, 4)
        }
        
        # Calculate derived metrics
        derived_metrics = calculate_derived_metrics(ward_data)
        ward_data.update(derived_metrics)
        
        # Generate external data
        external_data = generate_external_data(ward_data)
        ward_data.update(external_data)
        
        data.append(ward_data)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Save to CSV
    df.to_csv(output_csv, index=False)
    
    print(f"\n✅ Synthetic Census Data Generated Successfully")
    print(f"💾 Saved as: {output_csv}")
    print(f"📊 Total Records: {len(df)}")
    print(f"📋 Total Columns: {len(df.columns)}")
    
    # Print summary statistics
    print("\n📈 Summary Statistics:")
    print(f"   Total Population: {df['TOT_P'].sum():,}")
    print(f"   Avg Population/Ward: {df['TOT_P'].mean():,.0f}")
    print(f"   Avg Literacy Rate: {df['literacy_rate'].mean():.2f}%")
    print(f"   Avg Healthcare Demand Index: {df['healthcare_demand_index'].mean():.4f}")
    
    return df

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python generate_sector_census.py <geojson_file> [output_csv]")
        print("\nExample:")
        print("  python generate_sector_census.py hyderabad/ghmc-wards.geojson")
        print("  python generate_sector_census.py bangalore/bbmp-wards.geojson bangalore_census.csv")
        sys.exit(1)
    
    geojson_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "sector_census_data.csv"
    
    df = generate_census_data(geojson_file, output_file)