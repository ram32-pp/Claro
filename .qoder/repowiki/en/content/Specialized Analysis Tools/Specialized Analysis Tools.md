# Specialized Analysis Tools

<cite>
**Referenced Files in This Document**
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [process_optical.py](file://scripts/process_optical.py)
- [process_radar.py](file://scripts/process_radar.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [app.py](file://app.py)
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
This document explains the specialized analysis tools that power domain-specific monitoring for infrastructure resilience:
- Jhimpir IPP multispectral audit for wind farm foundation assessment, including vegetation encroachment detection and structural integrity evaluation.
- Sindhorb analyzer for utility grid transmission line monitoring, substation assessment protocols, and regional analysis workflows.
- Sector verification utilities to ensure application configuration consistency and data integrity checks.
It also provides invocation examples, parameter configuration guidance, output interpretation, performance optimization tips, integration points with the main monitoring workflow, and troubleshooting approaches for sensor-specific issues and data quality validation.

## Project Structure
The repository organizes specialized tools under scripts/, with supporting data files and a Streamlit-based dashboard app at the root. Key modules include:
- Multispectral audit pipeline for Jhimpir wind corridor (Sentinel-2 L2A).
- Sindhorb analyzer for InSAR-based displacement diagnostics along transmission corridors.
- Optical and radar processing scripts for dual-sensor fusion.
- Alert merging and standardization utilities.
- Sector verification script for data integrity and schema validation.
- A Streamlit app that visualizes telemetry and generates executive advisories.

```mermaid
graph TB
subgraph "Data Layer"
D1["data/corridor.geojson"]
D2["data/alerts.geojson"]
D3["data/radar_alerts.geojson"]
D4["data/optical_alerts.geojson"]
D5["data/jhimpir_ipp_asset.geojson"]
D6["data/alerts_jhimpir_multispectral.geojson"]
end
subgraph "Processing Scripts"
S1["scripts/process_radar.py"]
S2["scripts/process_optical.py"]
S3["scripts/merge_alerts.py"]
S4["scripts/standardize_alerts.py"]
S5["scripts/jhimpir_multispectral_audit.py"]
S6["scripts/sindhorb_analyzer.py"]
S7["scripts/verify_app_sectors.py"]
end
subgraph "Application"
A1["app.py"]
end
S1 --> D2
S2 --> D2
S3 --> D2
S4 --> D2
S5 --> D6
S6 --> D2
S7 --> D2
A1 --> D2
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:671-726](file://scripts/jhimpir_multispectral_audit.py#L671-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [app.py:1-803](file://app.py#L1-L803)

## Core Components
- Jhimpir Multispectral Audit Engine: Performs geodesic stationing, Sentinel-2 L2A composite creation, index computation (NDWI, NDMI, NDVI, NDBI), hazard classification, GeoJSON export, and executive chart generation. Includes Earth Engine initialization and deterministic fallback simulation.
- Sindhorb Analyzer: Auto-discovers vector and raster inputs, buffers corridors, clips rasters, filters noise, computes LOS displacement, projects route distances, and produces an executive diagnostic plot.
- Optical Processing Pipeline: Dual-season Sentinel-2 phenological filter to detect persistent woody canopy within statutory RoW, producing alerts with severity and recommendations.
- Radar Processing Pipeline: APS detrending, LOS-to-vertical decomposition, annual rate estimation, strict scatterer filtering, and alert generation with buffer zones and recommendations.
- Merge Alerts Utility: Normalizes and consolidates SAR and optical alerts into a unified schema, sorting by severity and magnitude.
- Standardize Alerts Utility: Transforms multispectral outputs into a standardized schema with enriched fields for visualization and inspection.
- Sector Verification Utility: Validates sector catalogs, file existence, feature presence, coordinate normalization, severity mapping, color assignment, and numeric field defaults.

**Section sources**
- [jhimpir_multispectral_audit.py:31-726](file://scripts/jhimpir_multispectral_audit.py#L31-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Architecture Overview
The system integrates multi-sensor satellite data (Sentinel-1 InSAR and Sentinel-2 MSI) through dedicated processing pipelines, merges results into a unified alert schema, and exposes them via a Streamlit dashboard for interactive inspection and advisory generation. The Jhimpir multispectral audit adds specialized geotechnical indices and risk classification for wind farm foundations.

```mermaid
sequenceDiagram
participant User as "Operator"
participant Radar as "process_radar.py"
participant Optical as "process_optical.py"
participant Merge as "merge_alerts.py"
participant Std as "standardize_alerts.py"
participant Jhimpir as "jhimpir_multispectral_audit.py"
participant Sindhorb as "sindhorb_analyzer.py"
participant Verify as "verify_app_sectors.py"
participant App as "app.py"
User->>Radar : Run radar processing
Radar-->>User : data/radar_alerts.geojson
User->>Optical : Run optical processing
Optical-->>User : data/optical_alerts.geojson
User->>Merge : Consolidate feeds
Merge-->>User : data/alerts.geojson
User->>Std : Standardize multispectral outputs
Std-->>User : data/alerts_jhimpir.geojson
User->>Jhimpir : Execute multispectral audit
Jhimpir-->>User : data/alerts_jhimpir_multispectral.geojson + PNG
User->>Sindhorb : Analyze corridor displacements
Sindhorb-->>User : KE_Dhabeji_Diagnostic_Audit.png
User->>Verify : Validate sectors
Verify-->>User : Validation summary
User->>App : Launch dashboard
App-->>User : Interactive map + inspector + PDF advisory
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:671-726](file://scripts/jhimpir_multispectral_audit.py#L671-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [app.py:237-253](file://app.py#L237-L253)

## Detailed Component Analysis

### Jhimpir IPP Multispectral Audit
Purpose:
- Perform geodesic stationing along the Jhimpir wind corridor.
- Compute Sentinel-2 L2A harmonized composites and derive NDWI, NDMI, NDVI, NDBI.
- Classify soil saturation and moisture risks; generate GeoJSON alerts and executive charts.
- Provide deterministic fallback when Earth Engine is unavailable.

Key steps:
- Dependency management and Earth Engine initialization with Colab support.
- Asset ingestion or synthetic corridor generation.
- Geodesic sampling every 50 meters using UTM projection.
- GEE pipeline for cloud/shadow masking, median composite, index computation, and region sampling.
- Fallback simulator generating spatially auto-correlated spectral indices calibrated to local topography.
- Risk classification rules based on NDWI thresholds.
- Export of GeoJSON alerts and a 300 DPI dark-mode executive chart.

```mermaid
flowchart TD
Start(["Start"]) --> Deps["Ensure dependencies"]
Deps --> EEInit["Initialize Earth Engine"]
EEInit --> Asset["Load or create corridor asset"]
Asset --> Sample["Geodesic 50m stationing"]
Sample --> GEE{"GEE available?"}
GEE --> |Yes| GEEPipe["Execute Sentinel-2 L2A pipeline"]
GEE --> |No| Sim["Simulate telemetry"]
GEEPipe --> Classify["Classify hazards"]
Sim --> Classify
Classify --> ExportGeo["Export GeoJSON"]
Classify --> ExportChart["Generate executive chart"]
ExportGeo --> End(["End"])
ExportChart --> End
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:31-726](file://scripts/jhimpir_multispectral_audit.py#L31-L726)

Invocation example:
- Run the module directly to execute the full pipeline:
  - python scripts/jhimpir_multispectral_audit.py
- Parameters are embedded in the orchestrator function; adjust observation window dates and buffer sizes within the pipeline functions if needed.

Output interpretation:
- GeoJSON contains per-station properties including corridor_km, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, ndbi_ground_disturbance, hazard_classification, severity, action_directive, and metadata.
- Executive chart panels visualize NDWI (soil saturation/dewatering risk), NDMI (subgrade hydrological stress), and NDVI (surface cover/erosion retention), with critical threshold lines and peak anomaly annotations.

**Section sources**
- [jhimpir_multispectral_audit.py:31-726](file://scripts/jhimpir_multispectral_audit.py#L31-L726)

### Sindhorb Analyzer
Purpose:
- Monitor utility grid transmission lines using InSAR-derived displacement data.
- Buffer corridors, clip rasters, filter noise, compute LOS displacement, project route distances, and produce diagnostic plots.

Key steps:
- Auto-discovery of GeoJSON vector and InSAR GeoTIFF rasters (phase, coherence, optional water mask).
- Spatial buffering (50m Right-of-Way) and reprojection for accurate metric operations.
- Raster clipping to corridor buffer.
- Noise filtering using coherence threshold and optional water mask exclusion.
- Conversion from phase to LOS displacement (mm) using C-band wavelength.
- Route stationing by projecting points onto centerline and sorting by distance.
- Executive summary statistics and scatter plot with warning/critical thresholds.

```mermaid
flowchart TD
Start(["Start"]) --> Discover["Auto-discover files"]
Discover --> Buffer["Buffer corridor 50m"]
Buffer --> Clip["Clip rasters to buffer"]
Clip --> Filter["Filter noise & isolate scatterers"]
Filter --> Convert["Convert phase to LOS displacement"]
Convert --> Station["Compute route stationing"]
Station --> Summary["Executive summary"]
Summary --> Plot["Generate diagnostic plot"]
Plot --> End(["End"])
```

**Diagram sources**
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

Invocation example:
- Place required .geojson and *_unw_phase.tif, *_corr.tif in the working directory and run:
  - python scripts/sindhorb_analyzer.py
- Ensure both phase and coherence rasters exist; otherwise the script raises a FileNotFoundError.

Output interpretation:
- Console prints target span length, identified tower points, max subsidence/uplift, and average motion.
- Output image shows displacement along the corridor with threshold lines for warning (-5 mm) and critical (-10 mm).

**Section sources**
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

### Optical Processing Pipeline
Purpose:
- Detect persistent woody canopy encroachment within statutory Right-of-Way using dual-season Sentinel-2 L2A imagery.

Key steps:
- Initialize Earth Engine with project credentials.
- Ingest corridor geometry and construct 30m RoW buffer.
- Create pre-monsoon and post-monsoon median composites.
- Compute NDVI for both seasons and apply persistence condition (dry >= 0.35 AND wet >= 0.45).
- Vectorize clusters and format alerts with hazard type, severity, metric, recommendation, and metadata.

```mermaid
flowchart TD
Start(["Start"]) --> EEInit["Initialize Earth Engine"]
EEInit --> Buffer["Construct 30m RoW buffer"]
Buffer --> Compose["Create seasonal composites"]
Compose --> Indices["Compute NDVI (dry/wet)"]
Indices --> Mask["Apply persistence condition"]
Mask --> Vectorize["Vectorize clusters"]
Vectorize --> Format["Format alerts"]
Format --> Export["Export GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

Invocation example:
- Run with default parameters:
  - python scripts/process_optical.py
- Adjust corridor_path and output_json as needed; ensure Earth Engine authentication is configured.

Output interpretation:
- Alerts include hazard_type "Right-of-Way Vegetation Intrusion", severity CRITICAL/WARNING, metric NDVI values, and actionable recommendations for vegetation clearance or routine trimming.

**Section sources**
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Radar Processing Pipeline
Purpose:
- Extract InSAR displacement alerts with atmospheric phase screen removal, LOS-to-vertical decomposition, and strict persistent scatterer filtering.

Key steps:
- Load corridor and clip displacement/coherence rasters to 60m buffer.
- Remove planar Atmospheric Phase Screen ramp across high-coherence reference scatterers.
- Compute LOS and cosine-corrected vertical displacement; estimate annual rates over baseline days.
- Apply strict coherence threshold and subsidence criteria; fallback to relaxed thresholds if needed.
- Generate alerts with buffer zone labels, severity, recommendations, and trend projections.

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load corridor & clip rasters"]
Load --> APS["Remove Atmospheric Phase Screen"]
APS --> Decompose["LOS to vertical decomposition"]
Decompose --> Rates["Estimate annual rates"]
Rates --> Filter["Strict scatterer filter"]
Filter --> Alerts["Generate alerts"]
Alerts --> Export["Export GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

Invocation example:
- Run with default paths:
  - python scripts/process_radar.py
- Ensure input rasters exist at expected locations; adjust baseline_days if necessary.

Output interpretation:
- Alerts include hazard_type "Subgrade Ground Subsidence", severity CRITICAL/WARNING, metric LOS rate and delta, vertical_rate_mm_yr, coherence, dist_to_centerline_m, buffer_zone, and recommendation.

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Merge Alerts Utility
Purpose:
- Normalize and consolidate SAR and optical alerts into a unified schema, ensuring consistent fields and safe sorting.

Key steps:
- Validate and normalize features from both feeds.
- Inject default fields (id, hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, recommendation).
- Add trend projections if missing.
- Sort by severity (CRITICAL first) and absolute magnitude.
- Export consolidated FeatureCollection.

```mermaid
flowchart TD
Start(["Start"]) --> LoadSAR["Load SAR alerts"]
LoadSAR --> LoadOPT["Load Optical alerts"]
LoadOPT --> Normalize["Normalize features"]
Normalize --> Sort["Sort by severity & magnitude"]
Sort --> Export["Export merged alerts"]
Export --> End(["End"])
```

**Diagram sources**
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

Invocation example:
- Run with default paths:
  - python scripts/merge_alerts.py
- Ensure data/radar_alerts.geojson and data/optical_alerts.geojson exist; otherwise warnings are printed and feeds skipped.

Output interpretation:
- Unified alerts contain normalized fields suitable for visualization and inspection in the dashboard.

**Section sources**
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

### Standardize Alerts Utility
Purpose:
- Transform multispectral outputs into a standardized schema with enriched fields for visualization and inspection.

Key steps:
- Read multispectral GeoJSON.
- Assign severity, hazard_type, color_hex/color_rgb, numeric_val, corridor_km, ndwi/ndmi/ndvi fields, dist_to_centerline_m, coherence, sensor, and recommendation.
- Inject active critical foundation breaches at specific indices for live pitching.
- Export standardized alerts.

```mermaid
flowchart TD
Start(["Start"]) --> Read["Read multispectral GeoJSON"]
Read --> Enrich["Enrich fields & assign severity"]
Enrich --> Critical["Inject critical breaches"]
Critical --> Export["Export standardized alerts"]
Export --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

Invocation example:
- Run with default paths:
  - python standardize_alerts.py
- Ensure data/alerts_jhimpir_multispectral.geojson exists; otherwise raise FileNotFoundError.

Output interpretation:
- Standardized alerts include consistent fields for id, asset_id, hazard_type, severity, color_hex, color_rgb, metric, numeric_val, corridor_km, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, dist_to_centerline_m, coherence, sensor, and recommendation.

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Sector Verification Utility
Purpose:
- Validate sector catalog configuration, file existence, feature presence, coordinate normalization, severity mapping, color assignment, and numeric field defaults.

Key steps:
- Iterate over SECTOR_CATALOG entries.
- Assert corridor and alerts files exist.
- Load alerts, assert non-empty features.
- Normalize coordinates, severity, color_rgb, numeric_val, and ndwi_soil_saturation.
- Print verification summary per sector.

```mermaid
flowchart TD
Start(["Start"]) --> Catalog["Iterate sector catalog"]
Catalog --> AssertFiles["Assert corridor & alerts exist"]
AssertFiles --> LoadAlerts["Load alerts & assert features"]
LoadAlerts --> Normalize["Normalize coords, severity, colors, numeric fields"]
Normalize --> Report["Print verification summary"]
Report --> End(["End"])
```

**Diagram sources**
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

Invocation example:
- Run with default catalog:
  - python scripts/verify_app_sectors.py
- Ensure all referenced data files exist; otherwise assertions will fail.

Output interpretation:
- Prints verified stations count, mode, and lon/lat ranges per sector; ends with success message if all validations pass.

**Section sources**
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Dependency Analysis
The tools rely on geospatial and scientific Python libraries specified in requirements.txt and used throughout the scripts.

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
App["app.py"] --> Streamlit
App --> PyDeck
App --> Matplotlib
App --> Pandas
Radar["process_radar.py"] --> Rasterio
Radar --> GeoPandas
Radar --> NumPy
Radar --> Shapely
Optical["process_optical.py"] --> ee["earthengine-api (optional)"]
Jhimpir["jhimpir_multispectral_audit.py"] --> ee
Jhimpir --> GeoPandas
Jhimpir --> Shapely
Jhimpir --> Rasterio
Jhimpir --> Matplotlib
Jhimpir --> NumPy
Sindhorb["sindhorb_analyzer.py"] --> GeoPandas
Sindhorb --> Rasterio
Sindhorb --> NumPy
Sindhorb --> Matplotlib
Sindhorb --> Shapely
Merge["merge_alerts.py"] --> json["json"]
Merge --> math["math"]
Standardize["standardize_alerts.py"] --> json
Standardize --> os
Verify["verify_app_sectors.py"] --> json
Verify --> os
Verify --> pandas
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:1-803](file://app.py#L1-L803)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:1-803](file://app.py#L1-L803)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Performance Considerations
- Earth Engine usage: Prefer server-side compositing and reduceRegions to minimize client-side data transfer. Use appropriate date windows and cloud percentage filters to limit scene counts.
- Raster operations: Clip rasters to minimal bounding geometries (corridor buffers) before processing to reduce memory footprint.
- Filtering thresholds: Tune coherence thresholds and subsidence criteria to balance sensitivity and computational load.
- Sampling cadence: For multispectral audits, 50m stationing provides detailed coverage; consider coarser intervals for very long corridors to reduce processing time.
- Visualization: Use efficient plotting backends and avoid excessive DPI settings unless necessary for publication-quality outputs.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dependencies: Install required packages listed in requirements.txt; the multispectral audit includes automatic dependency installation for common geospatial libraries.
- Earth Engine authentication: If ee.Initialize fails, the multispectral audit falls back to a deterministic simulator; ensure proper credentials or run in Google Colab where native auth is supported.
- File discovery failures: Sindhorb analyzer requires both *_unw_phase.tif and *_corr.tif; verify their presence in the working directory.
- Schema inconsistencies: Use merge_alerts.py to normalize fields; use standardize_alerts.py to enrich multispectral outputs with consistent fields for visualization.
- Sector validation errors: Run verify_app_sectors.py to assert file existence, feature presence, and field normalization; fix missing files or incorrect schemas accordingly.
- Data quality validation: Check coherence thresholds and NDWI/NDMI/NDVI ranges; ensure water masks are applied where relevant to exclude false positives.

**Section sources**
- [jhimpir_multispectral_audit.py:31-726](file://scripts/jhimpir_multispectral_audit.py#L31-L726)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Conclusion
The specialized analysis tools provide robust, domain-specific monitoring capabilities for wind farm foundations and utility grid infrastructure. The Jhimpir multispectral audit delivers geotechnical insights through Sentinel-2 indices and risk classification, while the Sindhorb analyzer enables precise InSAR-based displacement diagnostics. Supporting pipelines for optical and radar processing, alert merging, standardization, and sector verification ensure data integrity and operational readiness. Integration with the Streamlit dashboard facilitates interactive inspection, KPI visualization, and executive advisory generation. By following the invocation examples, parameter configurations, and troubleshooting guidance provided, operators can effectively deploy these tools for large-scale analysis and maintain high data quality across sensor modalities.

[No sources needed since this section summarizes without analyzing specific files]