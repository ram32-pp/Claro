# Hazard Classification System

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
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
This document explains the automated hazard classification system used for utility grid corridor monitoring. It covers how radar and optical satellite data are standardized into unified severity classifications, how proximity-based risk is assessed relative to transmission infrastructure, and how severity ranking and thresholds are applied across different asset types. The UI integrates zero-truncation design patterns for optimal viewport utilization and supports export formats for field operations teams. Cross-sensor schema consolidation and validation procedures ensure fault tolerance and data integrity when combining multiple satellite sensor feeds.

## Project Structure
The project provides a Streamlit application for interactive visualization and inspection, along with processing scripts that generate standardized alert datasets from radar and optical sensors. A merge script consolidates multi-sensor outputs into a single unified dataset consumed by the UI.

```mermaid
graph TB
subgraph "Data Inputs"
R["Radar Alerts<br/>data/radar_alerts.geojson"]
O["Optical Alerts<br/>data/optical_alerts.geojson"]
M["Multispectral Alerts<br/>data/alerts_jhimpir_multispectral.geojson"]
C["Corridor GeoJSON<br/>data/corridor*.geojson"]
end
subgraph "Processing Scripts"
PR["process_radar.py"]
PO["process_optical.py"]
SA["standardize_alerts.py"]
MA["merge_alerts.py"]
end
subgraph "Unified Output"
U["Unified Alerts<br/>data/alerts.geojson"]
JH["Jhimpir Standardized<br/>data/alerts_jhimpir.geojson"]
end
subgraph "Application"
APP["Streamlit App<br/>app.py"]
end
R --> PR
O --> PO
M --> SA
PR --> U
PO --> U
SA --> JH
U --> APP
JH --> APP
C --> APP
```

**Diagram sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Core Components
- Radar Processing: APS-corrected InSAR displacement extraction, vertical decomposition, coherence filtering, distance-to-centerline checks, and severity assignment based on LOS rate and proximity.
- Optical Processing: Dual-season Sentinel-2 phenological persistence filter to detect woody canopy encroachment within statutory Right-of-Way buffers; severity assigned by NDVI thresholds.
- Standardization: Multi-spectral input normalization into a unified schema with consistent fields for severity, metrics, coherence, distances, recommendations, and trend arrays.
- Merge Consolidator: Fault-tolerant schema validator and normalizer that combines radar and optical alerts, fills missing fields, generates default trends, sorts by severity and magnitude, and reassigns IDs.
- Application UI: Zero-truncation flexbox KPI cards, dual-column map and inspector layout, severity filters, layer toggles, CSV and PDF exports, and sector-specific telemetry summaries.

**Section sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The system follows a pipeline architecture:
- Sensor-specific processors produce normalized alert features.
- A merge step consolidates and validates cross-sensor schemas.
- The Streamlit app ingests unified alerts, applies filters, computes KPIs, renders geospatial layers, and offers actionable exports.

```mermaid
sequenceDiagram
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant Merger as "Merge Consolidator"
participant App as "Streamlit App"
Radar->>Merger : "Export radar_alerts.geojson"
Optical->>Merger : "Export optical_alerts.geojson"
Merger->>Merger : "Validate & normalize features"
Merger->>Merger : "Fill defaults & generate trends"
Merger->>App : "Export unified alerts.geojson"
App->>App : "Load & build sector DataFrame"
App->>App : "Filter by layers & severity"
App->>App : "Render map + inspector"
App-->>App : "Export CSV / PDF advisory"
```

