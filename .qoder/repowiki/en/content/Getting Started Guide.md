# Getting Started Guide

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [.streamlit/config.toml](file://.streamlit/config.toml)
- [runtime.txt](file://runtime.txt)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [data/corridor.geojson](file://data/corridor.geojson)
- [data/alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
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

## Introduction
This guide helps you install, configure, and run the Claro platform locally or in production. It covers environment setup, dependency installation, Streamlit configuration, running the app, navigating the interface, and performing basic monitoring tasks. It also explains how data processing scripts and geospatial data files relate to the application, and provides troubleshooting tips for common issues such as missing dependencies, Google Earth Engine authentication, and file path resolution.

## Project Structure
Claro is a Streamlit-based interactive dashboard that visualizes geospatial telemetry from infrastructure corridors. The core entry point is the Streamlit app; supporting scripts process satellite data into GeoJSON alerts consumed by the app.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Sector Catalog & Filters<br/>Sidebar UI"]
A --> C["Data Ingestion<br/>GeoJSON Loaders"]
A --> D["Geospatial Viewport<br/>PyDeck Map"]
A --> E["Inspector Panel<br/>Metrics & Actions"]
C --> F["Corridor GeoJSON<br/>data/corridor*.geojson"]
C --> G["Alerts GeoJSON<br/>data/alerts_*.geojson"]
H["Optical Pipeline<br/>scripts/process_optical.py"] --> G
I["Radar Pipeline<br/>scripts/process_radar.py"] --> G
J["Standardizer<br/>standardize_alerts.py"] --> G
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)

## Core Components
- Streamlit application (app.py): UI, sector selection, layer filters, severity filtering, map visualization, inspector panel, CSV/PDF export.
- Data processing pipelines:
  - Optical pipeline (scripts/process_optical.py): Sentinel-2 dual-season analysis via Google Earth Engine.
  - Radar pipeline (scripts/process_radar.py): Sentinel-1 InSAR displacement with APS correction.
  - Standardizer (standardize_alerts.py): Normalizes alert features into a unified schema.
- Geospatial datasets:
  - Corridors: data/corridor*.geojson
  - Alerts: data/alerts_*.geojson
- Configuration:
  - Streamlit theme and colors in .streamlit/config.toml
  - Python runtime version in runtime.txt
  - Dependencies in requirements.txt

Key responsibilities:
- Sector catalog maps each monitoring sector to corridor and alerts files.
- File resolution logic handles multiple candidate paths and fallbacks.
- Data loaders cache results keyed by file modification time to avoid stale reads.
- Inspector computes metrics, trend sparklines, and generates advisory PDFs.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Architecture Overview
The app loads sector-specific corridor and alerts GeoJSON files, normalizes them into a DataFrame, and renders an interactive PyDeck map alongside an inspector panel. Users can filter layers and severity, select stations, view fused metrics, and export work orders or executive advisories.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App (app.py)"
participant FS as "File System"
participant Loader as "GeoJSON Loader"
participant Map as "PyDeck Map"
participant Export as "CSV/PDF Export"
User->>App : Open app
App->>FS : Resolve corridor/alerts paths
FS-->>App : Resolved paths
App->>Loader : Load GeoJSON (cached by mtime)
Loader-->>App : FeatureCollection
App->>App : Normalize to DataFrame, apply filters
App->>Map : Render layers (corridor + scatter)
User->>Map : Click station
Map-->>App : Selected station id
App->>App : Update inspector metrics & sparkline
User->>Export : Download CSV / PDF
Export-->>User : File download
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Environment Setup and Installation
- Python version: Use Python 3.11 as specified by runtime.txt.
- Install dependencies from requirements.txt.
- Configure Streamlit theme and colors in .streamlit/config.toml.

Steps:
1. Ensure Python 3.11 is installed.
2. Create a virtual environment and activate it.
3. Install dependencies:
   - pip install -r requirements.txt
4. Verify Streamlit configuration:
   - .streamlit/config.toml sets dark theme and custom colors.
5. Optional: For optical pipeline, ensure Google Earth Engine credentials are configured if you plan to run scripts/process_optical.py.

Notes:
- requirements.txt pins minimum versions for Streamlit, pydeck, matplotlib, folium, streamlit-folium, plotly, geopandas, rasterio, numpy, pandas, shapely.
- runtime.txt specifies python-3.11 for deployment environments.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)

### Running the Application
Run the Streamlit app from the repository root:
- streamlit run app.py

What happens on startup:
- Page config and CSS overrides are applied.
- Sidebar shows sector selector, layer filters, severity multiselect, and ROI simulator.
- Sector catalog resolves corridor and alerts file paths with fallbacks.
- GeoJSON files are loaded and normalized into a DataFrame.
- PyDeck map renders corridor paths and telemetry points.
- Inspector panel displays selected station metrics, trend sparkline, and action buttons.

Basic navigation:
- Select a monitoring sector in the sidebar.
- Toggle InSAR and Optical layers.
- Filter by severity levels.
- Click a point on the map or choose a station in the inspector dropdown.
- Review fused metrics and recommendations.
- Export filtered queue as CSV or download a PDF advisory for the selected station.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:255-300](file://app.py#L255-L300)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

### Data Processing Scripts and Geospatial Files
- Optical pipeline (scripts/process_optical.py):
  - Uses Google Earth Engine to analyze Sentinel-2 imagery across two seasons.
  - Outputs alerts GeoJSON to data/optical_alerts.geojson.
  - Requires earthengine-api and authenticated session.
- Radar pipeline (scripts/process_radar.py):
  - Reads corridor GeoJSON and radar rasters (displacement and coherence).
  - Applies Atmospheric Phase Screen removal and LOS-to-vertical decomposition.
  - Outputs alerts GeoJSON to data/radar_alerts.geojson.
- Standardizer (standardize_alerts.py):
  - Normalizes multispectral alerts into a unified schema.
  - Writes standardized alerts to data/alerts_jhimpir.geojson.

Relationships:
- app.py expects corridor and alerts GeoJSON files under data/.
- Sector catalog maps sectors to specific corridor and alerts files.
- Processing scripts generate or update alerts consumed by the app.

```mermaid
flowchart TD
Start(["Start"]) --> Opt["Run Optical Pipeline<br/>scripts/process_optical.py"]
Start --> Rad["Run Radar Pipeline<br/>scripts/process_radar.py"]
Start --> Std["Run Standardizer<br/>standardize_alerts.py"]
Opt --> OutOpt["data/optical_alerts.geojson"]
Rad --> OutRad["data/radar_alerts.geojson"]
Std --> OutStd["data/alerts_jhimpir.geojson"]
OutOpt --> AppLoad["App loads alerts via sector catalog"]
OutRad --> AppLoad
OutStd --> AppLoad
AppLoad --> End(["Dashboard Ready"])
```

**Diagram sources**
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [data/corridor.geojson:1-200](file://data/corridor.geojson#L1-L200)
- [data/alerts_jhimpir.geojson:1-200](file://data/alerts_jhimpir.geojson#L1-L200)

### Configuration Options and Environment Variables
- Streamlit theme and colors:
  - .streamlit/config.toml defines base theme, primary/secondary colors, background, text color, border color, font families, and padding.
- Runtime version:
  - runtime.txt pins Python 3.11 for consistent deployments.
- Dependencies:
  - requirements.txt lists required packages and minimum versions.

Environment variables:
- The application does not read explicit environment variables at runtime.
- Google Earth Engine authentication is handled within scripts/process_optical.py when initializing the EE session.

Deployment considerations:
- Ensure all dependencies are installed in the target environment.
- Confirm .streamlit/config.toml is present so theme settings apply.
- Provide valid corridor and alerts GeoJSON files under data/ for the selected sector.

**Section sources**
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)

### Basic Monitoring Tasks
- Select a sector and toggle layers to visualize InSAR and Optical detections.
- Apply severity filters to focus on critical or warning events.
- Inspect a station’s fused metrics: InSAR shift, NDWI soil saturation, NDMI stress, and coherence.
- Review right-of-way offset profile and trend sparkline.
- Export filtered work orders as CSV or download a PDF advisory for the selected station.

These tasks are implemented in the app’s main layout and inspector sections.

**Section sources**
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
Claro depends on:
- Streamlit ecosystem for UI and interactivity.
- Geospatial libraries for reading and manipulating GeoJSON and raster data.
- Visualization libraries for charts and maps.
- Optional Google Earth Engine API for optical processing.

```mermaid
graph LR
App["app.py"] --> ST["streamlit"]
App --> PDK["pydeck"]
App --> MPL["matplotlib"]
App --> GEO["geopandas"]
App --> NP["numpy"]
App --> PD["pandas"]
App --> SHP["shapely"]
App --> RST["rasterio"]
App --> FL["folium"]
App --> SF["streamlit-folium"]
App --> PL["plotly"]
Opt["scripts/process_optical.py"] --> EE["earthengine-api (optional)"]
Rad["scripts/process_radar.py"] --> RST
Rad --> GEO
Rad --> NP
Std["standardize_alerts.py"] --> JSON["json"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Data caching:
  - GeoJSON loading is cached using file modification time to prevent stale reads.
- Filtering:
  - Layer and severity masks reduce dataset size before rendering.
- Rendering:
  - PyDeck uses efficient WebGL-backed layers for large point sets.
- Export:
  - CSV and PDF generation are lightweight but should be used judiciously for large datasets.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:

- Missing dependencies:
  - Symptom: Import errors when running the app or scripts.
  - Resolution: Install dependencies from requirements.txt in your Python 3.11 environment.

- Google Earth Engine authentication:
  - Symptom: Optical pipeline fails to initialize or authenticate.
  - Resolution: Ensure earthengine-api is installed and authenticate the session before running scripts/process_optical.py. The script attempts initialization and falls back to authentication if needed.

- File path resolution:
  - Symptom: App reports missing dataset file or empty dataset.
  - Resolution: Ensure corridor and alerts GeoJSON files exist under data/. The app resolves paths with fallbacks and checks for non-empty files. If alerts are missing, run the relevant processing script to generate alerts.

- Empty alerts:
  - Symptom: Dataset contains zero alert features.
  - Resolution: Run standardize_alerts.py or the radar/optical pipelines to populate alerts.

- Theme not applied:
  - Symptom: Colors do not match expected theme.
  - Resolution: Verify .streamlit/config.toml exists and contains theme settings.

- Runtime mismatch:
  - Symptom: Deployment environment uses different Python version.
  - Resolution: Align with runtime.txt (Python 3.11) and reinstall dependencies.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Conclusion
You now have the steps to set up Claro, run the Streamlit app, navigate its interface, and perform basic monitoring tasks. You also understand how data processing scripts feed the dashboard and how to resolve common setup issues. For production deployments, pin Python 3.11, install dependencies, configure Streamlit theme, and ensure valid geospatial datasets are available for each sector.