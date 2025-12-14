import geopandas as gpd
import pandas as pd
import numpy as np

np.random.seed(42)

print("📌 Loading ward GeoJSON...")
wards = gpd.read_file("hyderabad/ghmc-wards.geojson")
print(f"✅ Loaded {len(wards)} wards")

data = []

if "state_code" in wards.columns:
    STATE_CODE = int(wards["state_code"].iloc[0])
else:
    STATE_CODE = 900000 + np.random.randint(10000, 99999)

if "town_code" in wards.columns:
    TOWN_CODE = int(wards["town_code"].iloc[0])
else:
    TOWN_CODE = 800000 + np.random.randint(10000, 99999)

print(f"🆔 Auto State Code: {STATE_CODE}")
print(f"🆔 Auto Town Code: {TOWN_CODE}")

for idx, row in wards.iterrows():

    if "name" in row:
        ward_name = row["name"]
    elif "WARD_NAME" in row:
        ward_name = row["WARD_NAME"]
    elif isinstance(row.get("properties"), dict):
        ward_name = row["properties"].get("name", f"Ward_{idx+1}")
    else:
        ward_name = f"Ward_{idx+1}"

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

    area_km2 = row.geometry.area * 111 * 111 if row.geometry else 1
    POP_DENSITY = int(TOT_P / area_km2)

    POVERTY_PROXY = round(np.random.uniform(0.2, 0.6), 2)

    data.append({
        "State Code": STATE_CODE,
        "Town Code": TOWN_CODE,
        "Area Name": ward_name,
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
        "POVERTY_PROXY": POVERTY_PROXY
    })

df = pd.DataFrame(data)

output_file = "synthetic_census_dynamic.csv"
df.to_csv(output_file, index=False)

print("✅ Synthetic Census Data Generated Successfully")
print(f"💾 Saved as: {output_file}")
