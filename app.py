# ==============================================================================
# CLARO v5.0 // SPACEBORNE INFRASTRUCTURE DIAGNOSTIC PLATFORM
# Enterprise Demo Engine: Zero-Truncation Flexbox UI, Esri/Carto Raster Tiles,
# Dual-Sensor InSAR + GEE Fusion, and Valid PDF Executive Advisory Export
# ==============================================================================

import io
import os
import json
import numpy as np
import pandas as pd
import folium
from streamlit_folium import st_folium
import matplotlib.pyplot as plt
import streamlit as st

# ------------------------------------------------------------------------------
# 1. PAGE CONFIG & ENTERPRISE DARK CSS OVERRIDES
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Claro // Infrastructure Diagnostic Engine",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    /* Maximize Usable Viewport Area */
    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        max-width: 98% !important;
        padding-top: 0.8rem !important;
        padding-bottom: 0.8rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .stApp {
        background-color: #0b0f19 !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', -apple-system, sans-serif !important;
    }

    /* Transparent Header (Preserves Sidebar Expand/Collapse Toggle) */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.6rem !important;
        z-index: 999 !important;
    }
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stSidebarExpandButton"] {
        visibility: visible !important;
        display: flex !important;
        z-index: 1000 !important;
        color: #e2e8f0 !important;
        background-color: #111827 !important;
        border: 1px solid #1e293b !important;
        border-radius: 6px !important;
    }

    /* Hide Default Streamlit Chrome */
    #MainMenu,
    footer,
    .stDeployButton,
    [data-testid="stAppDeployButton"],
    [data-testid="stStatusWidget"],
    [data-testid="stToolbarActions"] {
        display: none !important;
    }

    [data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid #1e293b !important;
    }

    /* Subdued Header Bar */
    .top-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 4px 0px 10px 0px;
        border-bottom: 1px solid #1e293b;
        margin-bottom: 10px;
    }
    .top-header-title {
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        letter-spacing: 0.05em;
    }
    .top-header-sector {
        color: #38bdf8;
        font-size: 0.82rem;
        font-weight: 500;
    }

    /* Zero-Truncation Custom Flexbox KPI Cards */
    .kpi-card-container {
        display: flex;
        flex-direction: column;
        justify-content: center;
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 6px;
        padding: 8px 12px;
        height: 100%;
        min-height: 76px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.4);
    }
    .kpi-label {
        color: #64748b;
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }
    .kpi-value {
        color: #f8fafc;
        font-family: 'JetBrains Mono', monospace;
        font-size: clamp(1.05rem, 1.3vw, 1.28rem);
        font-weight: 700;
        margin: 2px 0;
        white-space: nowrap;
    }
    .kpi-subtext {
        color: #38bdf8;
        font-size: 0.68rem;
        font-weight: 500;
        white-space: nowrap;
    }

    /* Custom Fused Inspector 4-Metric Flex Bar */
    .inspector-metrics-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 6px;
        padding: 7px 4px;
        margin: 8px 0;
        gap: 2px;
    }
    .inspector-metric-unit {
        flex: 1;
        text-align: center;
        min-width: 0;
        padding: 0 3px;
    }
    .inspector-metric-unit:not(:last-child) {
        border-right: 1px solid #1e293b;
    }
    .inspector-metric-label {
        color: #64748b;
        font-size: 0.58rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        white-space: nowrap;
    }
    .inspector-metric-val {
        color: #38bdf8;
        font-family: 'JetBrains Mono', monospace;
        font-size: clamp(0.78rem, 0.95vw, 0.95rem);
        font-weight: 700;
        white-space: nowrap;
    }

    /* Inspector Card, RoW Gauge & Directive Styling */
    .inspector-card {
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 6px;
        padding: 10px;
        margin-bottom: 6px;
    }
    .badge-critical { color: #ef4444; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
    .badge-warning  { color: #f59e0b; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
    .badge-nominal  { color: #10b981; font-weight: 700; font-family: 'JetBrains Mono', monospace; }

    .row-gauge-track {
        width: 100%;
        height: 5px;
        background-color: #1e293b;
        border-radius: 3px;
        margin: 4px 0 8px 0;
        overflow: hidden;
    }
    .row-gauge-fill {
        height: 100%;
        border-radius: 3px;
    }

    .directive-box {
        background-color: #0f172a;
        border-left: 3px solid #38bdf8;
        padding: 8px 10px;
        border-radius: 4px;
        margin-top: 6px;
        margin-bottom: 8px;
        font-size: 0.78rem;
        color: #cbd5e1;
        line-height: 1.4;
    }

    /* Form Controls & Action Buttons */
    div[data-baseweb="select"] > div {
        background-color: #0f172a !important;
        border-color: #1e293b !important;
        font-size: 0.80rem !important;
        color: #f8fafc !important;
    }
    .stButton > button,
    .stDownloadButton > button {
        background-color: #0284c7 !important;
        color: #ffffff !important;
        border: none !important;
        font-size: 0.72rem !important;
        font-weight: 600 !important;
        padding: 6px 8px !important;
        border-radius: 4px !important;
        white-space: nowrap !important;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background-color: #0369a1 !important;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# 2. CATALOG & SIDEBAR CONFIGURATION
# ------------------------------------------------------------------------------
SECTOR_CATALOG = {
    "Sector 1: Jamshoro-Karachi 500kV Line": {
        "corridor": "data/corridor_jamshoro.geojson",
        "alerts": "data/alerts_jamshoro.geojson",
        "type": "utility"
    },
    "Sector 2: Dhabeji-Bin Qasim 132kV Grid": {
        "corridor": "data/corridor_dhabeji.geojson",
        "alerts": "data/alerts_dhabeji.geojson",
        "type": "utility"
    },
    "Sector 3: Jhimpir 50MW Wind Corridor (IPP)": {
        "corridor": "data/jhimpir_ipp_asset.geojson",
        "alerts": "data/alerts_jhimpir.geojson",
        "type": "ipp"
    }
}

st.sidebar.markdown(
    "<h2 style='margin:0; color:#f8fafc;'>CLARO <span style='font-size:0.8rem; color:#38bdf8;'>v5.0</span></h2>",
    unsafe_allow_html=True
)
st.sidebar.caption("Spaceborne Telemetry & Infrastructure Resilience")
st.sidebar.divider()

st.sidebar.markdown("**MONITORING SECTOR**")
selected_sector_name = st.sidebar.selectbox(
    "Monitoring sector",
    options=list(SECTOR_CATALOG.keys()),
    index=2,
    key="monitoring_sector_select",
    label_visibility="collapsed"
)
active_sector_info = SECTOR_CATALOG[selected_sector_name]
sector_type = active_sector_info["type"]

st.sidebar.markdown("**BASEMAP STYLE**")
basemap_provider = st.sidebar.radio(
    "Basemap provider",
    options=["Esri Dark Gray Canvas", "Esri World Satellite", "OpenStreetMap Standard"],
    index=0,
    key="basemap_provider_radio",
    label_visibility="collapsed"
)

st.sidebar.markdown("**LAYER FILTERS**")
insar_layer = st.sidebar.checkbox("Sentinel-1 InSAR (Geotech)", value=True, key="chk_insar")
optical_layer = st.sidebar.checkbox("Sentinel-2 Optical (RoW Canopy)", value=True, key="chk_optical")

st.sidebar.markdown("**SEVERITY SELECTION**")
severity_selected = st.sidebar.multiselect(
    "Severity filter",
    options=["CRITICAL", "WARNING", "NOMINAL"],
    default=["CRITICAL", "WARNING", "NOMINAL"],
    key="severity_multiselect",
    label_visibility="collapsed"
)

with st.sidebar.expander("UTILITY ECONOMICS & ROI"):
    st.caption("ROI Simulator (PKR)")
    outage_cost_m = st.slider(
        "Prevented Outage Cost (PKR M)",
        min_value=5.0,
        max_value=80.0,
        value=25.0,
        step=2.5,
        key="roi_outage_slider"
    )
    annual_monitoring_m = 1.25
    st.markdown(f"Prevented Outage Cost: **PKR {outage_cost_m:.1f}M**")
    st.markdown(f"Annual Orbital Monitoring: **PKR {annual_monitoring_m:.2f}M**")
    st.markdown(f"Net Risk ROI Multiple: **{outage_cost_m / annual_monitoring_m:.1f}x**")

# ------------------------------------------------------------------------------
# 3. DATA INGESTION & MTIME-KEYED CACHING
# ------------------------------------------------------------------------------
def resolve_filepath(filepath: str):
    """Resolves primary or fallback relative paths."""
    candidates = [
        filepath,
        os.path.basename(filepath),
        os.path.join("data", os.path.basename(filepath)),
        filepath.replace("jhimpir_ipp_asset", "jhimpir_iip_asset")
    ]
    for path in candidates:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return None


@st.cache_data
def load_geojson_with_mtime(filepath: str, mtime: float):
    """Loads GeoJSON keyed by file mtime to prevent stale cache reads."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def build_sector_dataframe(alerts_filepath: str, mtime: float, default_type: str):
    """Normalizes GeoJSON features into map- and inspector-ready DataFrame."""
    alerts_data = load_geojson_with_mtime(alerts_filepath, mtime)
    rows = []
    for idx, feat in enumerate(alerts_data.get("features", [])):
        props = dict(feat.get("properties", {}))
        coords = feat.get("geometry", {}).get("coordinates", [0.0, 0.0])
        lon, lat = float(coords[0]), float(coords[1])

        sev = str(props.get("severity", "NOMINAL")).upper()
        if sev not in {"CRITICAL", "WARNING", "NOMINAL"}:
            sev = "NOMINAL"

        if "color_rgb" not in props or not props["color_rgb"]:
            if sev == "CRITICAL":
                color_rgb = [239, 68, 68, 230]
                color_hex = "#ef4444"
            elif sev == "WARNING":
                color_rgb = [245, 158, 11, 230]
                color_hex = "#f59e0b"
            else:
                color_rgb = [16, 185, 129, 230]
                color_hex = "#10b981"
        else:
            color_rgb = props["color_rgb"]
            color_hex = props.get("color_hex", "#38bdf8")

        sensor_str = str(props.get("sensor", ""))
        has_insar = ("Sentinel-1" in sensor_str) or ("InSAR" in sensor_str)
        has_optical = ("Sentinel-2" in sensor_str) or ("Optical" in sensor_str) or ("GEE" in sensor_str)
        if not has_insar and not has_optical:
            has_insar = True

        numeric_val = float(props.get("numeric_val", 0.0))
        ndwi_val = float(props.get("ndwi_soil_saturation", 0.0))
        ndmi_val = float(props.get("ndmi_moisture_index", 0.0))
        coherence = float(props.get("coherence", 0.72 if default_type == "utility" else 0.78))
        offset_m = float(props.get("dist_to_centerline_m", 18.5))
        corridor_km = float(props.get("corridor_km", round(idx * 0.05, 2)))

        rows.append({
            **props,
            "id": str(props.get("id", f"STN-{idx+1:03d}")),
            "asset_id": str(props.get("asset_id", f"Station #{idx+1}")),
            "hazard_type": str(props.get("hazard_type", "Subgrade Ground Subsidence")),
            "severity": sev,
            "color_rgb": color_rgb,
            "color_hex": color_hex,
            "lon": lon,
            "lat": lat,
            "corridor_km": corridor_km,
            "numeric_val": numeric_val,
            "ndwi_soil_saturation": ndwi_val,
            "ndmi_moisture_index": ndmi_val,
            "coherence": coherence,
            "dist_to_centerline_m": offset_m,
            "has_insar": has_insar,
            "has_optical": has_optical,
            "metric": str(props.get("metric", f"{numeric_val:+.2f}")),
            "recommendation": str(props.get("recommendation", "Routine monitoring pin check along corridor offset."))
        })

    return pd.DataFrame(rows)


def extract_corridor_paths(corridor_geojson):
    """Extracts 2D [lon, lat] paths for PyDeck PathLayer."""
    paths = []
    if not corridor_geojson:
        return paths
    for feat in corridor_geojson.get("features", []):
        geom = feat.get("geometry", {})
        gtype = geom.get("type", "")
        if gtype == "LineString":
            coords = [[float(c[0]), float(c[1])] for c in geom.get("coordinates", [])]
            if coords:
                paths.append({"path": coords})
        elif gtype == "MultiLineString":
            for line in geom.get("coordinates", []):
                coords = [[float(c[0]), float(c[1])] for c in line]
                if coords:
                    paths.append({"path": coords})
    return paths


def generate_executive_advisory_pdf(station_row, sector_name: str) -> bytes:
    """Generates a valid single-page vector PDF executive advisory memorandum."""
    fig = plt.figure(figsize=(8.27, 5.5))
    fig.patch.set_facecolor("#0b0f19")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_facecolor("#0b0f19")

    sev = str(station_row["severity"])
    sev_color = "#ef4444" if sev == "CRITICAL" else ("#f59e0b" if sev == "WARNING" else "#10b981")

    ax.text(0.06, 0.89, "CLARO // ORBITAL INFRASTRUCTURE DIAGNOSTICS", color="#38bdf8", fontsize=14, fontweight="bold")
    ax.text(0.06, 0.84, f"EXECUTIVE FIELD ADVISORY | {sector_name}", color="#94a3b8", fontsize=10)
    ax.plot([0.06, 0.94], [0.80, 0.80], color="#1e293b", linewidth=1.5)

    ax.text(0.06, 0.72, f"STATION ID: {station_row['id']}", color="#f8fafc", fontsize=12, fontweight="bold")
    ax.text(0.55, 0.72, f"SEVERITY POSTURE: [{sev}]", color=sev_color, fontsize=12, fontweight="bold")
    ax.text(0.06, 0.65, f"ASSET NOMENCLATURE: {station_row['asset_id']}", color="#e2e8f0", fontsize=10.5)
    ax.text(0.06, 0.59, f"HAZARD CLASSIFICATION: {station_row['hazard_type']}", color="#e2e8f0", fontsize=10.5)
    ax.text(0.06, 0.53, f"CORRIDOR STATIONING: Km {float(station_row['corridor_km']):.2f} (+{float(station_row['dist_to_centerline_m']):.1f}m RoW Offset)", color="#94a3b8", fontsize=10)

    ax.plot([0.06, 0.94], [0.47, 0.47], color="#1e293b", linewidth=1.0)
    ax.text(0.06, 0.40, f"FUSED TELEMETRY:  InSAR Shift = {float(station_row['numeric_val']):+.2f} mm   |   NDWI Soil = {float(station_row['ndwi_soil_saturation']):+.2f}   |   NDMI = {float(station_row['ndmi_moisture_index']):+.2f}   |   Coherence = {int(round(float(station_row['coherence'])*100))}%",
            color="#38bdf8", fontsize=9.5, fontweight="bold")

    ax.text(0.06, 0.29, "MAINTENANCE ACTION DIRECTIVE:", color="#38bdf8", fontsize=10.5, fontweight="bold")
    ax.text(0.06, 0.22, str(station_row["recommendation"]), color="#f8fafc", fontsize=10, wrap=True)

    ax.text(0.06, 0.08, "Generated by Claro v5.0 Dual-Sensor Engine (Sentinel-1 InSAR + Harmonized Sentinel-2 L2A)", color="#64748b", fontsize=8)

    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()


resolved_corridor = resolve_filepath(active_sector_info["corridor"])
resolved_alerts = resolve_filepath(active_sector_info["alerts"])

if not resolved_alerts:
    st.error(f"Missing dataset file: '{active_sector_info['alerts']}'. Run processing first.")
    st.stop()

corridor_data = (
    load_geojson_with_mtime(resolved_corridor, os.path.getmtime(resolved_corridor))
    if resolved_corridor
    else None
)
df_alerts = build_sector_dataframe(resolved_alerts, os.path.getmtime(resolved_alerts), sector_type)

if df_alerts.empty:
    st.error(f"Dataset '{resolved_alerts}' contains zero alert features.")
    st.stop()

# Filter by Sensor Layers + Severity
mask_layer = pd.Series(False, index=df_alerts.index)
if insar_layer:
    mask_layer = mask_layer | df_alerts["has_insar"]
if optical_layer:
    mask_layer = mask_layer | df_alerts["has_optical"]

df_filtered = df_alerts[mask_layer]
if severity_selected:
    df_filtered = df_filtered[df_filtered["severity"].isin(severity_selected)]
else:
    df_filtered = df_filtered.iloc[0:0]

min_lon, max_lon = float(df_alerts["lon"].min()), float(df_alerts["lon"].max())
min_lat, max_lat = float(df_alerts["lat"].min()), float(df_alerts["lat"].max())
center_lon = (min_lon + max_lon) / 2.0
center_lat = (min_lat + max_lat) / 2.0
coord_span = max(max_lon - min_lon, max_lat - min_lat)
zoom_level = 12.2 if coord_span < 0.08 else (11.2 if coord_span < 0.18 else 10.4)

# ------------------------------------------------------------------------------
# 4. SUBDUED HEADER BAR & ZERO-TRUNCATION TOP KPI BAR
# ------------------------------------------------------------------------------
st.markdown(f"""
<div class="top-header">
    <div class="top-header-title">Claro | Infrastructure Telemetry & Resilience</div>
    <div class="top-header-sector">{selected_sector_name}</div>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
max_km = float(df_alerts["corridor_km"].max())
total_stns = len(df_alerts)
crit_count = int((df_alerts["severity"] == "CRITICAL").sum())
mean_coh_pct = int(round(df_alerts["coherence"].mean() * 100))

if sector_type == "ipp":
    peak_ndwi = float(df_alerts["ndwi_soil_saturation"].max())
    c1.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">TURBINE TRACK SPAN</div>'
        f'<div class="kpi-value">{max_km:.2f} km</div>'
        f'<div class="kpi-subtext">↑ {total_stns} Stations Monitored</div></div>',
        unsafe_allow_html=True
    )
    c2.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">FOUNDATION BREACHES</div>'
        f'<div class="kpi-value" style="color:{"#ef4444" if crit_count > 0 else "#10b981"};">{crit_count} Critical</div>'
        f'<div class="kpi-subtext">↑ 150m Geotechnical Envelope</div></div>',
        unsafe_allow_html=True
    )
    c3.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">PEAK NDWI MOISTURE</div>'
        f'<div class="kpi-value">{peak_ndwi:+.2f}</div>'
        f'<div class="kpi-subtext">↑ Sentinel-2 L2A Composite</div></div>',
        unsafe_allow_html=True
    )
    c4.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">PLANT RISK POSTURE</div>'
        f'<div class="kpi-value" style="color:{"#ef4444" if crit_count > 0 else "#10b981"};">{"ACTION REQ" if crit_count > 0 else "NOMINAL"}</div>'
        f'<div class="kpi-subtext">↑ {crit_count} Field Audits Triggered</div></div>',
        unsafe_allow_html=True
    )
