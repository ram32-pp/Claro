# Satellite Data Processing Pipeline

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [requirements.txt](file://requirements.txt)
- [data/alerts_jhimpir_multispectral.geojson](file://data/alerts_jhimpir_multispectral.geojson)
- [data/radar_alerts.geojson](file://data/radar_alerts.geojson)
- [data/optical_alerts.geojson](file://data/optical_alerts.geojson)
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
9. [Configuration Reference](#configuration-reference)
10. [Validation Procedures](#validation-procedures)
11. [Conclusion](#conclusion)

## Introduction
This document explains the satellite data processing pipeline that fuses radar and optical observations into standardized, actionable alerts for infrastructure monitoring. The system supports:
- Radar processing of Sentinel-1 InSAR data with atmospheric phase screen correction, displacement analysis, and severity classification.
- Optical processing using Sentinel-2 imagery to detect vegetation encroachment through dual-season phenological analysis.
- A standardization layer that consolidates multi-spectral alerts into unified GeoJSON schemas with fault tolerance.
- An interactive Streamlit application that visualizes fused telemetry, filters by sensor and severity, and exports operational outputs.

The pipeline is designed so raw satellite inputs flow through processing stages and produce standardized GeoJSON outputs consumed by the visualization and advisory components.

## Project Structure
At a high level, the repository contains:
- Application entry point and UI logic.
- Standalone processing scripts for radar and optical sensors.
- A standardization script for multispectral alert enrichment.
- A merge script that consolidates radar and optical alerts into a unified schema.
- Sample GeoJSON datasets representing corridor geometry and processed alerts.
- Dependency definitions for Python packages.

```mermaid
graph TB
App["Streamlit Application<br/>app.py"] --> FusedAlerts["Unified Alerts<br/>data/alerts.geojson"]
Radar["Radar Engine<br/>scripts/process_radar.py"] --> RadarAlerts["Radar Alerts<br/>data/radar_alerts.geojson"]
Optical["Optical Engine<br/>scripts/process_optical.py"] --> OpticalAlerts["Optical Alerts<br/>data/optical_alerts.geojson"]
Standardizer["Multispectral Standardizer<br/>standardize_alerts.py"] --> JhimpirAlerts["Jhimpir Multispectral Alerts<br/>data/alerts_jhimpir.geojson"]
Merge["Alert Merger<br/>scripts/merge_alerts.py"] --> FusedAlerts
JhimpirRaw["Jhimpir Raw Multispectral Input<br/>data/alerts_jhimpir_multispectral.geojson"] --> Standardizer
Corridor["Corridor Geometry<br/>data/corridor.geojson"] --> Radar
Corridor --> Optical
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/process_radar.py:120-127](file://scripts/process_radar.py#L120-L127)
- [scripts/process_optical.py:117-121](file://scripts/process_optical.py#L117-L121)
- [standardize_alerts.py:5-12](file://standardize_alerts.py#L5-L12)
- [scripts/merge_alerts.py:78-83](file://scripts/merge_alerts.py#L78-L83)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
The pipeline has four core components:
- Radar processing engine: extracts persistent scatterers, removes atmospheric phase screens, computes line-of-sight and vertical displacement rates, and classifies severity within buffer zones.
- Optical processing engine: queries Sentinel-2 harmonized surface reflectance, constructs seasonal composites, applies a dual-season woody canopy filter, and vectorizes encroachments inside a right-of-way buffer.
- Standardization engine: transforms multispectral input features into a unified schema with consistent identifiers, severity normalization, color coding, metrics, and recommendations.
- Alert merger: loads radar and optical GeoJSON feeds, validates and normalizes properties, sorts by severity and metric magnitude, and writes a consolidated FeatureCollection.

Key responsibilities:
- Radar engine produces geotechnical subsidence alerts with APS-corrected displacement and coherence filtering.
- Optical engine produces vegetation intrusion alerts based on NDVI persistence across dry and wet seasons.
- Standardizer enriches multispectral alerts with severity, hazard type, asset naming, and fusion metadata.
- Merger ensures fault tolerance when one or both sensor feeds are missing and enforces a common schema.

**Section sources**
- [scripts/process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

## Architecture Overview
The end-to-end flow from raw satellite data to standardized GeoJSON outputs is as follows:

```mermaid
sequenceDiagram
participant User as "Operator"
participant Radar as "Radar Engine"
participant Optical as "Optical Engine"
participant Standardizer as "Standardizer"
participant Merger as "Alert Merger"
participant App as "Streamlit App"
participant FS as "Filesystem"
User->>Radar : Run radar processing
Radar->>FS : Read corridor and raster inputs
Radar->>FS : Write radar_alerts.geojson
User->>Optical : Run optical processing
Optical->>FS : Query Earth Engine and write optical_alerts.geojson
User->>Standardizer : Run multispectral standardization
Standardizer->>FS : Read alerts_jhimpir_multispectral.geojson
Standardizer->>FS : Write alerts_jhimpir.geojson
User->>Merger : Merge radar and optical alerts
Merger->>FS : Read radar_alerts.geojson and optical_alerts.geojson
Merger->>FS : Write alerts.geojson
App->>FS : Load sector corridor and alerts
App-->>User : Display fused telemetry and advisories
```

**Diagram sources**
- [scripts/process_radar.py:120-127](file://scripts/process_radar.py#L120-L127)
- [scripts/process_optical.py:117-121](file://scripts/process_optical.py#L117-L121)
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)
- [scripts/merge_alerts.py:78-83](file://scripts/merge_alerts.py#L78-L83)
- [app.py:447-459](file://app.py#L447-L459)

## Detailed Component Analysis

### Radar Processing Engine (Sentinel-1 InSAR)
The radar engine performs:
- Atmospheric Phase Screen removal using a planar ramp fit over high-coherence pixels.
- Conversion from line-of-sight displacement to vertical displacement using an incidence angle.
- Annual rate computation based on baseline days.
- Persistent scatterer filtering with coherence thresholds and displacement cutoffs.
- Buffer zone classification relative to the corridor centerline.
- Severity classification based on annual LOS rate and proximity to the centerline.
- Output of standardized GeoJSON features including trend projections and recommendations.

```mermaid
flowchart TD
Start(["Start Radar Processing"]) --> Load["Load Corridor and Rasters"]
Load --> APS["Remove Atmospheric Phase Screen<br/>Planar Ramp Fit"]
APS --> Convert["Convert LOS to Vertical Displacement"]
Convert --> Rates["Compute Annual LOS and Vertical Rates"]
Rates --> Filter["Apply Coherence and Displacement Filters"]
Filter --> Zone["Classify Buffer Zones"]
Zone --> Severity["Assign Severity Based on Rate and Distance"]
Severity --> Output["Write Radar Alerts GeoJSON"]
Output --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

Key implementation details:
- APS removal uses least-squares fitting over valid pixels above a coherence threshold.
- Incidence angle conversion scales LOS displacement to vertical displacement.
- Strict persistent scatterer filtering uses coherence >= 0.65 and negative annual LOS thresholds; a relaxed fallback uses lower thresholds if no strict matches exist.
- Sampling step limits output to a manageable number of alerts per run.
- Recommendations are generated conditionally based on severity and distance to centerline.

**Section sources**
- [scripts/process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)
- [data/radar_alerts.geojson:1-200](file://data/radar_alerts.geojson#L1-L200)

### Optical Processing Engine (Sentinel-2 Vegetation Encroachment)
The optical engine implements a dual-season phenological filter:
- Initializes Google Earth Engine and authenticates if needed.
- Reads corridor geometry and constructs a 30-meter statutory right-of-way buffer.
- Queries Sentinel-2 Harmonized Top-of-Canopy Reflectance for two seasons:
  - Pre-monsoon peak arid summer.
  - Post-monsoon maximum biomass surge.
- Computes NDVI for each season and applies a persistence condition requiring green foliage during drought and higher biomass post-monsoon.
- Vectorizes persistent woody canopy clusters within the buffer.
- Formats alerts with hazard type, severity, metric, buffer zone, sensor metadata, and recommendations.

```mermaid
flowchart TD
StartO(["Start Optical Processing"]) --> EEInit["Initialize Earth Engine"]
EEInit --> Buffer["Construct 30m RoW Buffer"]
Buffer --> SeasonDry["Query Dry Season Composite"]
SeasonDry --> SeasonWet["Query Wet Season Composite"]
SeasonWet --> NDVIs["Compute NDVI_Dry and NDVI_Wet"]
NDVIs --> Persist["Apply Persistence Condition"]
Persist --> Vectorize["Vectorize Canopy Clusters"]
Vectorize --> Format["Format Alerts and Metadata"]
Format --> OutputO["Write Optical Alerts GeoJSON"]
OutputO --> EndO(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

Key implementation details:
- Cloud filtering restricts imagery to low cloud coverage periods.
- Median compositing reduces noise and stabilizes NDVI values.
- Persistence mask separates perennial woody canopy from seasonal crops.
- Vectorization returns centroids within the buffer zone.
- Severity is assigned based on mean NDVI value.

**Section sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [data/optical_alerts.geojson:1-87](file://data/optical_alerts.geojson#L1-L87)

### Multispectral Standardization Process
The standardization process converts raw multispectral alerts into a unified schema:
- Reads the multispectral input file and iterates over features.
- Normalizes key fields such as corridor kilometer, NDWI, NDMI, NDVI, and coordinates.
- Assigns severity, hazard type, asset ID, color codes, numeric metrics, and recommendations.
- Injects critical foundation breach scenarios for specific indices to support live pitching.
- Writes a standardized FeatureCollection with consistent property names.

```mermaid
flowchart TD
StartS(["Start Standardization"]) --> ReadInput["Read Multispectral Input"]
ReadInput --> Iterate["Iterate Features"]
Iterate --> Normalize["Normalize Properties and Coordinates"]
Normalize --> Classify["Assign Severity and Hazard Type"]
Classify --> Enrich["Inject Critical Scenarios and Metrics"]
Enrich --> WriteOutput["Write Standardized GeoJSON"]
WriteOutput --> EndS(["End"])
```

**Diagram sources**
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)

Key implementation details:
- Critical indices map to specific turbine pad IDs and force CRITICAL severity with explicit recommendations.
- Default WARNING and NOMINAL branches assign descriptive hazard types and recommendations.
- Color hex and RGB values are set consistently for visualization.
- Sensor field indicates fusion of Sentinel-1 InSAR and Sentinel-2 GEE outputs.

**Section sources**
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [data/alerts_jhimpir_multispectral.geojson:1-200](file://data/alerts_jhimpir_multispectral.geojson#L1-L200)

### Alert Consolidation and Fault Tolerance
The merger consolidates radar and optical alerts into a unified schema:
- Validates and normalizes feature properties, ensuring required fields exist and have correct types.
- Defaults missing trend dates and values based on the primary metric.
- Handles FileNotFoundError gracefully for either sensor feed.
- Sorts features by severity and absolute metric magnitude.
- Rewrites IDs to a sequential unified format.
- Outputs a consolidated FeatureCollection.

```mermaid
flowchart TD
StartM(["Start Merge"]) --> LoadSAR["Load Radar Alerts"]
LoadSAR --> ValidateSAR["Validate and Normalize SAR Features"]
ValidateSAR --> LoadOPT["Load Optical Alerts"]
LoadOPT --> ValidateOPT["Validate and Normalize OPT Features"]
ValidateOPT --> Combine["Combine All Features"]
Combine --> Sort["Sort by Severity and Metric Magnitude"]
Sort --> ReID["Rewrite Unified IDs"]
ReID --> WriteMerge["Write Consolidated GeoJSON"]
WriteMerge --> EndM(["End"])
```

**Diagram sources**
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

Key implementation details:
- Missing files result in warnings rather than failures, enabling partial pipeline runs.
- Trend inference uses linear scaling factors for temporal projection.
- Buffer zone is explicitly set for optical features to indicate statutory right-of-way.

**Section sources**
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

### Application Integration and Visualization
The Streamlit application integrates processed alerts and corridor data:
- Selects a monitoring sector and resolves corresponding corridor and alerts paths.
- Loads GeoJSON with mtime-based caching to avoid stale reads.
- Builds a DataFrame from alert features, normalizing severity, colors, sensor flags, and metrics.
- Applies layer and severity filters.
- Renders a PyDeck map with corridor paths and telemetry scatter points.
- Provides an inspector panel showing fused metrics, right-of-way offset gauge, time-series sparkline, and maintenance directives.
- Exports CSV work orders and PDF executive advisories.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Cache as "Cached Loader"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : Select Sector and Filters
App->>Cache : Load Corridor and Alerts
Cache-->>App : GeoJSON DataFrames
App->>Map : Render Layers and View State
App->>Inspector : Populate Metrics and Directives
User->>Inspector : Select Station
Inspector-->>User : Show Time Series and Advisory
User->>App : Export CSV or PDF
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

Key implementation details:
- Sector catalog maps sector names to corridor and alerts file paths.
- File resolution includes fallback paths and alternate naming conventions.
- Severity normalization ensures only CRITICAL, WARNING, and NOMINAL values are used.
- Sensor detection flags determine whether features belong to InSAR or optical layers.
- Zoom level adapts to coordinate span for optimal map framing.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The pipeline depends on geospatial and visualization libraries:
- Geopandas and Shapely for vector operations.
- Rasterio for raster masking and transformation.
- NumPy for numerical computations.
- Pandas for tabular manipulation.
- Streamlit and PyDeck for interactive visualization.
- Matplotlib for chart generation.
- Folium and Plotly for optional mapping and plotting utilities.

```mermaid
graph TB
RadarLibs["Geopandas, Rasterio, Shapely, NumPy"] --> RadarEngine["Radar Engine"]
OptLibs["Earth Engine API"] --> OpticalEngine["Optical Engine"]
VizLibs["Streamlit, PyDeck, Matplotlib"] --> AppLayer["Application Layer"]
DataLibs["Pandas, JSON"] --> Standardizer["Standardizer"]
DataLibs --> Merger["Merger"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/process_optical.py:10-12](file://scripts/process_optical.py#L10-L12)
- [app.py:7-14](file://app.py#L7-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Radar processing uses raster masking and cropping to reduce computational load to the corridor buffer area.
- Persistent scatterer sampling step limits the number of output alerts, preventing excessive I/O and rendering overhead.
- Optical processing relies on Earth Engine’s server-side compositing and vectorization, reducing local memory pressure.
- Streamlit caching avoids reloading GeoJSON files on reruns unless modification times change.
- Map zoom calculation adapts to coordinate span to balance detail and performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing radar raster inputs: Ensure radar dispersion and correlation rasters exist at expected paths before running the radar engine.
- Earth Engine authentication failure: The optical engine attempts automatic authentication; verify credentials and project access if initialization fails.
- Empty alert outputs: Check threshold settings for coherence and displacement; adjust fallback thresholds if strict filtering yields no results.
- Missing merged alerts: Confirm both radar and optical GeoJSON files exist; the merger will warn and skip missing feeds but still produce partial outputs.
- Stale visualization data: Clear Streamlit cache or modify input files to invalidate cached GeoJSON reads.

**Section sources**
- [scripts/process_radar.py:120-127](file://scripts/process_radar.py#L120-L127)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/merge_alerts.py:43-61](file://scripts/merge_alerts.py#L43-L61)
- [app.py:318-322](file://app.py#L318-L322)

## Configuration Reference
Thresholds, buffer zones, and sensor-specific parameters:
- Radar engine:
  - Incidence angle: 39.2 degrees for Sentinel-1 IW mid-swath.
  - Coherence threshold: 0.65 for strict persistent scatterer filtering; fallback uses 0.50.
  - Annual LOS cutoff: -10 mm/yr strict; fallback -5 mm/yr.
  - Buffer zone: 60 meters around corridor centerline.
  - Baseline days: configurable parameter controlling annual rate scaling.
- Optical engine:
  - Right-of-way buffer: 30 meters.
  - Cloud coverage filter: less than 15%.
  - NDVI persistence thresholds: dry season >= 0.35; wet season >= 0.45.
  - Mean NDVI severity threshold: > 0.60 for CRITICAL.
- Standardizer:
  - Critical index injection: predefined indices mapped to turbine pad IDs and forced CRITICAL severity.
  - Default severity assignment: WARNING if NDWI > 0.05 or periodic index condition; otherwise NOMINAL.
- Merger:
  - Severity normalization: defaults to WARNING if invalid.
  - Sorting: CRITICAL first, then by absolute numeric value descending.
- Application:
  - Sector catalog: maps sectors to corridor and alerts files.
  - Layer filters: toggle InSAR and optical layers.
  - Severity filter: multiselect for CRITICAL, WARNING, NOMINAL.
  - ROI simulator: adjustable outage cost slider affecting displayed risk posture.

**Section sources**
- [scripts/process_radar.py:10-127](file://scripts/process_radar.py#L10-L127)
- [scripts/process_optical.py:32-115](file://scripts/process_optical.py#L32-L115)
- [standardize_alerts.py:20-89](file://standardize_alerts.py#L20-L89)
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)
- [app.py:237-284](file://app.py#L237-L284)

## Validation Procedures
Recommended validation steps:
- Verify radar alert GeoJSON structure: ensure each feature has Point geometry, required properties like id, hazard_type, severity, numeric_val, coherence, dist_to_centerline_m, and sensor.
- Verify optical alert GeoJSON structure: ensure hazard_type indicates vegetation intrusion, buffer_zone indicates statutory right-of-way, and metric reflects NDVI values.
- Validate standardized multispectral alerts: confirm presence of normalized fields such as ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, and consistent color_hex/color_rgb.
- Check merged alerts: ensure all features share a unified schema, sequential IDs, and consistent trend_dates/trend_values.
- Inspect application display: confirm filtered layers render correctly, severity badges match values, and inspector metrics align with underlying GeoJSON properties.

**Section sources**
- [data/radar_alerts.geojson:1-200](file://data/radar_alerts.geojson#L1-L200)
- [data/optical_alerts.geojson:1-87](file://data/optical_alerts.geojson#L1-L87)
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)
- [scripts/merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)
- [app.py:325-388](file://app.py#L325-L388)

## Conclusion
The satellite data processing pipeline integrates radar and optical sensors to produce standardized, actionable alerts for infrastructure resilience. The radar engine delivers APS-corrected displacement analysis with robust severity classification, while the optical engine identifies persistent woody canopy encroachment through dual-season phenology. The standardization and merging layers ensure fault-tolerant consolidation into unified GeoJSON schemas, enabling reliable visualization and operational decision-making in the Streamlit application. Proper configuration of thresholds, buffer zones, and sensor-specific parameters allows operators to tailor detection sensitivity and operational focus to their corridor requirements.