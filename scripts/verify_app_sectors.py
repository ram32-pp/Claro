import json
import os
import pandas as pd

SECTOR_CATALOG = {
    "Renewable IPP: Jhimpir 50MW Wind Corridor": {
        "corridor": "data/jhimpir_ipp_asset.geojson",
        "alerts": "data/alerts_jhimpir.geojson",
        "mode": "ipp"
    },
    "Grid Transmission: Jamshoro-Karachi 500kV Line": {
        "corridor": "data/corridor_jamshoro.geojson",
        "alerts": "data/alerts_jamshoro.geojson",
        "mode": "utility"
    },
    "Grid Substation: Dhabeji-Bin Qasim 132kV Grid": {
        "corridor": "data/corridor_dhabeji.geojson",
        "alerts": "data/alerts_dhabeji.geojson",
        "mode": "utility"
    }
}

for name, meta in SECTOR_CATALOG.items():
    c_path = meta["corridor"]
    a_path = meta["alerts"]
    mode = meta["mode"]
    
    assert os.path.exists(c_path), f"Corridor missing: {c_path}"
    assert os.path.exists(a_path), f"Alerts missing: {a_path}"
    
    with open(a_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    features = data.get("features", [])
    assert len(features) > 0, f"No features in {a_path}"
    
    rows = []
    for idx, feat in enumerate(features):
        props = dict(feat.get("properties", {}))
        coords = feat.get("geometry", {}).get("coordinates", [0, 0])
        props["lon"] = float(coords[0])
        props["lat"] = float(coords[1])
        if "corridor_km" not in props:
            props["corridor_km"] = round(idx * 0.05, 2)
        sev = str(props.get("severity", "NOMINAL")).upper()
        props["severity"] = sev
        if "color_rgb" not in props or not props["color_rgb"]:
            if sev == "CRITICAL":
                props["color_rgb"] = [239, 68, 68, 220]
            elif sev == "WARNING":
                props["color_rgb"] = [245, 158, 11, 220]
            else:
                props["color_rgb"] = [16, 185, 129, 220]
        if "numeric_val" not in props:
            props["numeric_val"] = float(props.get("ndwi_soil_saturation", 0.0))
        if "ndwi_soil_saturation" not in props:
            props["ndwi_soil_saturation"] = float(props.get("numeric_val", 0.0))
        rows.append(props)
        
    df = pd.DataFrame(rows)
    print(f"Verified '{name}': {len(df)} stations, Mode: {mode}, Lon range: [{df['lon'].min():.4f}, {df['lon'].max():.4f}], Lat range: [{df['lat'].min():.4f}, {df['lat'].max():.4f}]")

print("ALL SECTORS VALIDATED SUCCESSFULLY!")
