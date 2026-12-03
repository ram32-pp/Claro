# Wind Farm Foundation Assessment

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [jhimpir_ipp_asset.geojson](file://data/jhimpir_ipp_asset.geojson)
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
This document explains the wind farm foundation assessment capabilities for the Jhimpir 50MW Wind Corridor (IPP) monitoring system. It focuses on:
- 150-meter structural envelope buffer zone calculations for geotechnical risk assessment
- Turbine foundation stability monitoring using dual-sensor fusion
- Sentinel-1 InSAR for subsidence detection and Sentinel-2 optical imagery for vegetation encroachment within right-of-way boundaries
- Multispectral audit procedures, NDVI thresholding for woody canopy persistence, and automated breach identification
- Soil moisture analysis using NDWI indices
- Maintenance scheduling optimization and specialized visualization components for telemetry data presentation

The system integrates radar and optical satellite data into a unified dashboard that highlights critical foundation risks, soil saturation anomalies, and vegetation intrusion alerts along the corridor.

## Project Structure
The repository implements a Spaceborne Infrastructure Diagnostic Platform with:
- A Streamlit application for interactive visualization and inspector workflows
- Radar processing scripts for InSAR displacement and vertical decomposition
- Optical processing scripts for dual-season phenological filtering to detect persistent woody canopy
- A multispectral audit pipeline for NDWI/NDMI/NDVI/NDBI index computation and hazard classification
- GeoJSON datasets representing corridors, assets, and alert features

```mermaid
graph TB
subgraph "Data"
C["Corridor GeoJSON"]
A["Alerts GeoJSON"]
I["IPP Asset GeoJSON"]
end
subgraph "Processing"
R["Radar Processing<br/>InSAR Displacement"]
O["Optical Processing<br/>Woody Canopy Filter"]
M["Multispectral Audit<br/>NDWI/NDMI/NDVI/NDBI"]
end
subgraph "Application"
UI["Streamlit App<br/>Map + Inspector"]
end
C --> R
C --> O
C --> M
R --> A
O --> A
M --> A
A --> UI
I --> UI
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [jhimpir_ipp_asset.geojson:1-141](file://data/jhimpir_ipp_asset.geojson#L1-L141)

## Core Components
- Dual-Sensor Fusion Engine: Combines Sentinel-1 InSAR displacement with Sentinel-2 optical indices to assess foundation stability and vegetation encroachment.
- Geotechnical Envelope Buffer Zones: 150m envelope for IPP wind corridors; 60m envelope for utility corridors.
- Multispectral Indices: NDWI for soil saturation, NDMI for moisture stress, NDVI for surface cover, NDBI for ground disturbance.
- Hazard Classification: Rules-based severity assignment (CRITICAL/WARNING/NOMINAL) with actionable directives.
- Visualization & Inspector: PyDeck map layers, KPI cards, inspector metrics bar, sparkline trend plots, and PDF advisory export.

Key implementation references:
- Sector catalog and layer filters: [app.py:237-284](file://app.py#L237-L284)
- Data normalization and sensor tagging: [app.py:326-388](file://app.py#L326-L388)
- KPI cards for IPP sector including 150m geotechnical envelope: [app.py:501-526](file://app.py#L501-L526)
- Inspector metrics bar (InSAR shift, NDWI, NDMI, coherence): [app.py:693-718](file://app.py#L693-L718)
- Right-of-way offset gauge with 150m max envelope: [app.py:720-732](file://app.py#L720-L732)

**Section sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:501-526](file://app.py#L501-L526)
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:720-732](file://app.py#L720-L732)

## Architecture Overview
The platform ingests corridor geometry and produces fused telemetry alerts through parallel radar and optical pipelines. The Streamlit app visualizes results and provides an inspector workflow for maintenance actions.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App"
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant Multi as "Multispectral Audit"
participant Map as "PyDeck Map"
participant Insp as "Inspector"
User->>App : Select Sector "Jhimpir 50MW Wind Corridor (IPP)"
App->>Radar : Load corridor + InSAR disp/corr rasters
Radar-->>App : Alerts (LOS/vertical rates, coherence, dist)
App->>Optical : Load corridor + S2 L2A composites
Optical-->>App : Alerts (woody canopy persistence)
App->>Multi : Compute NDWI/NDMI/NDVI/NDBI at 50m nodes
Multi-->>App : Classified hazards + indices
App->>Map : Render PathLayer + ScatterplotLayer
App->>Insp : Populate metrics bar + trend sparkline
User->>Insp : Select station scatterer
Insp-->>User : Recommendation + PDF Advisory
```

**Diagram sources**
- [app.py:447-459](file://app.py#L447-L459)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)

## Detailed Component Analysis

### 150m Structural Envelope Buffer Zone Calculations
- For IPP wind corridors, the geotechnical envelope is set to 150 meters from the centerline.
- The app computes the RoW offset profile and displays it as a gauge relative to the 150m maximum envelope.
- Utility corridors use a 60m envelope, but the focus here is the 150m IPP envelope.

Implementation references:
- Envelope selection logic and gauge calculation: [app.py:720-732](file://app.py#L720-L732)
- KPI card referencing 150m geotechnical envelope: [app.py:510-514](file://app.py#L510-L514)

Practical example:
- When selecting a turbine pad near the access track, the inspector shows the distance from centerline and maps it against the 150m envelope to determine proximity risk.

**Section sources**
- [app.py:510-514](file://app.py#L510-L514)
- [app.py:720-732](file://app.py#L720-L732)

### Turbine Foundation Stability Monitoring
- InSAR processing removes atmospheric phase screen bias, converts LOS displacement to vertical rates, and applies strict persistent scatterer filters based on coherence thresholds.
- Alerts include LOS rate, vertical rate, delta over baseline, coherence, and distance to centerline.
- Severity rules combine LOS rate magnitude and proximity to centerline to assign CRITICAL or WARNING.

Implementation references:
- APS removal and vertical decomposition: [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27), [process_radar.py:45-55](file://scripts/process_radar.py#L45-L55)
- Persistent scatterer filter and alert generation: [process_radar.py:56-118](file://scripts/process_radar.py#L56-L118)

Practical example:
- A feature with high negative LOS rate and close distance triggers a CRITICAL alert recommending urgent pile-cap tilt and soil grouting audit.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:45-55](file://scripts/process_radar.py#L45-L55)
- [process_radar.py:56-118](file://scripts/process_radar.py#L56-L118)

### Geotechnical Risk Assessment Protocols
- Hazard classification uses NDWI thresholds to identify soil saturation levels and dewatering urgency.
- Rules assign CRITICAL when NDWI > 0.15, WARNING for moderate moisture, and NOMINAL for dry subgrade.
- Action directives are generated per classification to guide field operations.

Implementation references:
- Classification function and rule thresholds: [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- Exported GeoJSON includes hazard classification and action directive fields: [jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)

Practical example:
- At a wash crossing where NDWI spikes above 0.15, the system flags CRITICAL soil saturation and recommends emergency dewatering trenching and inspection of wind tower pile integrity.

**Section sources**
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)

### Dual-Sensor Fusion Approach
- Sentinel-1 InSAR detects subsidence and deformation trends; Sentinel-2 optical imagery monitors vegetation encroachment and soil moisture via indices.
- The app normalizes features from both sensors, tags them by sensor type, and allows toggling layers for focused inspection.

Implementation references:
- Sensor tagging and layer filtering: [app.py:353-358](file://app.py#L353-L358), [app.py:466-476](file://app.py#L466-L476)
- Radar alerts include sensor metadata and recommendations: [process_radar.py:82-118](file://scripts/process_radar.py#L82-L118)
- Optical alerts include sensor metadata and recommendations: [process_optical.py:86-115](file://scripts/process_optical.py#L86-L115)

Practical example:
- A fused alert combines InSAR shift (e.g., -18.4 mm) with NDWI soil saturation (+0.24) to trigger a CRITICAL foundation breach alert requiring tie-beam structural audit and pad dewatering.

**Section sources**
- [app.py:353-358](file://app.py#L353-L358)
- [app.py:466-476](file://app.py#L466-L476)
- [process_radar.py:82-118](file://scripts/process_radar.py#L82-L118)
- [process_optical.py:86-115](file://scripts/process_optical.py#L86-L115)

### Multispectral Audit Procedures and NDVI Thresholding
- The multispectral audit computes NDWI, NDMI, NDVI, and NDBI across the corridor at 50m intervals.
- NDVI thresholding identifies persistent woody canopy by requiring green foliage during both pre-monsoon and post-monsoon seasons.
- Automated breach identification occurs when combined conditions exceed thresholds.

Implementation references:
- GEE pipeline for index computation and sampling: [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- Phenological persistence condition for woody canopy: [process_optical.py:70-75](file://scripts/process_optical.py#L70-L75)
- Executive chart generation highlighting critical zones: [jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)

Practical example:
- A region with NDVI_dry >= 0.35 and NDVI_wet >= 0.45 indicates deep-rooted perennial woody canopy encroachment within the 30m statutory RoW buffer, triggering a WARNING or CRITICAL alert depending on mean NDVI.

**Section sources**
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [process_optical.py:70-75](file://scripts/process_optical.py#L70-L75)
- [jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)

### Automated Foundation Breach Identification
- Breaches are identified by combining InSAR displacement rates, coherence thresholds, and proximity to centerline.
- Critical breaches occur when LOS rate exceeds defined limits within close distances to the foundation core.

Implementation references:
- Alert generation with severity rules: [process_radar.py:74-118](file://scripts/process_radar.py#L74-L118)
- Example CRITICAL breach in dataset: [alerts_jhimpir.geojson:147-167](file://data/alerts_jhimpir.geojson#L147-L167)

Practical example:
- Feature ALT-JHM-005 shows InSAR shift of -18.4 mm and NDWI of +0.24, classified as CRITICAL with recommendation for urgent tie-beam structural audit and pad dewatering.

**Section sources**
- [process_radar.py:74-118](file://scripts/process_radar.py#L74-L118)
- [alerts_jhimpir.geojson:147-167](file://data/alerts_jhimpir.geojson#L147-L167)

### Soil Moisture Analysis Using NDWI Indices
- NDWI quantifies water content and soil saturation; positive values indicate potential saturation issues.
- The app displays peak NDWI moisture in KPI cards and includes NDWI values in inspector metrics.

Implementation references:
- Peak NDWI KPI for IPP sector: [app.py:515-520](file://app.py#L515-L520)
- Inspector metrics bar showing NDWI soil value: [app.py:705-708](file://app.py#L705-L708)
- NDWI computation in multispectral audit: [jhimpir_multispectral_audit.py:316-325](file://scripts/jhimpir_multispectral_audit.py#L316-L325)

Practical example:
- A station with NDWI +0.08 indicates moderate moisture accumulation, prompting subgrade compaction and drainage ditch clearing.

**Section sources**
- [app.py:515-520](file://app.py#L515-L520)
- [app.py:705-708](file://app.py#L705-L708)
- [jhimpir_multispectral_audit.py:316-325](file://scripts/jhimpir_multispectral_audit.py#L316-L325)

### Maintenance Scheduling Optimization
- Recommendations are generated per alert severity and location, guiding field crews to prioritize critical interventions.
- The inspector provides actionable directives and supports exporting CSV work orders and PDF advisories.

Implementation references:
- Recommendation text in alerts: [alerts_jhimpir.geojson:157-167](file://data/alerts_jhimpir.geojson#L157-L167)
- CSV export and PDF advisory buttons: [app.py:768-788](file://app.py#L768-L788)
- Executive advisory PDF generation: [app.py:411-444](file://app.py#L411-L444)

Practical example:
- For a CRITICAL breach, the system suggests urgent tie-beam structural audit and pad dewatering, enabling immediate scheduling of maintenance teams.

**Section sources**
- [alerts_jhimpir.geojson:157-167](file://data/alerts_jhimpir.geojson#L157-L167)
- [app.py:768-788](file://app.py#L768-L788)
- [app.py:411-444](file://app.py#L411-L444)

### Specialized Visualization Components for Telemetry Data
- PyDeck map layers display corridor paths and telemetry scatter points with color-coded severity.
- Inspector metrics bar presents InSAR shift, NDWI soil, NDMI stress, and coherence in a compact layout.
- Sparkline plots visualize time-series trends for selected stations.

Implementation references:
- Map layer construction and view state: [app.py:572-638](file://app.py#L572-L638)
- Metrics bar rendering: [app.py:693-718](file://app.py#L693-L718)
- Sparkline plot generation: [app.py:734-757](file://app.py#L734-L757)

Practical example:
- Clicking a scatter point updates the inspector to show fused telemetry metrics and a trend sparkline for the selected station.

**Section sources**
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:734-757](file://app.py#L734-L757)

## Dependency Analysis
The system has clear separation between data ingestion, processing, and visualization:
- Radar processing depends on rasterio and geopandas for mask operations and coordinate transformations.
- Optical processing relies on Earth Engine for Sentinel-2 compositing and vectorization.
- Multispectral audit integrates both GEE and fallback simulation for robustness.
- The app depends on streamlit, pydeck, matplotlib, and pandas for UI and plotting.

```mermaid
graph LR
R["process_radar.py"] --> D1["rasterio"]
R --> D2["geopandas"]
O["process_optical.py"] --> E["earthengine-api"]
M["jhimpir_multispectral_audit.py"] --> E
M --> D3["numpy"]
M --> D4["matplotlib"]
A["app.py"] --> S["streamlit"]
A --> P["pydeck"]
A --> M2["matplotlib"]
A --> PD["pandas"]
```

**Diagram sources**
- [process_radar.py:1-9](file://scripts/process_radar.py#L1-L9)
- [process_optical.py:1-19](file://scripts/process_optical.py#L1-L19)
- [jhimpir_multispectral_audit.py:1-29](file://scripts/jhimpir_multispectral_audit.py#L1-L29)
- [app.py:1-15](file://app.py#L1-L15)

**Section sources**
- [process_radar.py:1-9](file://scripts/process_radar.py#L1-L9)
- [process_optical.py:1-19](file://scripts/process_optical.py#L1-L19)
- [jhimpir_multispectral_audit.py:1-29](file://scripts/jhimpir_multispectral_audit.py#L1-L29)
- [app.py:1-15](file://app.py#L1-L15)

## Performance Considerations
- Use mtime-keyed caching to prevent stale reads of GeoJSON files.
- Apply strict coherence thresholds to reduce noise in InSAR alerts.
- Employ server-side GEE computations for large image collections to minimize local processing load.
- Limit exported alerts to representative samples to keep UI responsive.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file: Ensure processing scripts have run and output GeoJSON exists.
- Empty dataset: Verify input corridor and raster files are present and non-empty.
- Earth Engine authentication failures: Initialize credentials or fall back to simulated telemetry.

Implementation references:
- Error handling for missing/empty datasets: [app.py:450-463](file://app.py#L450-L463)
- EE initialization and fallback simulation: [jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125), [jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)

**Section sources**
- [app.py:450-463](file://app.py#L450-L463)
- [jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)

## Conclusion
The Jhimpir 50MW Wind Corridor (IPP) monitoring system delivers comprehensive foundation assessment through dual-sensor fusion. It leverages Sentinel-1 InSAR for subsidence detection and Sentinel-2 optical imagery for vegetation and soil moisture analysis. The 150-meter geotechnical envelope ensures robust risk assessment around turbine foundations. Multispectral audits and NDVI thresholding enable automated breach identification and targeted maintenance scheduling. The specialized visualization components provide actionable insights for operators and field teams.

[No sources needed since this section summarizes without analyzing specific files]