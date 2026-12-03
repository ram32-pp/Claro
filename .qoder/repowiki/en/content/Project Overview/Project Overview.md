# Project Overview

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [pipeline_runner.ipynb](file://pipeline_runner.ipynb)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [data/alerts.geojson](file://data/alerts.geojson)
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
Claro is an enterprise-grade Spaceborne Infrastructure Diagnostic Platform that delivers satellite telemetry and infrastructure resilience monitoring for utility grids and wind farm corridors. It fuses Sentinel-1 InSAR (ground deformation) with Sentinel-2 optical data (vegetation and surface conditions) to produce actionable, automated alerts and executive advisories. The platform supports:
- Zero-truncation flexbox UI design for precise KPI and metric presentation without visual clipping
- Dual-sensor fusion capabilities combining radar displacement and optical phenology
- Automated alert generation with severity classification and maintenance directives
- Practical workflows for transmission line monitoring and wind turbine foundation assessment

The system targets both beginners and experienced developers by explaining remote sensing concepts alongside a multi-sensor processing pipeline.

## Project Structure
At a high level, Claro consists of:
- A Streamlit-based interactive dashboard for geospatial telemetry visualization and inspector analytics
- Processing scripts for radar (InSAR) and optical (Sentinel-2) pipelines
- A merge step that standardizes and consolidates dual-sensor alerts into a unified schema
- Data assets including corridor geometries and standardized alert GeoJSON files
- A notebook orchestrating setup, GEE queries, raster processing, merging, and app launch

```mermaid
graph TB
subgraph "Data"
C["Corridor GeoJSON"]
R["Radar Alerts GeoJSON"]
O["Optical Alerts GeoJSON"]
A["Merged Alerts GeoJSON"]
end
subgraph "Processing Scripts"
PR["process_radar.py"]
PO["process_optical.py"]
MA["merge_alerts.py"]
SA["standardize_alerts.py"]
SA2["sindhorb_analyzer.py"]
end
subgraph "Dashboard"
APP["app.py (Streamlit + PyDeck)"]
end
C --> PR
C --> PO
R --> MA
O --> MA
MA --> A
A --> APP
SA --> A
SA2 --> APP
```

**Diagram sources**
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [pipeline_runner.ipynb:1-295](file://pipeline_runner.ipynb#L1-L295)

## Core Components
- Interactive Dashboard (Streamlit + PyDeck): Provides zero-truncation flexbox KPI cards, fused telemetry metrics, map viewport, inspector panel, CSV export, and PDF advisory generation.
- Radar Pipeline (Sentinel-1 InSAR): Performs atmospheric phase screen removal, LOS-to-vertical decomposition, annualization, persistent scatterer filtering, and alert generation within the geotechnical envelope.
- Optical Pipeline (Sentinel-2 MSI via Google Earth Engine): Implements dual-season phenological analysis to detect persistent woody canopy encroachment within the right-of-way buffer.
- Alert Consolidation: Normalizes and merges radar and optical alerts into a unified schema with consistent fields and severity ranking.
- Standardization Utilities: Enriches datasets with hazard classifications, color coding, and recommendations for specific use cases like wind turbine foundations.
- Analytical Utilities: Route stationing, scatterer isolation, and diagnostic plotting for corridor-level summaries.

Key objectives implemented:
- Zero-truncation flexbox UI design ensures KPIs and metrics are fully visible across viewports
- Dual-sensor fusion combines InSAR displacement and optical NDVI/NDWI indices into fused telemetry metrics
- Automated alert generation includes severity thresholds, trend projections, and maintenance directives

**Section sources**
- [app.py:99-232](file://app.py#L99-L232)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:650-788](file://app.py#L650-L788)
- [scripts/process_radar.py:12-127](file://scripts/process_radar.py#L12-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Architecture Overview
Claro’s architecture integrates satellite data ingestion, processing, and visualization through modular components:

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App (app.py)"
participant Radar as "Radar Pipeline (process_radar.py)"
participant Optical as "Optical Pipeline (process_optical.py)"
participant Merge as "Merge Alerts (merge_alerts.py)"
participant Std as "Standardize Alerts (standardize_alerts.py)"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : Select sector & filters
App->>Radar : Load corridor & process InSAR
Radar-->>App : Radar alerts (LOS, coherence, vertical rate)
App->>Optical : Query GEE for Sentinel-2 L2A
Optical-->>App : Optical alerts (NDVI/NDWI, phenology)
App->>Merge : Normalize & consolidate alerts
Merge-->>App : Unified alerts (severity, trends)
App->>Std : Enrich with hazard types & recommendations
Std-->>App : Standardized features
App->>Map : Render PathLayer + ScatterplotLayer
App->>Inspector : Show fused telemetry metrics
User->>App : Click station on map
App->>Inspector : Update selected station details
User->>App : Export CSV / Download PDF Advisory
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Detailed Component Analysis

### Radar Pipeline (Sentinel-1 InSAR)
The radar pipeline performs:
- Atmospheric Phase Screen (APS) removal using planar fitting over high-coherence pixels
- Line-of-Sight (LOS) to vertical displacement conversion using incidence angle cosine correction
- Annualization of displacement rates based on baseline days
- Persistent scatterer filtering with coherence thresholds and subsidence criteria
- Alert generation with severity classification, buffer zone labeling, and trend projections

```mermaid
flowchart TD
Start(["Start Radar Processing"]) --> LoadCorridor["Load Corridor GeoJSON"]
LoadCorridor --> MaskDisp["Mask Displacement GeoTIFF"]
MaskDisp --> MaskCoh["Mask Coherence GeoTIFF"]
MaskCoh --> APSRemove["Remove APS Planar Ramp"]
APSRemove --> ConvertLOS["Convert LOS to Vertical Rate"]
ConvertLOS --> Annualize["Annualize Rates (mm/yr)"]
Annualize --> FilterPS["Filter Persistent Scatterers (Coherence >= 0.65)"]
FilterPS --> GenerateAlerts["Generate Alerts with Severity & Trends"]
GenerateAlerts --> Export["Export Radar Alerts GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-127](file://scripts/process_radar.py#L12-L127)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Optical Pipeline (Sentinel-2 MSI via Google Earth Engine)
The optical pipeline implements dual-season phenological analysis:
- Pre-monsoon dry season compositing (April–June) to isolate deep-rooted woody canopy
- Post-monsoon wet season compositing (August–October) to capture peak biomass
- Phenological persistence condition requiring NDVI thresholds in both seasons
- Vector extraction of encroachment centroids within the statutory right-of-way buffer
- Alert formatting with severity classification and maintenance recommendations

```mermaid
flowchart TD
Start(["Start Optical Processing"]) --> InitGEE["Initialize Google Earth Engine"]
InitGEE --> BufferRoW["Construct 30m RoW Buffer"]
BufferRoW --> SeasonDry["Season 1: Dry Composite (Apr-Jun)"]
SeasonDry --> SeasonWet["Season 2: Wet Composite (Aug-Oct)"]
SeasonWet --> ComputeNDVI["Compute NDVI for Both Seasons"]
ComputeNDVI --> PhenologyFilter["Apply Phenological Persistence Filter"]
PhenologyFilter --> Vectorize["Vectorize Encroachments"]
Vectorize --> FormatAlerts["Format Alerts with Severity & Recommendations"]
FormatAlerts --> Export["Export Optical Alerts GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Alert Consolidation and Standardization
The consolidation step normalizes schemas from both sensors and sorts alerts by severity and magnitude. Standardization enriches features with hazard types, color codes, and tailored recommendations for specific asset classes such as wind turbine pads.

```mermaid
flowchart TD
Start(["Start Consolidation"]) --> LoadSAR["Load Radar Alerts"]
LoadSAR --> ValidateSAR["Validate & Normalize SAR Features"]
ValidateSAR --> LoadOPT["Load Optical Alerts"]
LoadOPT --> ValidateOPT["Validate & Normalize OPT Features"]
ValidateOPT --> Merge["Merge Feature Collections"]
Merge --> Sort["Sort by Severity & Magnitude"]
Sort --> Reindex["Reindex IDs"]
Reindex --> Export["Export Unified Alerts GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Dashboard and Inspector (Streamlit + PyDeck)
The dashboard provides:
- Zero-truncation flexbox KPI cards for corridor span, critical counts, moisture indices, and risk posture
- Fused telemetry metrics bar showing InSAR shift, NDWI soil saturation, NDMI stress, and coherence
- Right-of-way offset gauge and time-series sparkline plots per station
- Interactive map with PathLayer (corridor) and ScatterplotLayer (telemetry points)
- CSV export queue and PDF advisory download per station

```mermaid
classDiagram
class Dashboard {
+set_page_config()
+SECTOR_CATALOG
+load_geojson_with_mtime()
+build_sector_dataframe()
+extract_corridor_paths()
+generate_executive_advisory_pdf()
}
class MapViewport {
+PathLayer(corridor)
+ScatterplotLayer(telemetry)
+ViewState(center, zoom)
}
class InspectorPanel {
+SelectStation()
+FusedMetricsBar()
+ROWOffsetGauge()
+SparklinePlot()
+ActionButtons()
}
Dashboard --> MapViewport : "renders"
Dashboard --> InspectorPanel : "updates"
```

**Diagram sources**
- [app.py:19-25](file://app.py#L19-L25)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)

### Utility Grid Monitoring Workflow
For transmission lines, the platform monitors:
- Subgrade ground subsidence within the 60m geotechnical envelope
- Signal coherence and persistent scatterer density
- Grid risk posture derived from critical alert counts
- Maintenance directives for pile-cap tilt and soil grouting audits

Practical example: Jamshoro-Karachi 500kV corridor monitoring uses radar alerts to identify critical subsidence hotspots and generate field work orders.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:527-551](file://app.py#L527-L551)
- [data/alerts.geojson:1-200](file://data/alerts.geojson#L1-L200)

### Wind Farm Foundation Assessment Workflow
For wind corridors, the platform assesses:
- Turbine track spans and foundation breaches within the 150m geotechnical envelope
- Peak NDWI moisture indices from Sentinel-2 L2A composites
- Plant risk posture and field audit triggers
- Critical foundation scour and tie-beam shifts with urgent dewatering directives

Practical example: Jhimpir 50MW Wind Corridor uses standardized alerts to flag critical foundation breaches and schedule structural audits.

**Section sources**
- [app.py:248-253](file://app.py#L248-L253)
- [app.py:501-526](file://app.py#L501-L526)
- [standardize_alerts.py:20-92](file://standardize_alerts.py#L20-L92)

## Dependency Analysis
Claro relies on a focused Python stack optimized for geospatial processing and interactive visualization:
- Streamlit for the web dashboard
- PyDeck for GPU-accelerated map layers
- Matplotlib for static plots and PDF generation
- Folium and streamlit-folium for optional map overlays
- Plotly for potential charting extensions
- GeoPandas for vector operations
- Rasterio for raster masking and clipping
- NumPy and Pandas for numerical and tabular processing
- Shapely for geometric operations

```mermaid
graph TB
ST["streamlit"]
PDK["pydeck"]
MPL["matplotlib"]
FL["folium"]
SFL["streamlit-folium"]
PL["plotly"]
GP["geopandas"]
RS["rasterio"]
NP["numpy"]
PD["pandas"]
SH["shapely"]
ST --> PDK
ST --> MPL
ST --> FL
ST --> SFL
ST --> PL
GP --> RS
GP --> SH
RS --> NP
PD --> NP
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Use mtime-keyed caching for GeoJSON reads to avoid stale data and reduce I/O overhead
- Limit feature sampling in radar processing to balance detection sensitivity and performance
- Apply strict coherence thresholds to minimize noise and false positives
- Optimize PyDeck layer rendering by controlling radius_min_pixels and auto-highlight behavior
- Cache computed corridor paths and filtered dataframes to improve interactivity

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset files: Ensure processing scripts have run and output GeoJSON files exist; the app will stop with an error if alerts are missing
- Empty datasets: Verify that input GeoJSON contains valid features; the app stops if no alert features are present
- Sensor layer toggles: If both radar and optical layers are unchecked, the filter results in an empty dataframe; ensure at least one sensor layer is enabled
- Earth Engine authentication: For optical processing, ensure credentials are initialized or authenticated before running the pipeline
- Threshold relaxation: Radar processing may relax thresholds if no pixels meet strict criteria; review logs for threshold changes

**Section sources**
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-477](file://app.py#L465-L477)
- [scripts/process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)
- [scripts/process_optical.py:17-31](file://scripts/process_optical.py#L17-L31)

## Conclusion
Claro delivers a robust, enterprise-grade platform for satellite-based infrastructure diagnostics. By fusing Sentinel-1 InSAR and Sentinel-2 optical data, it provides actionable insights for utility grid and wind farm monitoring. The zero-truncation flexbox UI, dual-sensor fusion, and automated alert generation ensure clarity and operational efficiency. With clear workflows for transmission line monitoring and wind turbine foundation assessment, Claro bridges remote sensing science and practical asset management.

[No sources needed since this section summarizes without analyzing specific files]