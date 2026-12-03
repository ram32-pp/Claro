# Getting Started

<cite>
**Referenced Files in This Document**
- [requirements.txt](file://requirements.txt)
- [runtime.txt](file://runtime.txt)
- [.streamlit/config.toml](file://.streamlit/config.toml)
- [app.py](file://app.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [data/alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [data/alerts_dhabeji.geojson](file://data/alerts_dhabeji.geojson)
- [data/alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
- [data/corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [data/corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [data/jhimpir_iip_asset.geojson](file://data/jhimpir_iip_asset.geojson)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This guide helps you install, configure, and run the Claro platform for the first time. Claro is a Streamlit-based dashboard that visualizes infrastructure telemetry, sector corridors, and alert records stored as GeoJSON files. It can optionally integrate with Google Earth Engine through its processing scripts to harmonize Sentinel-2 optical data, but the main dashboard itself runs locally using pregenerated datasets under `data/`.

Key goals:
- Set up Python 3.11+ with the required dependencies.
- Configure Streamlit and the dark theme.
- Prepare satellite data availability and network access for optional cloud processing.
- Launch the first dashboard instance.
- Select a monitoring sector and interpret initial alerts.
- Troubleshoot common installation and authentication issues.

## Project Structure
Claro is organized around a single Streamlit application, supporting scripts for geospatial processing, and a `data/` folder containing corridor geometries and alert records.

```mermaid
graph TB
App["Streamlit Application<br/>app.py"] --> DataAlerts["Alert GeoJSON Files<br/>data/alerts_*.geojson"]
App --> DataCorridors["Corridor GeoJSON Files<br/>data/corridor_*.geojson"]
App --> PyDeck["PyDeck Map Layer"]
App --> Inspector["Inspector Panel"]
Scripts["Processing Scripts<br/>scripts/*.py"] --> GEE["Google Earth Engine Pipeline"]
Scripts --> DataAssets["Generated Assets<br/>data/jhimpir_*_asset.geojson"]
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-408](file://app.py#L304-L408)
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)

The repository includes:
- A Streamlit entry point at `app.py`.
- A dependency manifest at `requirements.txt`.
- A runtime target at `runtime.txt`.
- Streamlit theme configuration under `.streamlit/config.toml`.
- Processing scripts under `scripts/`, including a Google Earth Engine pipeline.
- Sample datasets under `data/`.

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Core Components
- Streamlit application: Provides the interactive dashboard, sector selection, layer filters, severity filtering, map visualization, inspector panel, CSV export, and PDF advisory generation.
- Sector catalog: Maps user-facing sector names to corridor and alert GeoJSON paths.
- Data ingestion: Loads and caches GeoJSON files, normalizes features into a DataFrame, and applies sensor and severity filters.
- Visualization: Uses PyDeck for map layers and Matplotlib for sparkline plots.
- Optional processing scripts: Provide Google Earth Engine integration for optical index computation and asset synthesis.

Practical implications:
- The dashboard depends on valid GeoJSON files in `data/`.
- Sector selection drives which corridor and alert dataset are loaded.
- Sensor layer toggles control whether InSAR or Optical-derived alerts are shown.
- Severity multiselect controls which alert categories appear in the inspector and table.

**Section sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
At runtime, the Streamlit app reads sector metadata, resolves file paths, loads GeoJSON datasets, builds a filtered DataFrame, renders a PyDeck map, and presents an inspector panel with metrics, trend visualization, and export actions.

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit Runtime"
participant App as "app.py"
participant Filesystem as "data/*.geojson"
participant PyDeck as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>Streamlit : Launch streamlit run app.py
Streamlit->>App : Initialize page config and theme
App->>Filesystem : Resolve corridor and alerts paths
Filesystem-->>App : Return resolved GeoJSON paths
App->>Filesystem : Load alerts GeoJSON
Filesystem-->>App : Alerts feature collection
App->>App : Normalize features to DataFrame
App->>App : Apply sensor and severity filters
App->>PyDeck : Render PathLayer and ScatterplotLayer
PyDeck-->>User : Display map with telemetry points
User->>Inspector : Select station by click or dropdown
Inspector-->>User : Show metrics, trend plot, directive, exports
```

**Diagram sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Installation and Environment Setup
- Python version: Use Python 3.11 or newer. The repository targets Python 3.11, 3.12, and 3.14 LTS compatibility, while `runtime.txt` pins Python 3.11.
- Dependencies: Install from `requirements.txt`. This includes Streamlit, PyDeck, Matplotlib, Folium, Plotly, GeoPandas, Rasterio, NumPy, Pandas, and Shapely.
- Virtual environment: Create an isolated environment to avoid conflicts with system packages.
- Network access: Required only if running Google Earth Engine processing scripts; local dashboard execution uses local GeoJSON files.

Recommended steps:
1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies using the requirements file.
3. Verify that Streamlit launches without import errors.
4. Confirm that GeoJSON files exist under `data/`.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)

### Streamlit Configuration
The Streamlit theme is configured under `.streamlit/config.toml`. It sets a dark base theme, primary color, background colors, text color, border color, sidebar border visibility, padding, and fonts.

Key behaviors:
- Dark theme improves contrast for telemetry dashboards.
- Fonts include Inter for UI text and JetBrains Mono for code-like values.
- Sidebar borders and padding are tuned for compact, professional layouts.

You can adjust these settings to match your organization’s branding or accessibility needs.

**Section sources**
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Running the First Dashboard Instance
To launch Claro:
1. Open a terminal in the repository root.
2. Activate your Python environment.
3. Run the Streamlit application.
4. Wait for the local URL to open in your browser.

What happens at startup:
- Page title and layout are configured.
- Sector catalog is loaded.
- Default sector is selected.
- Corridor and alert GeoJSON paths are resolved.
- If alerts are missing, the app displays an error and stops.
- If alerts contain zero features, the app displays an error and stops.
- Otherwise, the map and inspector render with default filters.

Expected outputs:
- A dark-themed dashboard with KPI cards.
- A PyDeck map showing corridor paths and telemetry scatter points.
- An inspector panel with severity badge, fused metrics, right-of-way offset gauge, trend sparkline, maintenance directive, and export buttons.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

### Selecting a Sector and Interpreting Initial Alerts
Sector selection:
- Use the “Monitoring sector” dropdown in the sidebar.
- Available sectors include utility grid lines and an IPP wind corridor.
- Each sector maps to specific corridor and alert GeoJSON files.

Layer filters:
- Toggle “Sentinel-1 InSAR (Geotech)” to show InSAR-derived alerts.
- Toggle “Sentinel-2 Optical (RoW Canopy)” to show optical-derived alerts.

Severity filter:
- Choose one or more of CRITICAL, WARNING, NOMINAL.
- If no severity is selected, the filtered view becomes empty.

Interpreting alerts:
- Map points represent telemetry stations with color-coded severity.
- Hover tooltips show ID, asset name, severity, stationing, and metric value.
- Inspector panel shows fused metrics:
  - InSAR shift in millimeters.
  - NDWI soil saturation index.
  - NDMI moisture stress index.
  - Coherence percentage.
- Right-of-way offset gauge indicates distance from centerline relative to sector-specific envelopes.
- Trend sparkline visualizes displacement over time when available.
- Maintenance directive provides actionable guidance per station.
- Export options include CSV work orders and a PDF executive advisory.

**Section sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

### Google Earth Engine API Access
Google Earth Engine integration is provided by the processing scripts rather than the main dashboard. The script validates dependencies, attempts to initialize Earth Engine, supports Colab-native authentication, and falls back to synthetic mode when credentials are unavailable.

Setup checklist:
- Ensure `earthengine-api` is installed if you plan to run the multispectral audit script.
- Authenticate Earth Engine once using your Google account.
- Optionally set the project ID via environment variables.
- For headless environments, prefer service accounts or CI-friendly auth flows.

Behavioral notes:
- If `earthengine-api` is missing, the script prints a notice and proceeds in synthetic mode.
- If authentication fails, the script logs warnings and activates deterministic analytical fallbacks.
- The dashboard itself does not require Earth Engine credentials to visualize local GeoJSON datasets.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:31-51](file://scripts/jhimpir_multispectral_audit.py#L31-L51)
- [scripts/jhimpir_multispectral_audit.py:60-125](file://scripts/jhimpir_multispectral_audit.py#L60-L125)

### Prerequisites for Satellite Data and Cloud Processing
- Local dashboard usage: Requires only local GeoJSON files under `data/`. No cloud connectivity is necessary.
- Optional cloud processing: Requires:
  - Internet access to Google Earth Engine services.
  - Valid Earth Engine credentials.
  - Adequate permissions for the selected Earth Engine project.
  - Availability of Sentinel-2 Harmonized imagery within the requested date range.

Data availability considerations:
- If the requested date window has no scenes, the processing script may fall back to an alternate baseline season.
- Cloud masking and QA/SCL filters reduce contaminated pixels before computing indices.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:256-325](file://scripts/jhimpir_multispectral_audit.py#L256-L325)

## Dependency Analysis
Claro’s runtime dependencies are declared in `requirements.txt`. The Streamlit app imports Streamlit, NumPy, Pandas, PyDeck, and Matplotlib. Processing scripts add Earth Engine, GeoPandas, Rasterio, Shapely, and PyProj.

```mermaid
graph LR
Requirements["requirements.txt"] --> Streamlit["streamlit"]
Requirements --> PyDeck["pydeck"]
Requirements --> Matplotlib["matplotlib"]
Requirements --> Folium["folium"]
Requirements --> StreamlitFolium["streamlit-folium"]
Requirements --> Plotly["plotly"]
Requirements --> GeoPandas["geopandas"]
Requirements --> Rasterio["rasterio"]
Requirements --> NumPy["numpy"]
Requirements --> Pandas["pandas"]
Requirements --> Shapely["shapely"]
App["app.py"] --> Streamlit
App --> NumPy
App --> Pandas
App --> PyDeck
App --> Matplotlib
Scripts["scripts/jhimpir_multispectral_audit.py"] --> EE["earthengine-api"]
Scripts --> GeoPandas
Scripts --> Rasterio
Scripts --> Shapely
Scripts --> PyProj["pyproj"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/jhimpir_multispectral_audit.py:53-58](file://scripts/jhimpir_multispectral_audit.py#L53-L58)
- [scripts/jhimpir_multispectral_audit.py:60-66](file://scripts/jhimpir_multispectral_audit.py#L60-L66)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/jhimpir_multispectral_audit.py:53-66](file://scripts/jhimpir_multispectral_audit.py#L53-L66)

## Performance Considerations
- Caching: The app uses Streamlit’s data caching for GeoJSON loading and DataFrame building. Cache keys include file modification times to avoid stale reads.
- Filtering: Sensor and severity filters reduce the number of rendered map points and inspector rows.
- Map rendering: PyDeck renders vector layers efficiently; keep the number of active alerts reasonable for smooth interaction.
- Exports: CSV and PDF generation occur on demand; large datasets may increase response time.

Recommendations:
- Keep alert datasets focused on the selected sector.
- Use severity filters to limit inspector workload.
- Avoid unnecessary reruns by minimizing sidebar changes during analysis.

**Section sources**
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:767-788](file://app.py#L767-L788)

## Troubleshooting Guide

### Missing Geospatial Libraries
Symptoms:
- Import errors for GeoPandas, Rasterio, Shapely, or related libraries.
- Processing scripts fail to load vector assets or compute indices.

Resolution:
- Ensure all packages listed in `requirements.txt` are installed.
- Reinstall dependencies in a clean virtual environment.
- On some systems, ensure system-level geospatial libraries are available for Rasterio and GDAL-backed packages.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:31-51](file://scripts/jhimpir_multispectral_audit.py#L31-L51)

### PyDeck Compatibility Problems
Symptoms:
- Blank map canvas or black tiles.
- Errors when initializing PyDeck layers.

Resolution:
- Use a compatible Streamlit and PyDeck version as specified in `requirements.txt`.
- Avoid passing raw Mapbox GL style URLs unless you have a valid token; the app intentionally relies on Streamlit’s Carto provider with `map_style=None`.
- Upgrade Streamlit and PyDeck together to avoid mismatched APIs.

**Section sources**
- [requirements.txt:3-4](file://requirements.txt#L3-L4)
- [app.py:608-616](file://app.py#L608-L616)

### GEE Authentication Errors
Symptoms:
- Earth Engine initialization fails.
- Scripts print warnings about authentication unfulfilled.
- Processing falls back to synthetic mode.

Resolution:
- Install `earthengine-api`.
- Authenticate Earth Engine interactively or use Colab-native authentication where supported.
- Set the project ID via environment variables if needed.
- For headless environments, configure service account credentials according to Google Cloud best practices.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:60-125](file://scripts/jhimpir_multispectral_audit.py#L60-L125)

### Missing Dataset Files
Symptoms:
- Error message indicating missing dataset file.
- App stops after displaying the error.

Resolution:
- Ensure the selected sector’s alert GeoJSON exists under `data/`.
- Verify that the file contains at least one feature.
- If working with the Jhimpir IPP sector, confirm either `jhimpir_ipp_asset.geojson` or the fallback `jhimpir_iip_asset.geojson` is present.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:304-315](file://app.py#L304-L315)

### Empty Alert Features
Symptoms:
- Error message indicating zero alert features.
- Inspector and table remain empty.

Resolution:
- Regenerate or replace the alert GeoJSON with valid features.
- Check that severity and sensor filters are enabled.
- Validate that the GeoJSON structure includes `features` with coordinates and properties.

**Section sources**
- [app.py:461-463](file://app.py#L461-L463)
- [app.py:325-388](file://app.py#L325-L388)

### Network Connectivity Issues
Symptoms:
- Cloud processing scripts cannot reach Google Earth Engine.
- Imagery queries return zero scenes or timeout.

Resolution:
- Verify internet connectivity.
- Confirm Earth Engine quotas and permissions.
- Adjust date windows to periods with known scene availability.
- Use the script’s fallback baseline season when the primary window is empty.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:288-325](file://scripts/jhimpir_multispectral_audit.py#L288-L325)

## Conclusion
Claro provides a practical, data-driven dashboard for infrastructure diagnostics. You can run it locally using pregenerated GeoJSON datasets, select a monitoring sector, filter alerts by sensor and severity, and interpret fused telemetry metrics. Optional Google Earth Engine processing enables advanced optical index computation when authenticated and connected. By following this guide, you should be able to install the environment, configure Streamlit, troubleshoot common issues, and launch your first dashboard instance confidently.

## Appendices

### Quick Start Checklist
- Create and activate Python 3.11+.
- Install dependencies from `requirements.txt`.
- Verify Streamlit theme configuration under `.streamlit/config.toml`.
- Confirm GeoJSON files exist under `data/`.
- Launch the Streamlit application.
- Select a monitoring sector.
- Toggle sensor layers and severity filters.
- Inspect telemetry metrics and export reports.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-788](file://app.py#L558-L788)