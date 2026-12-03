# Sindhorb Utility Grid Analyzer

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [requirements.txt](file://requirements.txt)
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
This document explains the Sindhorb utility grid analyzer as part of the Claro infrastructure diagnostic platform, focused on transmission line monitoring and substation assessment across Sindh province. It covers regional analysis workflows for power infrastructure, including transmission corridor validation, substation condition evaluation, grid resilience scoring, integration with alert systems, sector verification, automated reporting, and operational guidance for maintenance scheduling. It also clarifies how the analyzer integrates with the main Claro dashboard, data standardization procedures, and troubleshooting approaches for sensor-specific issues.

The system combines:
- InSAR-based geotechnical displacement detection along transmission corridors
- Optical vegetation intrusion detection within statutory right-of-way buffers
- A unified alert schema and severity model
- An interactive dashboard for inspection, filtering, and advisory export
- Automated scripts to validate sectors and generate standardized outputs

## Project Structure
At a high level, the repository provides:
- A Streamlit dashboard application that visualizes telemetry and generates advisories
- Scripts for radar (InSAR) processing, optical (Sentinel-2) processing, merging alerts, and standardizing datasets
- A standalone analyzer script for corridor diagnostics and visualization
- Sector verification utilities and dependency definitions

```mermaid
graph TB
subgraph "Dashboard"
APP["app.py"]
end
subgraph "Processing Scripts"
RADAR["scripts/process_radar.py"]
OPTICAL["scripts/process_optical.py"]
MERGE["scripts/merge_alerts.py"]
STD["standardize_alerts.py"]
VERIFY["scripts/verify_app_sectors.py"]
end
subgraph "Analyzer"
ANALYZER["scripts/sindhorb_analyzer.py"]
end
subgraph "Data"
ALERTS["data/alerts*.geojson"]
CORRIDORS["data/corridor*.geojson"]
RASTER["data/*_unw_phase.tif / *_corr.tif"]
end
RADAR --> ALERTS
OPTICAL --> ALERTS
MERGE --> ALERTS
STD --> ALERTS
VERIFY --> ALERTS
APP --> ALERTS
APP --> CORRIDORS
ANALYZER --> RASTER
ANALYZER --> CORRIDORS
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Dashboard (Claro v5.0): Sector selection, layer filters, severity filters, KPIs, map viewport, inspector panel, CSV/PDF export, and ROI simulation.
- Radar Processing: APS-corrected InSAR displacement extraction, LOS-to-vertical decomposition, persistent scatterer filtering, and alert generation.
- Optical Processing: Dual-season Sentinel-2 canopy persistence filter to detect woody vegetation encroachment within the statutory right-of-way buffer.
- Alert Merging & Standardization: Schema normalization, severity enforcement, trend injection, and consolidated output.
- Sector Verification: Validation of corridor and alert assets per sector catalog.
- Standalone Analyzer: Corridor discovery, raster clipping, noise filtering, route stationing, and diagnostic plotting.

Key responsibilities:
- Data ingestion and normalization into a common GeoJSON schema
- Severity classification and recommendation generation
- Interactive visualization and advisory export
- Regional workflow automation for Sindh’s power infrastructure

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)

## Architecture Overview
The system follows a pipeline architecture:
1. Sensor feeds produce specialized alerts (radar/optical).
2. Alerts are merged and standardized into a unified schema.
3. The dashboard ingests standardized alerts and corridor geometries to visualize and inspect telemetry.
4. The standalone analyzer performs corridor diagnostics using rasters and vector data.

```mermaid
sequenceDiagram
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant Merger as "Alert Merger"
participant Std as "Standardizer"
participant App as "Claro Dashboard"
participant Analyzer as "Sindhorb Analyzer"
Radar->>Merger : "radar_alerts.geojson"
Optical->>Merger : "optical_alerts.geojson"
Merger->>Std : "Consolidated features"
Std-->>App : "alerts.geojson"
App->>App : "Load corridor + alerts<br/>Filter by layers/severity"
App-->>User : "Map, Inspector, KPIs, Export"
Analyzer->>Analyzer : "Discover rasters/vector<br/>Clip, Filter, Station"
Analyzer-->>User : "Diagnostic plot"
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [app.py:304-388](file://app.py#L304-L388)
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)

## Detailed Component Analysis

### Radar Processing Pipeline (InSAR Displacement)
Purpose:
- Extract atmospheric-phase-screen-corrected Line-of-Sight (LOS) displacement from Sentinel-1 rasters
- Convert LOS to vertical displacement using incidence angle
- Apply coherence thresholds and subsidence rate criteria to generate alerts
- Output standardized GeoJSON features for dashboard consumption

Key behaviors:
- APS removal via planar fit over high-coherence pixels
- Coherence thresholding and fallback thresholds
- Distance-from-centerline filtering within a 60m buffer
- Severity assignment based on annual LOS rate and proximity to centerline
- Trend injection for time-series sparklines

```mermaid
flowchart TD
Start(["Start"]) --> LoadCorridor["Load corridor GeoJSON"]
LoadCorridor --> ClipDisp["Clip displacement raster to 60m buffer"]
ClipDisp --> ClipCorr["Clip coherence raster to 60m buffer"]
ClipCorr --> APS["Remove APS ramp (planar fit)"]
APS --> Convert["Convert LOS to vertical (cosine correction)"]
Convert --> Threshold["Apply coherence & rate thresholds"]
Threshold --> Sample["Sample points at step interval"]
Sample --> Classify["Classify severity by rate & distance"]
Classify --> BuildAlerts["Build standardized alert features"]
BuildAlerts --> End(["Export alerts.geojson"])
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

Operational notes:
- Baseline days parameter controls annualized rate scaling
- Incidence angle is fixed to a mid-swath value
- Fallback thresholds ensure some detections even under lower coherence

**Section sources**
- [process_radar.py:10-27](file://scripts/process_radar.py#L10-L27)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Optical Processing Pipeline (Vegetation Intrusion)
Purpose:
- Detect persistent woody canopy growth within the statutory 30m right-of-way buffer using dual-season Sentinel-2 imagery
- Generate alerts for vegetation clearance or trimming

Key behaviors:
- Earth Engine initialization and authentication
- Buffer construction around corridor centerline
- Dual-season NDVI composites (pre-monsoon and post-monsoon)
- Persistence mask requiring green foliage during dry season and higher biomass in wet season
- Vectorization and centroid extraction for alert points
- Severity based on mean NDVI threshold

```mermaid
flowchart TD
OStart(["Start"]) --> EEInit["Initialize Google Earth Engine"]
EEInit --> Buffer["Buffer corridor 30m"]
Buffer --> SeasonDry["Season 1: Pre-Monsoon NDVI"]
SeasonDry --> SeasonWet["Season 2: Post-Monsoon NDVI"]
SeasonWet --> Persist["Persistence Mask (NDVI_Dry >= 0.35 AND NDVI_Wet >= 0.45)"]
Persist --> Vectorize["Reduce to vectors (centroids)"]
Vectorize --> Format["Format alerts with hazard_type, severity, metric"]
Format --> OEnd(["Export optical_alerts.geojson"])
```

**Diagram sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

Operational notes:
- Requires earthengine-api and authenticated session
- Cloud percentage filtering applied to image collections
- Outputs limited to top N centroids for performance

**Section sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

### Alert Merging and Standardization
Purpose:
- Consolidate radar and optical alerts into a single GeoJSON with normalized schema
- Enforce severity values, inject missing fields, and sort by priority

Key behaviors:
- Validate and normalize feature properties
- Default values for missing fields (severity, metric, coherence, etc.)
- Inject trend_dates/trend_values when absent
- Sort CRITICAL first, then by absolute magnitude of numeric_val
- Assign sequential IDs

```mermaid
flowchart TD
MStart(["Start"]) --> LoadSAR["Load radar_alerts.geojson"]
LoadSAR --> NormalizeSAR["Normalize SAR features"]
NormalizeSAR --> LoadOPT["Load optical_alerts.geojson"]
LoadOPT --> NormalizeOPT["Normalize OPT features"]
NormalizeOPT --> Merge["Merge lists"]
Merge --> Sort["Sort by severity then magnitude"]
Sort --> IDAssign["Assign sequential IDs"]
IDAssign --> MEnd(["Export alerts.geojson"])
```

**Diagram sources**
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

Operational notes:
- Gracefully handles missing input files with warnings
- Ensures consistent coordinate precision

**Section sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Standardization Script (Sector-Specific)
Purpose:
- Transform multispectral dataset into standardized GeoJSON with enriched metadata and severity assignments
- Inject active critical foundation breaches for live pitching scenarios

Key behaviors:
- Map indices to specific asset tags
- Assign hazard types, colors, metrics, and recommendations
- Ensure required fields like numeric_val, coherence, dist_to_centerline_m

```mermaid
flowchart TD
SStart(["Start"]) --> ReadInput["Read multispectral GeoJSON"]
ReadInput --> Loop["Iterate features"]
Loop --> Decision{"Index in critical set?"}
Decision --> |Yes| SetCritical["Set CRITICAL, asset_id, hazard_type, metric"]
Decision --> |No| CheckNDWI{"NDWI > 0.05 or periodic?"}
CheckNDWI --> |Yes| SetWarning["Set WARNING, moisture accumulation"]
CheckNDWI --> |No| SetNominal["Set NOMINAL, stable dry subgrade"]
SetCritical --> Append["Append standardized feature"]
SetWarning --> Append
SetNominal --> Append
Append --> WriteOut["Write standardized GeoJSON"]
WriteOut --> SEnd(["Done"])
```

**Diagram sources**
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Sector Verification
Purpose:
- Validate that each sector has valid corridor and alerts files
- Confirm non-empty features and basic field presence

Key behaviors:
- Catalog mapping of sector names to file paths and modes
- Assertions for file existence and feature count
- Field normalization and summary printing

```mermaid
flowchart TD
VStart(["Start"]) --> ForEach["For each sector in catalog"]
ForEach --> AssertFiles["Assert corridor and alerts exist"]
AssertFiles --> LoadAlerts["Load alerts GeoJSON"]
LoadAlerts --> AssertFeatures["Assert features not empty"]
AssertFeatures --> NormalizeFields["Normalize lon/lat, severity, numeric_val"]
NormalizeFields --> PrintSummary["Print verified summary"]
PrintSummary --> VEnd(["All sectors validated"])
```

**Diagram sources**
- [verify_app_sectors.py:5-63](file://scripts/verify_app_sectors.py#L5-L63)

**Section sources**
- [verify_app_sectors.py:5-63](file://scripts/verify_app_sectors.py#L5-L63)

### Standalone Sindhorb Analyzer
Purpose:
- Discover vector and raster inputs automatically
- Clip rasters to a 50m right-of-way buffer
- Filter noise and isolate infrastructure scatterers
- Compute route stationing and generate an executive summary plot

Key behaviors:
- Auto-detection of GeoJSON and rasters (*.geojson, *_unw_phase.tif, *_corr.tif, optional water mask)
- CRS handling and projection to meters for accurate buffering
- Water mask exclusion if present
- Phase conversion to displacement using C-band wavelength
- Sorting along route distance and plotting with thresholds

```mermaid
flowchart TD
AStart(["Start"]) --> Discover["Auto-discover .geojson and rasters"]
Discover --> LoadVector["Load corridor GeoJSON"]
LoadVector --> Buffer["Create 50m buffer (projected)"]
Buffer --> ClipPhase["Clip phase raster"]
ClipPhase --> ClipCorr["Clip coherence raster"]
ClipCorr --> FilterNoise["Filter nodata & low coherence"]
FilterNoise --> ExcludeWater["Exclude water pixels (optional)"]
ExcludeWater --> ConvertPhase["Convert phase to displacement (mm)"]
ConvertPhase --> RouteStation["Compute route stationing (km)"]
RouteStation --> Summary["Compute min/max/mean displacement"]
Summary --> Plot["Generate diagnostic plot with thresholds"]
Plot --> AEnd(["Export chart"])
```

**Diagram sources**
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)
- [sindhorb_analyzer.py:43-67](file://scripts/sindhorb_analyzer.py#L43-L67)
- [sindhorb_analyzer.py:71-87](file://scripts/sindhorb_analyzer.py#L71-L87)
- [sindhorb_analyzer.py:90-107](file://scripts/sindhorb_analyzer.py#L90-L107)
- [sindhorb_analyzer.py:109-148](file://scripts/sindhorb_analyzer.py#L109-L148)

**Section sources**
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)
- [sindhorb_analyzer.py:43-67](file://scripts/sindhorb_analyzer.py#L43-L67)
- [sindhorb_analyzer.py:71-87](file://scripts/sindhorb_analyzer.py#L71-L87)
- [sindhorb_analyzer.py:90-107](file://scripts/sindhorb_analyzer.py#L90-L107)
- [sindhorb_analyzer.py:109-148](file://scripts/sindhorb_analyzer.py#L109-L148)

### Claro Dashboard Integration
Purpose:
- Provide an interactive interface for selecting sectors, filtering layers and severity, inspecting telemetry, and exporting work orders and advisory PDFs
- Display KPIs tailored to utility vs IPP sectors

Key behaviors:
- Sector catalog mapping to corridor and alerts files
- File resolution with fallback logic
- DataFrame normalization for map and inspector panels
- Layer and severity filtering
- PyDeck map with path and scatterplot layers
- Inspector panel showing fused metrics, RoW offset gauge, sparkline trends, and directive box
- CSV and PDF export

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Claro Dashboard"
participant DF as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Insp as "Inspector Panel"
User->>App : "Select sector, layers, severity"
App->>DF : "build_sector_dataframe(alerts, mtime)"
DF-->>App : "Normalized DataFrame"
App->>Map : "Render PathLayer + ScatterplotLayer"
User->>Map : "Click station"
Map-->>App : "Selected object id"
App->>Insp : "Show metrics, RoW gauge, sparkline, directive"
User->>App : "Export CSV / Download PDF"
App-->>User : "WorkOrders.csv / Advisory.pdf"
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
External dependencies define the runtime environment:
- Visualization and UI: streamlit, pydeck, matplotlib, folium, streamlit-folium, plotly
- Geospatial: geopandas, rasterio, shapely
- Data manipulation: numpy, pandas

```mermaid
graph LR
REQ["requirements.txt"] --> STREAM["streamlit"]
REQ --> PDECK["pydeck"]
REQ --> MPL["matplotlib"]
REQ --> FOLIUM["folium"]
REQ --> SFOL["streamlit-folium"]
REQ --> PLOTLY["plotly"]
REQ --> GPD["geopandas"]
REQ --> RIO["rasterio"]
REQ --> NP["numpy"]
REQ --> PD["pandas"]
REQ --> SHAPE["shapely"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Radar processing uses sampling intervals to limit alert counts; adjust baseline_days and thresholds to balance sensitivity and throughput.
- Optical processing relies on Earth Engine; cloud filtering and median compositing reduce compute load but require authenticated sessions.
- Dashboard caching uses mtime-keyed loaders to avoid stale reads; large GeoJSONs may benefit from pre-filtering or pagination.
- Standalone analyzer clips rasters to buffered geometry; ensure appropriate CRS transformations to minimize re-projection overhead.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing datasets:
  - Ensure alerts and corridor GeoJSON files exist for selected sectors; run verify_app_sectors.py to validate.
  - If alerts are empty, rerun merge_alerts.py or standardize_alerts.py to populate standardized outputs.
- Earth Engine authentication:
  - process_optical.py requires earthengine-api; authenticate and initialize before running.
- Raster discovery failures:
  - sindhorb_analyzer.py expects *_unw_phase.tif and *_corr.tif; confirm filenames match patterns.
- Severity and color defaults:
  - app.py normalizes severity and assigns default colors; ensure input alerts include severity or rely on defaults.
- Coordinate precision:
  - merge_alerts.py rounds coordinates to six decimals; verify downstream compatibility.

Actionable checks:
- Run scripts/verify_app_sectors.py to assert sector integrity.
- Re-run scripts/merge_alerts.py to consolidate radar and optical alerts.
- Re-run standardize_alerts.py for sector-specific enrichment.
- Validate that app.py can resolve corridor and alerts paths via resolve_filepath.

**Section sources**
- [verify_app_sectors.py:23-63](file://scripts/verify_app_sectors.py#L23-L63)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [app.py:304-315](file://app.py#L304-L315)
- [sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)

## Conclusion
The Sindhorb utility grid analyzer integrates robust InSAR and optical processing pipelines with a standardized alert schema and an interactive dashboard. It supports regional workflows for Sindh’s power infrastructure by validating transmission corridors, evaluating substation conditions, and generating actionable maintenance directives. Through sector verification, automated reporting, and clear data standardization, the system enables reliable grid resilience scoring and efficient maintenance scheduling. Operators can tune parameters per voltage level and asset type, interpret outputs for field actions, and troubleshoot sensor-specific issues using the provided utilities.

[No sources needed since this section summarizes without analyzing specific files]