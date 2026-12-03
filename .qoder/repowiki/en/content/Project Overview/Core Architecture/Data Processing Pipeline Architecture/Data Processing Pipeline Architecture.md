# Data Processing Pipeline Architecture

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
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
This document describes the architectural design of a modular data processing pipeline for multi-sensor satellite telemetry and infrastructure diagnostics. The system fuses radar (InSAR) geotechnical measurements with optical vegetation monitoring to produce unified, standardized alerts in GeoJSON format. It also provides an interactive dashboard that visualizes fused telemetry, supports severity-based filtering, and exports operational advisories.

Key objectives:
- Separate radar processing, optical processing, and alert standardization into modular components.
- Standardize heterogeneous sensor schemas into a consistent GeoJSON schema with normalized severity classification.
- Merge multiple sensor feeds with fault tolerance and validation.
- Integrate external services such as Google Earth Engine while maintaining robust fallback behavior.
- Combine InSAR subsidence signals with optical vegetation indices into cohesive telemetry metrics for decision-making.

## Project Structure
The repository is organized around a Streamlit application for visualization and a set of scripts for processing and standardization:
- Application layer: Streamlit UI for sector selection, map visualization, inspector views, and export actions.
- Processing layer: Radar and optical pipelines producing GeoJSON alert files.
- Standardization layer: Schema normalization and fusion of multi-spectral outputs.
- Data layer: GeoJSON datasets representing corridors and alerts.

```mermaid
graph TB
subgraph "Application Layer"
APP["Streamlit App<br/>app.py"]
end
subgraph "Processing Layer"
RADAR["Radar Processor<br/>scripts/process_radar.py"]
OPTICAL["Optical Processor<br/>scripts/process_optical.py"]
AUDIT["Multispectral Audit<br/>scripts/jhimpir_multispectral_audit.py"]
end
subgraph "Standardization Layer"
STD["Alert Standardizer<br/>standardize_alerts.py"]
MERGE["Merge Alerts<br/>scripts/merge_alerts.py"]
end
subgraph "Data Layer"
DATA["GeoJSON Datasets<br/>data/*.geojson"]
end
APP --> DATA
RADAR --> DATA
OPTICAL --> DATA
AUDIT --> DATA
STD --> DATA
MERGE --> DATA
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Radar processor: Extracts APS-corrected InSAR displacement, computes LOS and vertical rates, applies coherence thresholds, and emits radar-specific GeoJSON alerts.
- Optical processor: Uses Google Earth Engine to compute dual-season NDVI persistence within a statutory Right-of-Way buffer, emitting optical-specific GeoJSON alerts.
- Multispectral audit: Orchestrates Sentinel-2 L2A harmonized imagery, computes NDWI/NDMI/NDVI/NDBI indices along corridor stationing, classifies risks, and exports standardized GeoJSON plus executive plots.
- Alert standardizer: Normalizes multispectral outputs into a unified schema with consistent severity, color coding, and recommendation fields.
- Merge alerts: Consolidates radar and optical alerts into a single validated GeoJSON FeatureCollection with safe defaults and sorting by severity and magnitude.
- Streamlit app: Loads standardized alerts, builds a DataFrame, filters by sensor layers and severity, renders PyDeck maps, and generates PDF advisories.

**Section sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:318-388](file://app.py#L318-L388)

## Architecture Overview
The pipeline follows a modular architecture with clear separation between ingestion, processing, standardization, and visualization. External integration points include Google Earth Engine for optical analytics and rasterio/geopandas for radar raster-vector operations.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App"
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant GEE as "Google Earth Engine"
participant Std as "Alert Standardizer"
participant Merge as "Merge Alerts"
participant Data as "GeoJSON Store"
User->>App : Select Sector & Filters
App->>Data : Load Corridor & Alerts
App-->>User : Render Map & Inspector
Note over Radar,GEE : Offline or Cloud Processing Paths
Radar->>Data : Write radar_alerts.geojson
Optical->>GEE : Query Sentinel-2 L2A Harmonized
GEE-->>Optical : Computed Indices & Vectors
Optical->>Data : Write optical_alerts.geojson
Std->>Data : Read multispectral GeoJSON
Std->>Data : Write standardized alerts_jhimpir.geojson
Merge->>Data : Read radar_alerts.geojson
Merge->>Data : Read optical_alerts.geojson
Merge->>Data : Write alerts.geojson
```