else:
    c1.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">MONITORED CORRIDOR</div>'
        f'<div class="kpi-value">{max_km:.2f} km</div>'
        f'<div class="kpi-subtext">↑ {total_stns} Towers Monitored</div></div>',
        unsafe_allow_html=True
    )
    c2.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">INSAR SUBSIDENCE</div>'
        f'<div class="kpi-value">{total_stns} Scatterers</div>'
        f'<div class="kpi-subtext">↑ 60m Geotechnical Envelope</div></div>',
        unsafe_allow_html=True
    )
    c3.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">SIGNAL COHERENCE</div>'
        f'<div class="kpi-value">{mean_coh_pct}% Mean</div>'
        f'<div class="kpi-subtext">↑ Persistent Scatterers</div></div>',
        unsafe_allow_html=True
    )
    c4.markdown(
        f'<div class="kpi-card-container"><div class="kpi-label">GRID RISK POSTURE</div>'
        f'<div class="kpi-value" style="color:{"#ef4444" if crit_count > 0 else "#10b981"};">{"ACTION REQ" if crit_count > 0 else "NOMINAL"}</div>'
        f'<div class="kpi-subtext">↑ Work-Orders ({crit_count} Critical)</div></div>',
        unsafe_allow_html=True
    )

st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# 5. MAIN 2-COLUMN SPLIT LAYOUT (Map Left [1.35] | Inspector Right [0.65])
# ------------------------------------------------------------------------------
col_map, col_inspector = st.columns([1.35, 0.65], gap="medium")

