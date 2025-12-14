import requests
import json

# Overpass API query
query = """
[out:json];
(
  node["amenity"="school"](around:20000,17.3850,78.4867);
  node["amenity"="hospital"](around:20000,17.3850,78.4867);
  node["amenity"="marketplace"](around:20000,17.3850,78.4867);
  node["shop"="mall"](around:20000,17.3850,78.4867);
);
out geom;
"""

def fetch_pois():
    url = "https://overpass-api.de/api/interpreter"
    
    print("📡 Sending request to Overpass API...")
    response = requests.get(url, params={"data": query})

    if response.status_code != 200:
        print("❌ Error:", response.status_code)
        print(response.text)
        return
    
    data = response.json()
    print(f"✅ Received {len(data.get('elements', []))} elements")

    features = []

    for el in data.get("elements", []):
        if "tags" not in el:
            continue

        tags = el["tags"]
        poi_type = tags.get("amenity") or tags.get("shop")
        name = tags.get("name", "Unnamed")

        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [el["lon"], el["lat"]]
            },
            "properties": {
                "type": poi_type,
                "name": name
            }
        })

    geojson = {
        "type": "FeatureCollection",
        "features": features
    }

    with open("hyderabad_pois.geojson", "w") as f:
        json.dump(geojson, f, indent=2)

    print("🎉 Saved output to hyderabad_pois.geojson")


if __name__ == "__main__":
    fetch_pois()