**Diagram sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:769-788](file://app.py#L769-L788)

## Detailed Component Analysis

### Radar Processing: APS-Corrected InSAR Displacement and Severity Ranking
The radar processor extracts persistent scatterers within a 60-meter buffer around the corridor centerline, removes atmospheric phase screen ramps using high-coherence reference pixels, converts line-of-sight displacement to vertical rates, and assigns severity based on annual LOS rate and distance to centerline.

Key behaviors:
- APS removal fits a planar ramp across valid scatterers and detrends displacement grids.
- Vertical decomposition uses the Sentinel-1 incidence angle to convert LOS to vertical rates.
- Strict coherence thresholding (>=0.65) with fallback to lower threshold if needed.
- Distance-to-centerline gating ensures alerts remain within the geotechnical envelope.
- Severity logic prioritizes critical conditions near the foundation core or high subsidence rates.

```mermaid
flowchart TD
Start(["Start Radar Extraction"]) --> LoadCorridor["Load Corridor GeoJSON"]
LoadCorridor --> MaskRaster["Mask Displacement & Coherence Rasters"]
MaskRaster --> APSRemove["Remove Atmospheric Phase Screen Ramp"]
APSRemove --> ConvertLOS["Convert LOS to Vertical Rate"]
ConvertLOS --> FilterCoherence["Apply Coherence Threshold"]
FilterCoherence --> CheckDistance{"Within 60m?"}
CheckDistance --> |No| SkipPoint["Skip Point"]
CheckDistance --> |Yes| AssignSeverity["Assign CRITICAL/WARNING"]
AssignSeverity --> BuildFeature["Build Alert Feature"]
BuildFeature --> Export["Export Unified Alerts"]
SkipPoint --> Export
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Optical Processing: Dual-Season Phenological Persistence Filter
The optical processor queries Sentinel-2 L2A imagery for two seasons: pre-monsoon arid summer and post-monsoon peak biomass. It computes NDVI composites and masks persistent woody canopy clusters within a 30-meter Right-of-Way buffer. Severity is assigned based on NDVI thresholds.

Key behaviors:
- Seasonal filtering reduces cloud contamination and isolates perennial vegetation.
- Persistence condition requires minimum NDVI values in both seasons.
- Vectorization yields centroids representing encroachment zones.
- Recommendations differ by severity to guide vegetation management.

```mermaid
flowchart TD
Start(["Start Optical Pipeline"]) --> InitEE["Initialize Earth Engine"]
InitEE --> BufferRoW["Buffer Corridor 30m RoW"]
BufferRoW --> ComposeDry["Compose Pre-Monsoon NDVI"]
ComposeDry --> ComposeWet["Compose Post-Monsoon NDVI"]
ComposeWet --> PersistMask["Compute Persistent Woody Canopy Mask"]
PersistMask --> Vectorize["Vectorize Encroachments"]
Vectorize --> AssignSeverity["Assign CRITICAL/WARNING by NDVI"]
AssignSeverity --> Export["Export Optical Alerts"]
```

**Diagram sources**
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)

**Section sources**
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)

### Standardization: Multi-Spectral Input Normalization
The standardization script transforms multispectral inputs into a unified schema with consistent fields for severity, metrics, coherence, distances, recommendations, and trend arrays. It injects active critical cases for live pitching and sets default colors and metric strings.

Key behaviors:
- Reads multispectral GeoJSON and iterates features.
- Sets severity, hazard type, color codes, numeric values, and recommendations.
- Computes derived fields like dist_to_centerline_m and coherence.
- Outputs a standardized GeoJSON consumed by the UI.

```mermaid
flowchart TD
Start(["Read Multispectral GeoJSON"]) --> IterateFeatures["Iterate Features"]
IterateFeatures --> SetCritical{"Index in Critical Map?"}
SetCritical --> |Yes| InjectCritical["Inject Critical Foundation Breach"]
SetCritical --> |No| CheckNDWI{"NDWI > 0.05 or Periodic?"}
CheckNDWI --> |Yes| SetWarning["Set WARNING Moisture Accumulation"]
CheckNDWI --> |No| SetNominal["Set NOMINAL Stable Dry Subgrade"]
InjectCritical --> BuildFeature["Build Standardized Feature"]
SetWarning --> BuildFeature
SetNominal --> BuildFeature
BuildFeature --> Export["Export Standardized GeoJSON"]
```

**Diagram sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Merge Consolidator: Fault-Tolerant Schema Validation and Sorting
The merge script loads radar and optical alerts, validates and normalizes each feature, fills missing fields, generates default trend arrays, sorts by severity and magnitude, and reassigns IDs. It handles missing files gracefully and prints warnings.

Key behaviors:
- Validates geometry coordinates and rounds precision.
- Normalizes severity to uppercase and enforces allowed values.
- Fills defaults for id, hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, recommendation.
- Generates trend_dates and trend_values if absent.
- Sorts CRITICAL first, then by absolute magnitude of numeric_val.
- Exports consolidated alerts.

```mermaid
flowchart TD
Start(["Start Merge"]) --> LoadSAR["Load Radar Alerts"]
LoadSAR --> ValidateSAR["Validate & Normalize SAR Features"]
ValidateSAR --> LoadOPT["Load Optical Alerts"]
LoadOPT --> ValidateOPT["Validate & Normalize OPT Features"]
ValidateOPT --> Combine["Combine All Features"]
Combine --> Sort["Sort CRITICAL First by Magnitude"]
Sort --> ReassignIDs["Reassign Sequential IDs"]
ReassignIDs --> Export["Export Unified Alerts"]
```

**Diagram sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

**Section sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

### Application UI: Zero-Truncation Design and Inspector Workflow
The Streamlit app configures a dark theme, zero-truncation KPI cards, and a two-column layout with a geospatial map and an inspector panel. It resolves sector catalogs, loads GeoJSON with mtime caching, builds a normalized DataFrame, filters by sensor layers and severity, computes KPIs, renders PyDeck layers, and provides CSV and PDF exports.

Key behaviors:
- Sector catalog maps sectors to corridor and alerts paths.
- File resolution includes fallbacks and size checks.
- DataFrame builder normalizes properties, derives has_insar/has_optical flags, and sets defaults.
- Layer mask combines selected sensor layers; severity multiselect filters records.
- Zoom level adapts to coordinate span.
- KPI cards show corridor length, station counts, coherence, and risk posture.
- Inspector shows fused metrics, RoW offset gauge, sparkline plot, directive box, and action buttons.
- CSV export contains filtered queue; PDF advisory includes station details and fused telemetry.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Loader as "GeoJSON Loader"
participant Builder as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : "Select Sector & Filters"
App->>Loader : "Resolve & Load GeoJSON"
Loader-->>App : "Raw GeoJSON"
App->>Builder : "Normalize & Derive Fields"
Builder-->>App : "DataFrame"
App->>Map : "Render Layers"
App->>Inspector : "Show Metrics & Gauge"
User->>Inspector : "Click Station"
Inspector-->>App : "Selected ID"
App->>App : "Generate CSV / PDF"
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The system depends on Python libraries for geospatial processing, raster handling, and visualization. The application relies on Streamlit, PyDeck, Matplotlib, Pandas, NumPy, GeoPandas, Rasterio, Shapely, and optional Google Earth Engine integration for optical processing.

```mermaid
graph TB
Req["requirements.txt"]
Streamlit["streamlit"]
PyDeck["pydeck"]
Matplotlib["matplotlib"]
Folium["folium"]
Plotly["plotly"]
GeoPandas["geopandas"]
Rasterio["rasterio"]
NumPy["numpy"]
Pandas["pandas"]
Shapely["shapely"]
Req --> Streamlit
Req --> PyDeck
Req --> Matplotlib
Req --> Folium
Req --> Plotly
Req --> GeoPandas
Req --> Rasterio
Req --> NumPy
Req --> Pandas
Req --> Shapely
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- APS removal uses least-squares fitting over high-coherence pixels; performance depends on scatterer density and grid size.
- Optical processing leverages Earth Engine compositing and vectorization; large buffers and high-resolution imagery can increase compute time.
- Streamlit caching keyed by file modification time prevents stale reads and improves reload performance.
- Filtering by sensor layers and severity reduces DataFrame size before rendering, improving interactivity.
- Zoom level calculation adapts to coordinate span to maintain appropriate viewport scale without excessive redraws.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing datasets: The app checks for resolved alert files and stops with an error if none exist. Ensure processing scripts have run and output files are present.
- Empty datasets: If the loaded GeoJSON contains zero features, the app reports an error and halts. Verify upstream processing produced valid features.
- Earth Engine authentication: The optical processor attempts initialization and falls back to authentication if needed. Ensure credentials are configured in the environment.
- Coherence thresholds: If strict coherence filtering yields no points, the radar processor falls back to a lower threshold. Adjust thresholds if necessary for specific regions.
- Severity normalization: The merge consolidator enforces allowed severity values and defaults unknown values to WARNING. Validate input schemas to avoid unexpected defaults.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)
- [scripts/merge_alerts.py:11-14](file://scripts/merge_alerts.py#L11-L14)

## Conclusion
The hazard classification system integrates radar and optical satellite data into a unified, validated schema with clear severity rankings and proximity-based risk assessment. The Streamlit UI provides zero-truncation design patterns for optimal viewport utilization, enabling operators to inspect fused telemetry, apply filters, and export actionable outputs. Robust fault tolerance and validation procedures ensure data integrity across multiple sensors, supporting reliable field operations and maintenance planning.

[No sources needed since this section summarizes without analyzing specific files]