# Default Inspector Selection to first CRITICAL station if available
sector_station_key = f"selected_station_{selected_sector_name}"
if sector_station_key not in st.session_state:
    crit_rows = df_alerts[df_alerts["severity"] == "CRITICAL"]
    st.session_state[sector_station_key] = (
        crit_rows.iloc[0]["id"] if not crit_rows.empty else df_alerts.iloc[0]["id"]
    )

# --- LEFT COLUMN: GEOSPATIAL TELEMETRY VIEWPORT ---
with col_map:
    st.markdown("##### Geospatial Telemetry Viewport")

    # --- Basemap raster tile engine (Leaflet XYZ; no WebGL, no Mapbox token) ---
    # Explicit public, key-free tile endpoints guarantee a visible basemap with no
    # watermark (Carto's raster tiles now require an API key and stamp one) and
    # avoid the pitch-black canvas produced by GL-style URLs. Esri uses {z}/{y}/{x};
    # OpenStreetMap uses {z}/{x}/{y} with {s} subdomains (Leaflet default a/b/c).
    BASEMAP_TILES = {
        "Esri Dark Gray Canvas": (
            "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
            "Esri, HERE, Garmin, OpenStreetMap contributors",
        ),
        "Esri World Satellite": (
            "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "Esri, Maxar, Earthstar Geographics, and the GIS User Community",
        ),
        "OpenStreetMap Standard": (
            "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            "&copy; OpenStreetMap contributors",
        ),
    }
    tile_url, tile_attr = BASEMAP_TILES.get(
        basemap_provider, BASEMAP_TILES["Esri Dark Gray Canvas"]
    )

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=int(round(zoom_level)),
        tiles=tile_url,
        attr=tile_attr,
        zoom_control=True,
        control_scale=True,
        prefer_canvas=True,
    )

    # Cyan corridor asset vectors (LineString / MultiLineString -> [lat, lon])
    for path in extract_corridor_paths(corridor_data):
        latlon = [[c[1], c[0]] for c in path["path"]]
        if latlon:
            folium.PolyLine(
                latlon,
                color="#00e5ff",
                weight=4,
                opacity=0.85,
                tooltip=selected_sector_name,
            ).add_to(m)

    # Telemetry scatterers as GeoJSON CircleMarkers so feature properties (id)
    # survive click events for Inspector sync.
    if not df_filtered.empty:
        point_features = []
        for _, r in df_filtered.iterrows():
            point_features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [float(r["lon"]), float(r["lat"])],
                },
                "properties": {
                    "id": str(r["id"]),
                    "asset_id": str(r["asset_id"]),
                    "severity": str(r["severity"]),
                    "station": f"Km {float(r['corridor_km']):.2f}",
                    "metric": str(r["metric"]),
                    "color_hex": str(r["color_hex"]),
                },
            })
        folium.GeoJson(
            {"type": "FeatureCollection", "features": point_features},
            name="Telemetry Scatterers",
            marker=folium.CircleMarker(radius=6, weight=2, fill=True, fill_opacity=0.9),
            style_function=lambda feat: {
                "color": feat["properties"]["color_hex"],
                "fillColor": feat["properties"]["color_hex"],
            },
            tooltip=folium.GeoJsonTooltip(
                fields=["id", "asset_id", "severity", "station", "metric"],
                aliases=["ID", "Asset", "Severity", "Station", "Metric"],
            ),
        ).add_to(m)

    map_out = st_folium(
        m,
        height=520,
        use_container_width=True,
        returned_objects=["last_clicked"],
        key=f"folium_{selected_sector_name}",
    )

    # Sync map click selection directly to Inspector
    try:
        last_clicked = map_out.get("last_clicked") if isinstance(map_out, dict) else None
        if isinstance(last_clicked, dict):
            clicked_id = (last_clicked.get("properties") or {}).get("id")
            if clicked_id and clicked_id in set(df_alerts["id"]):
                st.session_state[sector_station_key] = clicked_id
    except Exception:
        pass

