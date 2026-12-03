# Optical Processing Engine

<cite>
**Referenced Files in This Document**
- [process_optical.py](file://scripts/process_optical.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [process_radar.py](file://scripts/process_radar.py)
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [corridor.geojson](file://data/corridor.geojson)
- [optical_alerts.geojson](file://data/optical_alerts.geojson)
- [radar_alerts.geojson](file://data/radar_alerts.geojson)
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
This document explains the optical processing engine used for Sentinel-2 MSI imagery analysis to detect vegetation encroachment near infrastructure corridors. The engine uses a dual-season phenological approach to identify persistent woody canopy within a 30-meter right-of-way buffer. It integrates with Google Earth Engine for large-scale, cloud-based processing and produces actionable hazard alerts that can be fused with radar-derived geotechnical results.

The optical pipeline:
- Ingests a transmission corridor vector.
- Builds a 30-meter statutory right-of-way buffer.
- Queries Harmonized Sentinel-2 Level-2A surface reflectance for two seasonal windows.
- Computes NDVI composites per season.
- Applies NDVI thresholds to isolate perennial woody canopy persistence.
- Vectorizes clusters and exports GeoJSON alerts with severity, metrics, and maintenance recommendations.

## Project Structure
The repository contains:
- Scripts for optical and radar processing.
- A Streamlit application for visualization and inspection.
- Sample data including corridor geometry and alert outputs.
- Requirements for Python dependencies.

```mermaid
graph TB
subgraph "Data"
C["data/corridor.geojson"]
OA["data/optical_alerts.geojson"]
RA["data/radar_alerts.geojson"]
end
subgraph "Optical Pipeline"
PO["scripts/process_optical.py"]
JH["scripts/jhimpir_multispectral_audit.py"]
end
subgraph "Radar Pipeline"
PR["scripts/process_radar.py"]
end
subgraph "Visualization"
APP["app.py"]
end
C --> PO
PO --> OA
JH --> OA
PR --> RA
OA --> APP
RA --> APP
```

**Diagram sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [app.py:237-459](file://app.py#L237-L459)

**Section sources**
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [app.py:1-803](file://app.py#L1-L803)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Dual-season optical engine: Identifies persistent woody canopy using NDVI thresholds across pre-monsoon and post-monsoon seasons.
- Multi-spectral audit engine: Produces NDWI, NDMI, NDVI, and NDBI indices along corridor nodes for soil saturation and moisture stress assessment.
- Radar displacement engine: Extracts APS-corrected InSAR subsidence alerts and converts LOS to vertical rates.
- Visualization app: Loads corridor and alert datasets, filters by sensor layer and severity, and provides inspector views and PDF advisories.

Key responsibilities:
- Optical pipeline: GEE initialization, seasonal compositing, NDVI thresholding, vectorization, and alert export.
- Multi-spectral audit: Corridor sampling, cloud masking, index computation, region sampling, classification, and deliverables.
- Radar pipeline: Atmospheric phase screen removal, LOS-to-vertical conversion, coherence filtering, and alert generation.
- App: Sector selection, layer toggles, KPIs, map view, inspector panel, and export actions.

**Section sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [app.py:237-459](file://app.py#L237-L459)

## Architecture Overview
The optical processing architecture integrates GEE server-side computations with local orchestration and visualization.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App (app.py)"
participant Optical as "Optical Pipeline (process_optical.py)"
participant GEE as "Google Earth Engine"
participant Radar as "Radar Pipeline (process_radar.py)"
participant Data as "GeoJSON Outputs"
User->>App : Select sector and layers
App->>Optical : Run optical pipeline
Optical->>GEE : Initialize project and authenticate
Optical->>GEE : Query S2 SR Harmonized (dry/wet seasons)
GEE-->>Optical : Seasonal NDVI composites
Optical->>Optical : Apply NDVI thresholds and mask
Optical->>Optical : Vectorize clusters and format alerts
Optical-->>Data : Export optical_alerts.geojson
User->>App : Load alerts and visualize
App->>Radar : Load radar_alerts.geojson
Radar-->>Data : Radar alerts already processed
App-->>User : Map, inspector, KPIs, PDF advisory
```

**Diagram sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [app.py:237-459](file://app.py#L237-L459)

## Detailed Component Analysis

### Dual-Season Phenological Woody Canopy Filter
The optical engine isolates perennial woody canopy by requiring NDVI persistence during both dry and wet seasons.

Processing steps:
- Initialize GEE with project ID; fallback to interactive authentication if needed.
- Read corridor LineString from GeoJSON and construct a 30-meter buffer.
- Query COPERNICUS/S2_SR_HARMONIZED for:
  - Pre-monsoon window (April 1 to June 15).
  - Post-monsoon window (August 1 to October 20).
- Apply cloudiness filter and compute median composites clipped to the buffer.
- Compute NDVI bands for each season.
- Apply NDVI thresholds:
  - Dry season NDVI >= 0.35.
  - Wet season NDVI >= 0.45.
- Create a binary zone mask and attach NDVI band for downstream use.
- Vectorize clusters at 10-meter scale and limit to top features.
- Format alerts with hazard type, severity, metric, numeric value, buffer zone, sensor metadata, date detected, trend type, and recommendation.
- Export GeoJSON to output path.

Configuration options:
- Corridor input path.
- Output JSON path.
- GEE project ID.
- Seasonal date ranges.
- Cloudiness threshold via CLOUDY_PIXEL_PERCENTAGE.
- Buffer width (30 meters).
- NDVI thresholds (dry >= 0.35, wet >= 0.45).
- Vectorization scale (10 meters).
- Alert limiting count.

```mermaid
flowchart TD
Start(["Start Optical Pipeline"]) --> Init["Initialize GEE<br/>Authenticate if needed"]
Init --> LoadCorridor["Load corridor.geojson<br/>Build 30m buffer"]
LoadCorridor --> QueryDry["Query S2 SR Harmonized<br/>Pre-monsoon (Apr 1 - Jun 15)<br/>Cloudiness < 15%"]
QueryDry --> QueryWet["Query S2 SR Harmonized<br/>Post-monsoon (Aug 1 - Oct 20)<br/>Cloudiness < 15%"]
QueryWet --> NDVIDry["Compute NDVI_DRY"]
NDVIDry --> NDVIWet["Compute NDVI_WET"]
NDVIWet --> Threshold{"NDVI_DRY >= 0.35<br/>AND NDVI_WET >= 0.45?"}
Threshold --> |Yes| Mask["Create binary zone mask<br/>Attach NDVI band"]
Threshold --> |No| Skip["Skip pixel"]
Mask --> Vectorize["Vectorize clusters<br/>Scale 10m, centroid"]
Vectorize --> Format["Format alerts<br/>Severity, metric, recommendation"]
Format --> Export["Export optical_alerts.geojson"]
Export --> End(["End"])
```

**Diagram sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

**Section sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

### Right-of-Way Vegetation Intrusion Identification
Vegetation intrusion is identified within the 30-meter statutory right-of-way buffer around the corridor centerline.

Key elements:
- Buffer construction from corridor LineString.
- Clipping seasonal composites to the buffer.
- Thresholding to isolate woody canopy persistence.
- Vectorizing centroids inside the buffer.
- Labeling alerts with buffer zone description and hazard classification.

Operational guidance:
- Use narrow buffers for precise RoW enforcement.
- Adjust thresholds based on local species and phenology.
- Validate vectorized clusters against high-resolution basemaps.

**Section sources**
- [process_optical.py:32-84](file://scripts/process_optical.py#L32-L84)

### Multi-Spectral Audit and Index Computation
The multi-spectral audit computes NDWI, NDMI, NDVI, and NDBI along corridor nodes.

Processing steps:
- Initialize GEE with project or Colab auth.
- Load or synthesize corridor asset.
- Generate sample nodes every 50 meters.
- Build 150-meter buffer for broader context.
- Apply QA60 and SCL masks to remove clouds and shadows.
- Query harmonized collection and create median composite.
- Compute indices and sample regions at 10-meter scale.
- Classify risks based on NDWI thresholds.
- Export GeoJSON and executive charts.

Configuration options:
- Start and end dates for image collection queries.
- Cloudiness thresholds.
- Buffer width (150 meters).
- Sampling interval (50 meters).
- Scale (10 meters).
- Classification thresholds for NDWI.

```mermaid
flowchart TD
Start(["Start Multi-Spectral Audit"]) --> Init["Initialize GEE<br/>Colab or interactive auth"]
Init --> LoadAsset["Load or generate corridor asset"]
LoadAsset --> Sample["Generate 50m spaced nodes"]
Sample --> Buffer["Build 150m buffer"]
Buffer --> Mask["Apply QA60 + SCL masks"]
Mask --> Composite["Median composite over date range"]
Composite --> Indices["Compute NDWI, NDMI, NDVI, NDBI"]
Indices --> SampleRegions["Sample regions at 10m scale"]
SampleRegions --> Classify["Classify risk by NDWI thresholds"]
Classify --> Export["Export GeoJSON and charts"]
Export --> End(["End"])
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:433-532](file://scripts/jhimpir_multispectral_audit.py#L433-L532)

**Section sources**
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:433-532](file://scripts/jhimpir_multispectral_audit.py#L433-L532)

### Radar Displacement and Vertical Decomposition
The radar pipeline extracts subsidence alerts and converts line-of-sight measurements to vertical rates.

Processing steps:
- Load corridor and mask displacement and coherence rasters within a 60-meter buffer.
- Remove regional atmospheric phase screen using planar ramp fitting on high-coherence pixels.
- Convert LOS displacement to vertical displacement using incidence angle cosine correction.
- Annualize rates using baseline days.
- Filter persistent scatterers by coherence and rate thresholds.
- Generate point alerts with distance to centerline, buffer zone label, severity, and recommendation.
- Export radar_alerts.geojson.

Configuration options:
- Baseline days for annualization.
- Coherence thresholds (strict and relaxed).
- Incidence angle for vertical decomposition.
- Distance thresholds for inner and outer zones.

```mermaid
flowchart TD
Start(["Start Radar Pipeline"]) --> Load["Load corridor and rasters"]
Load --> Mask["Mask within 60m buffer"]
Mask --> APS["Remove APS planar ramp"]
APS --> Convert["Convert LOS to vertical<br/>Cosine correction"]
Convert --> Annualize["Annualize LOS and vertical rates"]
Annualize --> Filter["Filter by coherence and rate thresholds"]
Filter --> Alerts["Generate point alerts<br/>Distance, zone, severity"]
Alerts --> Export["Export radar_alerts.geojson"]
Export --> End(["End"])
```

**Diagram sources**
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)

**Section sources**
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)

### Streamlit Visualization and Inspector
The app loads corridor and alert datasets, filters by sensor layer and severity, and presents KPIs, map, inspector, and export actions.

Key behaviors:
- Sector catalog maps monitoring sectors to corridor and alerts files.
- Layer toggles enable Sentinel-1 InSAR and Sentinel-2 Optical views.
- Severity multiselect filters active records.
- KPIs show monitored corridor length, station counts, critical alerts, and mean coherence.
- PyDeck map displays corridor paths and telemetry points.
- Inspector shows fused metrics, time-series sparkline, and action directives.
- Export CSV and download PDF advisory.

Integration points:
- Optical alerts are loaded into the inspector alongside radar alerts.
- Sensor detection logic identifies Sentinel-1 or Sentinel-2 metadata to toggle layers.

**Section sources**
- [app.py:237-459](file://app.py#L237-L459)
- [app.py:465-550](file://app.py#L465-L550)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The optical engine depends on:
- Google Earth Engine API for server-side image collection queries and compositing.
- Local Python libraries for JSON handling and file I/O.
- Streamlit app depends on visualization libraries and GeoJSON loaders.
- Radar pipeline depends on rasterio, geopandas, shapely, and numpy.

External integrations:
- GEE project credentials and authentication flow.
- Sentinel-2 Harmonized Surface Reflectance collection.
- Sentinel-1 InSAR displacement and coherence inputs for radar pipeline.

```mermaid
graph LR
PO["process_optical.py"] --> EE["earthengine-api"]
PO --> JSON["json / os"]
JH["jhimpir_multispectral_audit.py"] --> EE
JH --> GEOPANDAS["geopandas / shapely"]
PR["process_radar.py"] --> RASTERIO["rasterio"]
PR --> GEOPANDAS
PR --> NUMPY["numpy"]
APP["app.py"] --> STREAMLIT["streamlit"]
APP --> PYDECK["pydeck"]
APP --> MATPLOTLIB["matplotlib"]
```

**Diagram sources**
- [process_optical.py:10-12](file://scripts/process_optical.py#L10-L12)
- [jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)
- [process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [app.py:7-14](file://app.py#L7-L14)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- GEE server-side reduction: Use median compositing and reduceToVectors to minimize client-side payload.
- Scale settings: Keep vectorization scale at 10 meters for Sentinel-2 resolution balance.
- Date windows: Narrow seasonal windows reduce scene counts and improve throughput.
- Cloudiness filters: Tighter CLOUDY_PIXEL_PERCENTAGE thresholds reduce noise but may lower scene availability.
- Buffer sizes: Smaller buffers (30m) reduce computation area compared to larger buffers (150m).
- Radar processing: Limit scatterer sampling step to avoid excessive point density.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### GEE Authentication Issues
Symptoms:
- Initialization fails without project ID.
- Interactive prompt required.

Resolution:
- Provide a valid GEE project ID.
- Allow interactive authentication fallback.
- Ensure earthengine-api is installed.

Relevant code paths:
- [process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)

### Image Collection Queries Return Zero Scenes
Symptoms:
- No scenes found in primary date window.

Resolution:
- Expand date range or relax cloudiness threshold.
- Use fallback baseline season window.

Relevant code paths:
- [jhimpir_multispectral_audit.py:289-310](file://scripts/jhimpir_multispectral_audit.py#L289-L310)

### Cloud Contamination and Atmospheric Effects
Symptoms:
- Residual cloud shadows or cirrus contamination.

Resolution:
- Apply QA60 bitmask for opaque clouds and cirrus.
- Apply SCL mask to exclude cloud shadow and probable cloud classes.
- Increase cloudiness threshold stringency.

Relevant code paths:
- [jhimpir_multispectral_audit.py:270-286](file://scripts/jhimpir_multispectral_audit.py#L270-L286)
- [process_optical.py:47-65](file://scripts/process_optical.py#L47-L65)

### Seasonal Vegetation Variations
Symptoms:
- False positives from seasonal crops.

Resolution:
- Require NDVI persistence across dry and wet seasons.
- Adjust thresholds based on local species behavior.

Relevant code paths:
- [process_optical.py:67-74](file://scripts/process_optical.py#L67-L74)

### Processing Performance Optimization
Recommendations:
- Reduce maxPixels for vectorization when necessary.
- Limit number of exported alerts.
- Use smaller buffers for targeted RoW analysis.
- Cache intermediate results where possible.

Relevant code paths:
- [process_optical.py:78-84](file://scripts/process_optical.py#L78-L84)
- [process_optical.py:106-112](file://scripts/process_optical.py#L106-L112)

**Section sources**
- [process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [jhimpir_multispectral_audit.py:289-310](file://scripts/jhimpir_multispectral_audit.py#L289-L310)
- [jhimpir_multispectral_audit.py:270-286](file://scripts/jhimpir_multispectral_audit.py#L270-L286)
- [process_optical.py:67-74](file://scripts/process_optical.py#L67-L74)
- [process_optical.py:78-84](file://scripts/process_optical.py#L78-L84)
- [process_optical.py:106-112](file://scripts/process_optical.py#L106-L112)

## Conclusion
The optical processing engine delivers robust vegetation encroachment detection through dual-season NDVI thresholding within a 30-meter right-of-way buffer. It integrates seamlessly with Google Earth Engine for scalable satellite imagery processing and produces standardized hazard alerts. When combined with radar-derived subsidence results, the platform enables multi-sensor fusion for comprehensive infrastructure resilience monitoring. Operators can tune thresholds, seasonal windows, buffer parameters, and classification criteria to match local conditions and operational requirements.

[No sources needed since this section summarizes without analyzing specific files]