# Geotechnical Envelope Monitoring

<cite>
**Referenced Files in This Document**   
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [app.py](file://app.py)
- [corridor.geojson](file://data/corridor.geojson)
- [alerts.geojson](file://data/alerts.geojson)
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
10. [Appendices](#appendices)

## Introduction
This document explains the geotechnical envelope monitoring capabilities for utility grid corridor assessment, focusing on an InSAR-based ground displacement detection system with atmospheric phase screen (APS) correction. It documents persistent scatterer filtering using coherence thresholding, line-of-sight to vertical displacement conversion through incidence angle correction, and an automated severity classification system based on subsidence rates and proximity to critical infrastructure assets. Practical examples include radar data processing workflows, displacement threshold configurations, hazard assessment protocols specific to power transmission infrastructure, and integration between radar processing outputs and the interactive dashboard visualization components.

## Project Structure
The repository implements a dual-sensor pipeline:
- Radar processing extracts APS-corrected InSAR displacements and generates alerts near transmission corridors.
- Optical processing identifies vegetation encroachment within statutory right-of-way buffers.
- Alert standardization and merging consolidate multi-sensor telemetry into a unified schema.
- An interactive Streamlit dashboard visualizes geospatial telemetry, inspector metrics, and advisory exports.

```mermaid
graph TB
subgraph "Data Inputs"
C["Corridor GeoJSON<br/>data/corridor.geojson"]
D["InSAR Displacement TIF<br/>(external)"]
E["InSAR Coherence TIF<br/>(external)"]
end
subgraph "Processing Scripts"
R["Radar Processing<br/>scripts/process_radar.py"]
O["Optical Processing<br/>scripts/process_optical.py"]
M["Alert Merge & Standardize<br/>scripts/merge_alerts.py<br/>standardize_alerts.py"]
end
subgraph "Outputs"
RA["Radar Alerts GeoJSON<br/>data/radar_alerts.geojson"]
OA["Optical Alerts GeoJSON<br/>data/optical_alerts.geojson"]
A["Unified Alerts GeoJSON<br/>data/alerts.geojson"]
end
subgraph "Dashboard"
APP["Streamlit App<br/>app.py"]
end
C --> R
D --> R
E --> R
R --> RA
C --> O
O --> OA
RA --> M
OA --> M
M --> A
A --> APP
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

## Core Components
- InSAR Radar Engine: Removes regional tropospheric bias via planar APS fitting over high-coherence pixels, converts LOS displacement to vertical displacement using Sentinel-1 IW mid-swath incidence angle, and filters persistent scatterers by coherence thresholds.
- Severity Classification: Assigns CRITICAL or WARNING based on annual LOS subsidence rate and distance to corridor centerline.
- Optical Vegetation Engine: Uses Sentinel-2 L2A harmonized imagery across two seasons to detect persistent woody canopy within 30m RoW buffer.
- Alert Consolidation: Normalizes and merges radar and optical alerts into a unified schema with consistent fields and trend metadata.
- Interactive Dashboard: Visualizes corridor paths, alert scatterers, inspector metrics, time-series sparklines, and PDF advisory export.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:49-80](file://scripts/process_radar.py#L49-L80)
- [process_optical.py:42-74](file://scripts/process_optical.py#L42-L74)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:485-553](file://app.py#L485-L553)

## Architecture Overview
The geotechnical envelope monitoring architecture integrates satellite-derived displacement and optical observations into actionable maintenance directives. The radar engine produces APS-corrected displacement estimates and classifies hazards; the optical engine detects vegetation intrusion; both are merged into a unified dataset consumed by the dashboard.

```mermaid
sequenceDiagram
participant Corridor as "Corridor GeoJSON"
participant Radar as "Radar Processing"
participant Optical as "Optical Processing"
participant Merger as "Alert Merge"
participant Dashboard as "Streamlit App"
Corridor->>Radar : Load corridor geometry
Radar->>Radar : Mask displacement/coherence rasters
Radar->>Radar : Fit planar APS over high-coherence pixels
Radar->>Radar : Convert LOS to vertical displacement
Radar->>Radar : Filter persistent scatterers by coherence
Radar->>Radar : Classify severity by rate + distance
Radar-->>Merger : Export radar alerts GeoJSON
Corridor->>Optical : Load corridor geometry
Optical->>Optical : Compose seasonal Sentinel-2 L2A
Optical->>Optical : Compute NDVI persistence mask
Optical-->>Merger : Export optical alerts GeoJSON
Merger-->>Dashboard : Unified alerts GeoJSON
Dashboard->>Dashboard : Render map, inspector, advisories
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [app.py:447-459](file://app.py#L447-L459)

## Detailed Component Analysis

### InSAR-Based Ground Displacement Detection with APS Correction
The radar engine performs:
- Regional tropospheric bias removal by fitting a 2D planar Atmospheric Phase Screen (APS) ramp across high-coherence reference scatterers.
- Conversion from line-of-sight (LOS) displacement to vertical displacement using the cosine of the Sentinel-1 IW mid-swath incidence angle.
- Annual rate estimation by scaling short-baseline displacement to yearly values.
- Persistent scatterer filtering using coherence thresholds and subsidence rate cutoffs.

```mermaid
flowchart TD
Start(["Start Radar Processing"]) --> Load["Load Corridor + Rasters"]
Load --> APS["Fit Planar APS Over High-Coherence Pixels"]
APS --> Detrend["Detrend Displacement Map"]
Detrend --> Convert["Convert LOS to Vertical Displacement"]
Convert --> Rate["Compute Annual LOS/Vertical Rates"]
Rate --> Filter["Apply Coherence Threshold + Subsidence Cutoff"]
Filter --> Classify["Classify Severity by Rate + Distance"]
Classify --> Export["Export Alerts GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:49-80](file://scripts/process_radar.py#L49-L80)

**Section sources**
- [process_radar.py:10-27](file://scripts/process_radar.py#L10-L27)
- [process_radar.py:49-80](file://scripts/process_radar.py#L49-L80)

### Persistent Scatterer Filtering Using Coherence Thresholding
The system enforces strict quality control:
- Primary filter: coherence >= 0.65 and annual LOS subsidence <= -10 mm/yr.
- Fallback filter: coherence >= 0.50 and annual LOS subsidence <= -5 mm/yr if no points pass the primary filter.
- Spatial constraint: only points within 60 m of the corridor centerline are considered.

```mermaid
flowchart TD
S(["Input: Coherence + Annual LOS"]) --> CheckPrimary{"Coherence >= 0.65 AND LOS <= -10 mm/yr?"}
CheckPrimary --> |Yes| KeepPrimary["Keep Points"]
CheckPrimary --> |No| CheckFallback{"Coherence >= 0.50 AND LOS <= -5 mm/yr?"}
CheckFallback --> |Yes| KeepFallback["Keep Points"]
CheckFallback --> |No| Drop["Drop Point"]
KeepPrimary --> Within60{"Distance <= 60m?"}
KeepFallback --> Within60
Within60 --> |Yes| Accept["Accept Point"]
Within60 --> |No| Drop
```

**Diagram sources**
- [process_radar.py:56-62](file://scripts/process_radar.py#L56-L62)
- [process_radar.py:66-72](file://scripts/process_radar.py#L66-L72)

**Section sources**
- [process_radar.py:56-72](file://scripts/process_radar.py#L56-L72)

### Line-of-Sight to Vertical Displacement Conversion Through Incidence Angle Correction
Conversion uses the Sentinel-1 IW mid-swath incidence angle:
- Cosine factor computed from fixed incidence angle.
- LOS displacement converted to vertical displacement by dividing by cosine of incidence angle.
- Annual rates derived by scaling per-baseline displacement to yearly values.

```mermaid
flowchart TD
LOS["LOS Displacement (mm)"] --> Cos["Cos(Incidence Angle)"]
Cos --> Vert["Vertical Displacement = LOS / Cos"]
LOS --> AnnualLOS["Annual LOS = LOS * (365 / Baseline Days)"]
Vert --> AnnualVert["Annual Vertical = Vertical * (365 / Baseline Days)"]
```

**Diagram sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

**Section sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

### Automated Severity Classification Based on Subsidence Rates and Proximity
Severity is assigned automatically:
- CRITICAL if either:
  - Annual LOS subsidence <= -15 mm/yr and distance <= 35 m, or
  - Annual LOS subsidence <= -25 mm/yr regardless of distance.
- Otherwise, WARNING.

Buffer zones:
- Inner Foundation Core (<=30 m).
- Outer Geotech Shear Zone (30–60 m).

```mermaid
flowchart TD
Input["LOS Rate + Distance"] --> Rule1{"LOS <= -15 mm/yr AND Dist <= 35m?"}
Rule1 --> |Yes| Critical["CRITICAL"]
Rule1 --> |No| Rule2{"LOS <= -25 mm/yr?"}
Rule2 --> |Yes| Critical
Rule2 --> |No| Warning["WARNING"]
```

**Diagram sources**
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

**Section sources**
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

### Optical Vegetation Intrusion Detection
The optical engine:
- Queries Sentinel-2 L2A harmonized imagery for two seasons: pre-monsoon arid summer and post-monsoon peak biomass.
- Computes NDVI for each season and applies a persistence condition requiring green foliage during drought and higher biomass in wet season.
- Vectorizes centroids of persistent woody canopy clusters within 30 m RoW buffer.
- Assigns severity based on NDVI thresholds and provides recommendations.

```mermaid
flowchart TD
StartO(["Start Optical Processing"]) --> Season1["Season 1: Pre-Monsoon NDVI"]
Season1 --> Season2["Season 2: Post-Monsoon NDVI"]
Season2 --> Persistence{"NDVI_dry >= 0.35 AND NDVI_wet >= 0.45?"}
Persistence --> |Yes| Vectorize["Vectorize Centroids in 30m RoW"]
Persistence --> |No| Skip["Skip Pixel"]
Vectorize --> ClassifyO["Assign Severity + Recommendation"]
ClassifyO --> ExportO["Export Optical Alerts"]
```

**Diagram sources**
- [process_optical.py:42-74](file://scripts/process_optical.py#L42-L74)
- [process_optical.py:76-107](file://scripts/process_optical.py#L76-L107)

**Section sources**
- [process_optical.py:42-107](file://scripts/process_optical.py#L42-L107)

### Alert Standardization and Merging
The consolidation step:
- Validates and normalizes feature properties (severity, id, hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, recommendation).
- Injects default trend metadata when missing.
- Sorts features prioritizing CRITICAL severity and absolute magnitude.
- Produces a unified FeatureCollection.

```mermaid
flowchart TD
SAR["Radar Alerts"] --> Normalize["Validate + Normalize Fields"]
OPT["Optical Alerts"] --> Normalize
Normalize --> Trend["Inject Trend Metadata"]
Trend --> Sort["Sort by Severity + Magnitude"]
Sort --> Output["Unified Alerts GeoJSON"]
```

**Diagram sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)

**Section sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)

### Interactive Dashboard Integration
The dashboard:
- Loads sector-specific corridor and alerts GeoJSON files.
- Builds a normalized DataFrame with standardized fields for mapping and inspection.
- Renders PyDeck layers for corridor paths and telemetry scatterers.
- Provides inspector metrics (InSAR shift, NDWI soil saturation, NDMI stress, coherence), right-of-way offset gauge, time-series sparkline, and directive box.
- Exports CSV work orders and single-page PDF executive advisories.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Data as "Alerts GeoJSON"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : Select Sector + Filters
App->>Data : Load + Normalize Features
App->>Map : Render Corridor + Scatterplot Layers
App->>Inspector : Display Metrics + Sparkline + Directive
User->>App : Click Station
App->>Inspector : Update Selected Station Details
User->>App : Export CSV/PDF
App-->>User : Download Work Orders / Advisory PDF
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:485-553](file://app.py#L485-L553)
- [app.py:568-648](file://app.py#L568-L648)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:485-553](file://app.py#L485-L553)
- [app.py:568-648](file://app.py#L568-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
Key external dependencies:
- Geospatial raster/vector libraries: rasterio, geopandas, shapely.
- Visualization and UI: streamlit, pydeck, matplotlib.
- Numerical computing: numpy, pandas.

```mermaid
graph TB
Req["requirements.txt"] --> Streamlit["streamlit"]
Req --> PyDeck["pydeck"]
Req --> Matplotlib["matplotlib"]
Req --> Folium["folium"]
Req --> StreamlitFolium["streamlit-folium"]
Req --> Plotly["plotly"]
Req --> GeoPandas["geopandas"]
Req --> Rasterio["rasterio"]
Req --> NumPy["numpy"]
Req --> Pandas["pandas"]
Req --> Shapely["shapely"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- APS fitting uses least-squares regression over high-coherence pixels; ensure sufficient valid points to avoid degenerate fits.
- Coherence thresholding reduces false positives but may miss marginal scatterers; fallback thresholds help retain sensitivity.
- Raster masking and reprojection operations scale with corridor length and buffer size; consider tiling large areas.
- Dashboard caching mitigates repeated file reads; ensure GeoJSON updates trigger cache invalidation.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing radar or optical datasets: Ensure input TIFs and GeoJSONs exist before running scripts; the app validates presence and stops with errors if absent.
- Earth Engine authentication: The optical pipeline requires authenticated credentials; run in environments with EE access or follow initialization prompts.
- No alerts generated: Verify coherence thresholds and subsidence cutoffs; adjust fallback thresholds if necessary.
- Dashboard shows empty map: Confirm that alerts GeoJSON contains features and that sector selection matches available datasets.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [process_radar.py:17-20](file://scripts/process_radar.py#L17-L20)

## Conclusion
The geotechnical envelope monitoring system combines APS-corrected InSAR displacement analysis with optical vegetation intrusion detection to provide actionable insights for utility grid corridor resilience. Automated severity classification and standardized alert schemas enable efficient operational workflows, while the interactive dashboard supports rapid visualization, inspection, and advisory generation.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Radar Data Processing Workflow
- Inputs:
  - Corridor GeoJSON defining the transmission line centerline.
  - InSAR displacement and coherence rasters aligned to the same CRS.
- Steps:
  - Mask rasters to a 60 m buffer around the corridor.
  - Remove APS bias using planar fit over high-coherence pixels.
  - Convert LOS to vertical displacement using incidence angle correction.
  - Estimate annual rates from baseline days.
  - Apply coherence thresholds and subsidence cutoffs.
  - Classify severity based on rate and distance.
  - Export alerts GeoJSON.

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Displacement Threshold Configurations
- Primary persistent scatterer filter:
  - Coherence >= 0.65
  - Annual LOS subsidence <= -10 mm/yr
- Fallback persistent scatterer filter:
  - Coherence >= 0.50
  - Annual LOS subsidence <= -5 mm/yr
- Severity thresholds:
  - CRITICAL if LOS <= -15 mm/yr within 35 m or LOS <= -25 mm/yr
  - WARNING otherwise

**Section sources**
- [process_radar.py:56-62](file://scripts/process_radar.py#L56-L62)
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

### Hazard Assessment Protocols for Power Transmission Infrastructure
- Focus areas:
  - Inner Foundation Core (<=30 m): urgent pile-cap tilt and soil grouting audits for CRITICAL cases.
  - Outer Geotech Shear Zone (30–60 m): monitor embankment shear zones during next orbital passes for WARNING cases.
- Recommendations:
  - Prioritize field verification for CRITICAL alerts.
  - Schedule routine inspections for WARNING alerts.
  - Integrate optical vegetation intrusion findings for Right-of-Way clearance planning.

**Section sources**
- [process_radar.py:79-110](file://scripts/process_radar.py#L79-L110)
- [process_optical.py:86-107](file://scripts/process_optical.py#L86-L107)