# --- RIGHT COLUMN: FUSED STRUCTURAL / GEOTECHNICAL TELEMETRY INSPECTOR ---
with col_inspector:
    st.markdown(
        "##### Structural Telemetry Inspector"
        if sector_type == "utility"
        else "##### Geotechnical Telemetry Inspector"
    )

    # Prioritize critical/warning alerts first in dropdown for intuitive pitching
    sev_rank = {"CRITICAL": 0, "WARNING": 1, "NOMINAL": 2}
    df_picker = (df_filtered if not df_filtered.empty else df_alerts).copy()
    df_picker["_rank"] = df_picker["severity"].map(sev_rank).fillna(3)
    df_picker = df_picker.sort_values(["_rank", "corridor_km"], kind="mergesort")

    picker_ids = df_picker["id"].tolist()
    picker_labels = (df_picker["id"] + " — " + df_picker["asset_id"]).tolist()

    current_id = st.session_state.get(sector_station_key, picker_ids[0])
    if current_id not in picker_ids:
        current_id = picker_ids[0]

    selected_station_str = st.selectbox(
        "Select station scatterer",
        options=picker_labels,
        index=picker_ids.index(current_id),
        key=f"station_picker_{selected_sector_name}",
        label_visibility="collapsed"
    )
    selected_id = selected_station_str.split(" — ")[0]
    st.session_state[sector_station_key] = selected_id

    station_row = df_alerts[df_alerts["id"] == selected_id].iloc[0]
    sev = str(station_row["severity"])
    badge_class = f"badge-{sev.lower()}"
    c_code = "#ef4444" if sev == "CRITICAL" else ("#f59e0b" if sev == "WARNING" else "#10b981")

    st.markdown(f"""
    <div class="inspector-card">
        <span class="{badge_class}">[{sev}]</span> <b>{station_row['id']}</b> — {station_row['asset_id']}<br/>
        <span style="color:#64748b; font-size:0.75rem;">{station_row['hazard_type']} &bull; KM {float(station_row['corridor_km']):.2f} Stationing</span>
    </div>
    """, unsafe_allow_html=True)

    # Fused HTML 4-Metric Flex Bar (InSAR Shift + NDWI Soil + NDMI Stress + Coherence)
    disp_v = float(station_row["numeric_val"])
    ndwi_v = float(station_row["ndwi_soil_saturation"])
    ndmi_v = float(station_row["ndmi_moisture_index"])
    coh_v = float(station_row["coherence"])

    st.markdown(f"""
    <div class="inspector-metrics-bar">
        <div class="inspector-metric-unit">
            <div class="inspector-metric-label">INSAR SHIFT</div>
            <div class="inspector-metric-val" style="color:{c_code};">{disp_v:+.1f} mm</div>
        </div>
        <div class="inspector-metric-unit">
            <div class="inspector-metric-label">NDWI SOIL</div>
            <div class="inspector-metric-val" style="color:{c_code};">{ndwi_v:+.2f}</div>
        </div>
        <div class="inspector-metric-unit">
            <div class="inspector-metric-label">NDMI STRESS</div>
            <div class="inspector-metric-val">{ndmi_v:+.2f}</div>
        </div>
        <div class="inspector-metric-unit">
            <div class="inspector-metric-label">COHERENCE</div>
            <div class="inspector-metric-val">{int(round(coh_v * 100))}%</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Right-of-Way Offset Gauge
    offset_val = float(station_row["dist_to_centerline_m"])
    max_env = 150.0 if sector_type == "ipp" else 60.0
    gauge_pct = min(100.0, max(10.0, (offset_val / max_env) * 100.0))
    st.markdown(
        f"<div style='font-size:0.75rem; color:#94a3b8;'>"
        f"<b>RIGHT-OF-WAY OFFSET PROFILE:</b> <span style='color:#38bdf8;'>+{offset_val:.1f}m from Centerline</span>"
        f"</div>"
        f"<div class='row-gauge-track'>"
        f"<div class='row-gauge-fill' style='width:{gauge_pct:.0f}%; background-color:{c_code};'></div>"
        f"</div>",
        unsafe_allow_html=True
    )

    # Time-Series Sparkline Plot
    fig, ax = plt.subplots(figsize=(5, 1.25), dpi=150)
    fig.patch.set_facecolor("#111827")
    ax.set_facecolor("#111827")

    trend_dates = station_row.get("trend_dates")
    trend_vals = station_row.get("trend_values")

    if isinstance(trend_dates, list) and isinstance(trend_vals, list) and len(trend_dates) == len(trend_vals) and len(trend_vals) > 0:
        ax.plot(trend_dates, trend_vals, color=c_code, linewidth=1.6, marker="o", markersize=3.2)
    else:
        months = ["May", "Jun", "Jul", "Aug", "Sep", "Oct"]
        y_vals = np.linspace(0, disp_v, 6)
        ax.plot(months, y_vals, color=c_code, linewidth=1.6, marker="o", markersize=3.2)

    ax.axhline(0, color="#475569", linestyle="--", linewidth=0.8)
    ax.tick_params(colors="#64748b", labelsize=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")
    plt.tight_layout()
    st.pyplot(fig, width="stretch", alt=f"InSAR displacement sparkline for {selected_id}")
    plt.close(fig)

    rec_text = station_row["recommendation"]
    st.markdown(f"""
    <div class="directive-box">
        <b style="color:#38bdf8;">MAINTENANCE ACTION DIRECTIVE:</b><br/>
        {rec_text}
    </div>
    """, unsafe_allow_html=True)

    # Dual Equal-Width Action Buttons
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        csv_data = df_filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "EXPORT CSV QUEUE",
            data=csv_data,
            file_name=f"Claro_WorkOrders_{sector_type}.csv",
            mime="text/csv",
            width="stretch",
            key="btn_export_csv"
        )
    with col_b2:
        pdf_payload = generate_executive_advisory_pdf(station_row, selected_sector_name)
        st.download_button(
            "DOWNLOAD PDF ADVISORY",
            data=pdf_payload,
            file_name=f"Claro_Advisory_{selected_id}.pdf",
            mime="application/pdf",
            width="stretch",
            key="btn_download_pdf"
        )

# ------------------------------------------------------------------------------
# 6. EXPANDABLE TELEMETRY TABLE
# ------------------------------------------------------------------------------
with st.expander(f"Browse Sector Telemetry Records ({len(df_filtered)} Active)"):
    display_cols = ["id", "asset_id", "corridor_km", "hazard_type", "severity", "metric", "recommendation"]
    df_disp = df_filtered[[c for c in display_cols if c in df_filtered.columns]]
    st.dataframe(
        df_disp,
        width="stretch",
        height=220,
        hide_index=True,
        alt=f"Sector telemetry records for {selected_sector_name}"
    )