**Diagram sources**
- [app.py:318-388](file://app.py#L318-L388)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Detailed Component Analysis

### Radar Processing Module
Responsibilities:
- Load corridor vector and clip InSAR displacement/coherence rasters.
- Remove Atmospheric Phase Screen using planar fitting on high-coherence pixels.
- Convert Line-of-Sight displacement to vertical rate; compute annualized rates.
- Apply strict persistent scatterer filter based on coherence and thresholded displacement.
- Emit radar GeoJSON features with severity classification, buffer zones, and recommendations.

Complexity considerations:
- Raster clipping and masking are O(N_pixels).
- Planar APS fit uses least squares on valid pixels; complexity depends on number of high-coherence points.
- Sampling step controls output feature count to limit dataset size.

Error handling:
- Graceful handling when no valid pixels meet thresholds by relaxing criteria.
- Distance checks ensure alerts remain within corridor buffer.

```mermaid
flowchart TD
Start(["Start Radar Processing"]) --> LoadCorridor["Load Corridor Vector"]
LoadCorridor --> ClipDisp["Clip Displacement Raster"]
ClipDisp --> ClipCoh["Clip Coherence Raster"]
ClipCoh --> APSFit["Fit & Remove Planar APS Ramp"]
APSFit --> ComputeRates["Compute LOS & Vertical Rates"]
ComputeRates --> FilterPS["Apply Persistent Scatterer Filter"]
FilterPS --> CheckEmpty{"Any Valid Points?"}
CheckEmpty --> |No| RelaxThreshold["Relax Thresholds"]
RelaxThreshold --> FilterPS
CheckEmpty --> |Yes| SamplePoints["Sample Points Along Corridor"]
SamplePoints --> Classify["Classify Severity & Zone"]
Classify --> EmitGeoJSON["Emit Radar GeoJSON"]
EmitGeoJSON --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Optical Processing Module
Responsibilities:
- Initialize Google Earth Engine with project credentials.
- Construct a 30m Right-of-Way buffer around the corridor.
- Query Sentinel-2 L2A Harmonized imagery for two seasons (pre-monsoon and post-monsoon).
- Compute NDVI per season and apply phenological persistence mask to identify woody canopy.
- Vectorize centroids and format alerts with hazard type, severity, and recommendations.

External integration:
- Earth Engine authentication and initialization with fallback to local simulation if unavailable.
- Server-side computation reduces client load and leverages cloud-scale indexing.

```mermaid
sequenceDiagram
participant Proc as "Optical Processor"
participant EE as "Earth Engine"
participant Store as "GeoJSON Store"
Proc->>EE : Initialize(project_id)
EE-->>Proc : Session Ready
Proc->>EE : Buffer 30m RoW
Proc->>EE : Query S2 SR Harmonized (Dry Season)
Proc->>EE : Query S2 SR Harmonized (Wet Season)
EE-->>Proc : Median Composites
Proc->>EE : Compute NDVI_DRY & NDVI_WET
Proc->>EE : Apply Persistence Mask
EE-->>Proc : Persisted Woody Canopy Zones
Proc->>EE : Reduce to Vectors (Centroids)
EE-->>Proc : Vector Features
Proc->>Store : Write optical_alerts.geojson
```

**Diagram sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

**Section sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

### Multispectral Audit Module
Responsibilities:
- Bootstrap dependencies and authenticate Earth Engine.
- Load or synthesize corridor geometry for Jhimpir wind corridor.
- Generate geodesic stationing at 50m intervals.
- Execute Sentinel-2 L2A pipeline with QA60/SCL masking and compute NDWI/NDMI/NDVI/NDBI indices.
- Fallback to deterministic terrain simulator if Earth Engine is unavailable.
- Classify infrastructure risks and export standardized GeoJSON and executive charts.

Robustness:
- Handles missing assets by generating canonical corridor.
- Provides synthetic telemetry calibrated to regional topography when GEE is not available.

```mermaid
flowchart TD
Init["Initialize Dependencies & EE"] --> Asset["Load or Create Jhimpir Asset"]
Asset --> Station["Geodesic 50m Stationing"]
Station --> GEEPath{"EE Available?"}
GEEPath --> |Yes| S2Pipeline["Execute Sentinel-2 L2A Pipeline"]
GEEPath --> |No| Simulate["Simulate Telemetry"]
S2Pipeline --> Classify["Classify Risks"]
Simulate --> Classify
Classify --> ExportGeoJSON["Export Multispectral GeoJSON"]
ExportGeoJSON --> ExportChart["Export Executive Chart"]
ExportChart --> Done(["Done"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:31-51](file://scripts/jhimpir_multispectral_audit.py#L31-L51)
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:31-51](file://scripts/jhimpir_multispectral_audit.py#L31-L51)
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)

### Alert Standardization Process
Purpose:
- Normalize heterogeneous multispectral outputs into a unified GeoJSON schema.
- Assign consistent severity classifications (CRITICAL, WARNING, NOMINAL) and color codes.
- Inject enriched metadata including asset IDs, hazard types, metric strings, numeric values, coherence, distance to centerline, and actionable recommendations.

Process highlights:
- Reads multispectral GeoJSON input and iterates through features.
- Applies rule-based severity assignment with special cases for critical foundation breaches.
- Outputs standardized GeoJSON with consistent property names and values.

```mermaid
flowchart TD
Start(["Read Multispectral GeoJSON"]) --> Iterate["Iterate Features"]
Iterate --> RuleCheck{"Critical Index Match?"}
RuleCheck --> |Yes| SetCritical["Set CRITICAL Severity & Metadata"]
RuleCheck --> |No| MoistureCheck{"NDWI > 0.05 or Periodic?"}
MoistureCheck --> |Yes| SetWarning["Set WARNING Severity & Metadata"]
MoistureCheck --> |No| SetNominal["Set NOMINAL Severity & Metadata"]
SetCritical --> BuildFeature["Build Standardized Feature"]
SetWarning --> BuildFeature
SetNominal --> BuildFeature
BuildFeature --> Collect["Collect Features"]
Collect --> WriteOut["Write Standardized GeoJSON"]
WriteOut --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)

**Section sources**
- [standardize_alerts.py:14-89](file://standardize_alerts.py#L14-L89)

### Merge Alerts Functionality
Purpose:
- Consolidate radar and optical alerts into a single validated GeoJSON FeatureCollection.
- Provide fault tolerance by skipping missing feeds with warnings.
- Normalize properties with safe defaults and generate trend series where absent.
- Sort alerts by severity (CRITICAL first) and absolute magnitude of numeric value.

Validation and normalization:
- Ensures coordinates are rounded and valid.
- Sets default hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, and recommendation.
- Adds buffer_zone for optical alerts.

```mermaid
flowchart TD
Start(["Start Merge"]) --> LoadSAR["Load Radar Alerts"]
LoadSAR --> ValidateSAR["Validate & Normalize SAR Features"]
ValidateSAR --> LoadOPT["Load Optical Alerts"]
LoadOPT --> ValidateOPT["Validate & Normalize OPT Features"]
ValidateOPT --> Combine["Combine All Features"]
Combine --> Sort["Sort by Severity & Magnitude"]
Sort --> Reindex["Reassign Sequential IDs"]
Reindex --> WriteOut["Write Merged GeoJSON"]
WriteOut --> End(["End"])
```

**Diagram sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

**Section sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Streamlit Application Layer
Responsibilities:
- Define sector catalog mapping corridors and alerts.
- Resolve file paths with fallback logic and cache GeoJSON by mtime.
- Build a DataFrame from GeoJSON features with normalized fields (severity, colors, coordinates, metrics).
- Filter by sensor layers (InSAR/Optical) and severity multiselect.
- Render PyDeck map with PathLayer for corridors and ScatterplotLayer for telemetry points.
- Provide inspector panel showing fused telemetry metrics, right-of-way offset gauge, sparkline trends, and maintenance directives.
- Export CSV queue and PDF advisory memorandum.

Dual-sensor fusion visualization:
- Combines InSAR shift, NDWI soil saturation, NDMI moisture stress, and coherence into a four-metric inspector bar.
- Supports both utility grid and IPP wind corridor modes with different envelope sizes and KPIs.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App"
participant Cache as "Cache Layer"
participant Deck as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : Select Sector & Filters
App->>Cache : Load GeoJSON (corridor/alerts)
Cache-->>App : Parsed DataFrames
App->>Deck : Render Layers (Path + Scatter)
Deck-->>App : Selection Event
App->>Inspector : Update Selected Station Metrics
Inspector-->>User : Show Fused Telemetry & Directive
User->>App : Export CSV/PDF
App-->>User : Download Payloads
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:569-638](file://app.py#L569-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:569-638](file://app.py#L569-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
External libraries and their roles:
- streamlit/pydeck/matplotlib: Interactive visualization and charting.
- geopandas/rasterio/shapely/numpy/pandas: Geospatial vector/raster processing and numerical analysis.
- earthengine-api: Cloud-based optical analytics via Google Earth Engine.

```mermaid
graph TB
REQ["requirements.txt"]
STREAM["streamlit"]
PYDECK["pydeck"]
MPL["matplotlib"]
GEO["geopandas"]
RAST["rasterio"]
NP["numpy"]
PD["pandas"]
SHAPE["shapely"]
EE["earthengine-api"]
REQ --> STREAM
REQ --> PYDECK
REQ --> MPL
REQ --> GEO
REQ --> RAST
REQ --> NP
REQ --> PD
REQ --> SHAPE
AUDIT --> EE
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)

## Performance Considerations
- Raster operations: Clipping and masking large rasters can be memory-intensive; consider chunking or reducing spatial extent.
- APS fitting: Least squares on many high-coherence pixels scales with pixel count; pre-filtering improves performance.
- Earth Engine queries: Server-side compositing reduces client load but may incur latency; caching results and limiting date ranges helps.
- Visualization: Large point sets in PyDeck can impact interactivity; sampling or clustering may be necessary for very large datasets.
- Caching: Streamlit’s cache_data keyed by mtime prevents stale reads and speeds up repeated runs.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing datasets: The app validates presence of corridor and alerts files; run processing steps to generate required GeoJSONs.
- Empty alert datasets: Ensure processing scripts execute successfully and produce non-empty FeatureCollections.
- Earth Engine authentication: If ee.Initialize fails, the audit module falls back to synthetic telemetry; verify credentials and project configuration.
- Sensor layer filters: If no alerts appear, check severity multiselect and sensor checkboxes; reset to defaults to view all.
- File path resolution: The app resolves primary or fallback relative paths; ensure correct naming conventions for assets.

Operational checks:
- Use verification script to assert sector catalogs and alert validity before launching the app.
- Inspect generated GeoJSONs for expected fields like severity, numeric_val, coherence, and dist_to_centerline_m.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)

## Conclusion
The Claro platform implements a modular, fault-tolerant pipeline for multi-sensor satellite data fusion. Radar processing extracts geotechnical displacement signals, while optical processing identifies vegetation encroachment using Earth Engine. Standardization consolidates heterogeneous schemas into a unified GeoJSON format with consistent severity classification. The merge functionality ensures robust consolidation of multiple sensor feeds. The Streamlit application provides an interactive interface for visualization, inspection, and export of operational advisories. Together, these components deliver cohesive telemetry metrics that combine InSAR subsidence and optical vegetation monitoring to support infrastructure resilience decisions.

[No sources needed since this section summarizes without analyzing specific files]