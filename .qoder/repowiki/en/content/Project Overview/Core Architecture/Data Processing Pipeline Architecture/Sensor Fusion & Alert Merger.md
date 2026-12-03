# Sensor Fusion & Alert Merger

<cite>
**Referenced Files in This Document**
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [radar_alerts.geojson](file://data/radar_alerts.geojson)
- [optical_alerts.geojson](file://data/optical_alerts.geojson)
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
This document explains the sensor fusion and alert merger component that consolidates multiple satellite sensor feeds into cohesive telemetry datasets. It focuses on how Sentinel-1 InSAR geotechnical displacement data is merged with Sentinel-2 optical vegetation monitoring results to produce unified infrastructure health assessments. The documentation covers:
- The merge algorithm for combining radar-derived displacement measurements with optical-derived vegetation indices
- Fault tolerance mechanisms for missing data points and sensor failures
- Schema consolidation that aligns different sensor-specific properties into unified field definitions
- Practical examples showing fused outputs for comprehensive asset risk assessment
- Performance considerations for large-scale multi-sensor processing
- Error handling strategies for corrupted or incomplete sensor feeds

## Project Structure
The relevant code and data for this feature are organized as follows:
- Radar pipeline produces InSAR alerts from raster displacement and coherence rasters, outputting a GeoJSON FeatureCollection
- Optical pipeline queries Sentinel-2 imagery via Earth Engine, computes dual-season NDVI persistence, and outputs a GeoJSON FeatureCollection
- Merge script normalizes both inputs, enforces a unified schema, sorts by severity and magnitude, and writes a consolidated GeoJSON
- Standardization script enriches multispectral telemetry records with critical foundation breach tags and consistent fields

```mermaid
graph TB
subgraph "Radar Pipeline"
R1["process_radar.py"]
R2["data/radar_alerts.geojson"]
end
subgraph "Optical Pipeline"
O1["process_optical.py"]
O2["data/optical_alerts.geojson"]
end
M["scripts/merge_alerts.py"]
S["standardize_alerts.py"]
OUT["data/alerts.geojson"]
R1 --> R2
O1 --> O2
R2 --> M
O2 --> M
M --> OUT
S --> OUT
```

**Diagram sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [radar_alerts.geojson:1-545](file://data/radar_alerts.geojson#L1-L545)
- [optical_alerts.geojson:1-87](file://data/optical_alerts.geojson#L1-L87)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Core Components
- Radar alert extraction: Converts raw InSAR displacement and coherence rasters into normalized alert features with LOS and vertical rates, APS correction, and buffer zone classification
- Optical alert extraction: Uses Sentinel-2 L2A imagery to compute dual-season NDVI persistence within a 30m Right-of-Way buffer, producing vegetation intrusion alerts
- Schema normalization and merging: Validates and normalizes properties across both sensors, assigns default values, standardizes IDs, and sorts alerts by severity and magnitude
- Multispectral standardization: Enriches multispectral telemetry with critical foundation breach tags and consistent color and metric fields

Key responsibilities:
- Radar pipeline ensures atmospheric phase screen removal, line-of-sight to vertical conversion, persistent scatterer filtering, and distance-based zone labeling
- Optical pipeline performs seasonal compositing, NDVI thresholding, vectorization, and formatting of alerts
- Merge script guarantees robustness against missing files, coerces types, fills defaults, and enforces a unified schema
- Standardization script injects targeted critical conditions and harmonizes metadata for live pitching

**Section sources**
- [process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)
- [standardize_alerts.py:17-91](file://standardize_alerts.py#L17-L91)

## Architecture Overview
The system implements a two-stage pipeline:
- Stage 1: Independent sensor pipelines generate normalized GeoJSON alert collections
- Stage 2: A fault-tolerant merger consolidates these collections into a single dataset with unified schema and prioritized ordering

```mermaid
sequenceDiagram
participant Radar as "Radar Pipeline<br/>process_radar.py"
participant Optical as "Optical Pipeline<br/>process_optical.py"
participant Merger as "Alert Merger<br/>merge_alerts.py"
participant Store as "GeoJSON Store"
Radar->>Store : Write "data/radar_alerts.geojson"
Optical->>Store : Write "data/optical_alerts.geojson"
Merger->>Store : Read radar_alerts.geojson
Merger->>Store : Read optical_alerts.geojson
Merger->>Merger : Normalize and validate features
Merger->>Merger : Sort by severity and magnitude
Merger->>Store : Write "data/alerts.geojson"
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Detailed Component Analysis

### Radar Alert Extraction (Sentinel-1 InSAR)
The radar pipeline:
- Loads corridor geometry and masks displacement and coherence rasters to a 60m buffer around the centerline
- Removes a planar Atmospheric Phase Screen using high-coherence reference scatterers
- Converts Line-of-Sight displacement to vertical displacement using the incidence angle
- Applies strict persistent scatterer filtering based on coherence and annual LOS thresholds
- Computes distances to centerline, labels buffer zones, and sets severity based on rate and proximity
- Outputs normalized alert features including trend projections and recommendations

```mermaid
flowchart TD
Start(["Start"]) --> LoadCorridor["Load corridor geometry"]
LoadCorridor --> MaskRaster["Mask displacement and coherence rasters"]
MaskRaster --> RemoveAPS["Remove Atmospheric Phase Screen"]
RemoveAPS --> ConvertLOS["Convert LOS to Vertical Displacement"]
ConvertLOS --> FilterPS["Filter Persistent Scatterers"]
FilterPS --> ComputeDist["Compute Distance to Centerline"]
ComputeDist --> LabelZone["Label Buffer Zone"]
LabelZone --> SetSeverity["Set Severity Based on Rate and Proximity"]
SetSeverity --> Output["Output Normalized Alerts"]
Output --> End(["End"])
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)

### Optical Alert Extraction (Sentinel-2 MSI)
The optical pipeline:
- Initializes Earth Engine and ingests the corridor geometry
- Constructs a 30m statutory Right-of-Way buffer
- Composites pre-monsoon and post-monsoon Sentinel-2 L2A images
- Computes NDVI for each season and applies a phenological persistence condition
- Vectorizes persistent woody canopy clusters and formats alerts with standardized fields

```mermaid
flowchart TD
Start(["Start"]) --> InitEE["Initialize Earth Engine"]
InitEE --> BufferRoW["Construct 30m RoW Buffer"]
BufferRoW --> CompositeDry["Composite Pre-Monsoon Imagery"]
CompositeDry --> CompositeWet["Composite Post-Monsoon Imagery"]
CompositeWet --> ComputeNDVI["Compute Seasonal NDVI"]
ComputeNDVI --> PersistenceFilter["Apply Phenological Persistence Filter"]
PersistenceFilter --> Vectorize["Vectorize Canopy Clusters"]
Vectorize --> FormatAlerts["Format Alerts with Unified Fields"]
FormatAlerts --> Output["Output Normalized Alerts"]
Output --> End(["End"])
```

**Diagram sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

**Section sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

### Schema Consolidation and Merge Algorithm
The merge algorithm:
- Reads both radar and optical GeoJSON files; handles missing files gracefully
- Normalizes each feature’s geometry and properties, enforcing consistent types and defaults
- Assigns standardized IDs, hazard types, sensor names, metrics, and recommendations
- Ensures presence of trend dates/values and trend type based on hazard context
- Sorts all features so CRITICAL severity appears first, followed by descending absolute numeric value
- Rewrites a unified FeatureCollection with sequential IDs

```mermaid
flowchart TD
Start(["Start"]) --> LoadRadar["Load Radar Alerts"]
LoadRadar --> LoadOptical["Load Optical Alerts"]
LoadOptical --> Normalize["Normalize Geometry and Properties"]
Normalize --> Defaults["Fill Missing Fields with Defaults"]
Defaults --> EnsureTrends["Ensure Trend Dates/Values and Type"]
EnsureTrends --> Sort["Sort by Severity and Magnitude"]
Sort --> ReassignIDs["Reassign Sequential IDs"]
ReassignIDs --> WriteOut["Write Unified GeoJSON"]
WriteOut --> End(["End"])
```

**Diagram sources**
- [merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

**Section sources**
- [merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

### Multispectral Standardization
The standardization script:
- Reads a multispectral GeoJSON and maps indices to critical foundation breach tags at specific locations
- Assigns severity, hazard type, color codes, displacement metrics, and recommendations per rule set
- Produces a standardized FeatureCollection with consistent fields for visualization and analysis

```mermaid
flowchart TD
Start(["Start"]) --> ReadInput["Read Multispectral GeoJSON"]
ReadInput --> MapCritical["Map Critical Indices to Foundation Breach Tags"]
MapCritical --> Classify["Classify Severity and Hazard Type"]
Classify --> EnrichFields["Enrich Color, Metric, and Recommendation Fields"]
EnrichFields --> WriteStandardized["Write Standardized GeoJSON"]
WriteStandardized --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:17-91](file://standardize_alerts.py#L17-L91)

**Section sources**
- [standardize_alerts.py:17-91](file://standardize_alerts.py#L17-L91)

### Practical Example: Fusing Radar Displacement with Optical Vegetation Indices
- Radar alerts provide LOS and vertical subsidence rates, coherence, and distance-to-centerline metrics
- Optical alerts provide NDVI values indicating persistent woody canopy within the 30m RoW
- After normalization, both feeds share common fields such as id, hazard_type, severity, numeric_val, coherence, dist_to_centerline_m, buffer_zone, sensor, recommendation, trend_type, trend_dates, and trend_values
- The merger sorts alerts so critical geotechnical risks appear first, then optical vegetation intrusions, enabling prioritized inspection workflows

Example characteristics:
- Radar example: Negative LOS rates indicate subsidence; severity increases when close to centerline and exceeding thresholds
- Optical example: NDVI above thresholds indicates persistent vegetation requiring trimming or clearance
- Unified output enables combined risk scoring and actionable recommendations per asset sector

**Section sources**
- [radar_alerts.geojson:1-545](file://data/radar_alerts.geojson#L1-L545)
- [optical_alerts.geojson:1-87](file://data/optical_alerts.geojson#L1-L87)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Dependency Analysis
- Radar pipeline depends on numpy, rasterio, geopandas, shapely for raster masking, linear algebra, and geometry operations
- Optical pipeline depends on earthengine-api for cloud-based image collection access and computation
- Merge script depends only on json and math for validation, normalization, and sorting
- Standardization script depends on json and os for file I/O and directory creation

```mermaid
graph LR
NP["numpy"]
RS["rasterio"]
GP["geopandas"]
SH["shapely"]
EE["earthengine-api"]
PR["process_radar.py"]
PO["process_optical.py"]
MA["merge_alerts.py"]
SA["standardize_alerts.py"]
PR --> NP
PR --> RS
PR --> GP
PR --> SH
PO --> EE
MA --> |reads| PR
MA --> |reads| PO
SA --> |writes| MA
```

**Diagram sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Performance Considerations
- Radar pipeline:
  - Raster masking and APS fitting scale with raster size; use appropriate resolution and buffer sizes
  - Persistent scatterer filtering reduces output volume; consider adaptive thresholds for varying coherence
  - Limiting output to a fixed number of alerts prevents excessive JSON payloads
- Optical pipeline:
  - Earth Engine computations are server-side; ensure filters reduce data volume (cloud percentage, date ranges)
  - Vectorization parameters (scale, maxPixels) impact performance; tune for region size and complexity
- Merge script:
  - Sorting by severity and magnitude is O(n log n); acceptable for typical alert counts
  - Normalization is linear in the number of features; ensure consistent property keys to avoid branching overhead
- General:
  - Batch processing can be parallelized across corridors or regions
  - Caching intermediate GeoJSON files avoids reprocessing when inputs are unchanged

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing radar or optical input files:
  - The merger logs warnings and continues with available feeds; verify file paths and generation steps
- Earth Engine authentication failure:
  - The optical pipeline attempts interactive authentication; ensure credentials are configured in the environment
- Corrupted or incomplete GeoJSON:
  - The merger validates geometry coordinates and coerces numeric fields; malformed entries may cause exceptions during parsing
  - Ensure features include required keys like geometry and properties; otherwise defaults are applied
- Unexpected severity or metric values:
  - Check threshold logic in radar and optical pipelines; adjust coherence and NDVI cutoffs as needed
  - Confirm trend dates/values are present; defaults are generated if missing

Operational checks:
- Validate that radar_alerts.geojson and optical_alerts.geojson exist before running the merger
- Inspect output alerts.geojson for consistent IDs, severity distribution, and non-null numeric values
- Review logs for APS bias estimates and Earth Engine session initialization messages

**Section sources**
- [merge_alerts.py:43-61](file://scripts/merge_alerts.py#L43-L61)
- [process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [process_radar.py:45-47](file://scripts/process_radar.py#L45-L47)

## Conclusion
The sensor fusion and alert merger component integrates Sentinel-1 InSAR geotechnical displacement data with Sentinel-2 optical vegetation monitoring to deliver unified, prioritized infrastructure health assessments. The merge algorithm enforces schema consistency, handles missing data gracefully, and orders alerts by severity and magnitude. Fault tolerance mechanisms ensure resilience against missing files and partial inputs, while performance optimizations keep processing efficient for large-scale deployments. By fusing radar-derived displacement measurements with optical-derived vegetation indices, operators gain comprehensive insights for proactive maintenance and risk mitigation.

[No sources needed since this section summarizes without analyzing specific files]