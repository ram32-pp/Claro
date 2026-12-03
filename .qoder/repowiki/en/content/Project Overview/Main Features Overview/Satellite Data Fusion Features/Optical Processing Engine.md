# Optical Processing Engine

<cite>
**Referenced Files in This Document**
- [process_optical.py](file://scripts/process_optical.py)
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [process_radar.py](file://scripts/process_radar.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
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
This document explains the optical processing engine that analyzes Sentinel-2 MSI imagery to monitor vegetation encroachment within transmission right-of-way buffers. The system uses a dual-season phenological approach to distinguish persistent woody canopy from seasonal crops, applies NDVI thresholding inside a 30-meter statutory buffer, and integrates with Google Earth Engine for cloud-based image compositing and spectral index computation. It also documents how NDWI soil saturation and NDMI moisture stress indices are integrated into the alert stream, and how optical outputs fuse with radar InSAR telemetry for comprehensive asset monitoring.

## Project Structure
The optical pipeline is implemented as a standalone script that queries Harmonized Sentinel-2 Surface Reflectance via Google Earth Engine, computes dual-season NDVI composites, masks persistent woody canopy, and exports vector alerts. A Streamlit application visualizes fused optical and radar alerts, while auxiliary scripts standardize and validate alert payloads.

```mermaid
graph TB
subgraph "Optical Pipeline"
P1["scripts/process_optical.py"]
GEE["Google Earth Engine<br/>Sentinel-2 SR Harmonized"]
end
subgraph "Data"
C["data/corridor.geojson"]
O["data/optical_alerts.geojson"]
end
subgraph "Visualization & Fusion"
APP["app.py (Streamlit)"]
STD["standardize_alerts.py"]
RAD["scripts/process_radar.py"]
AUD["scripts/jhimpir_multispectral_audit.py"]
VER["scripts/verify_app_sectors.py"]
end
C --> P1
P1 --> GEE
P1 --> O
O --> APP
RAD --> APP
STD --> APP
AUD --> APP
VER --> APP
```

**Diagram sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [app.py:237-388](file://app.py#L237-L388)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [jhimpir_multispectral_audit.py:338-379](file://scripts/jhimpir_multispectral_audit.py#L338-L379)
- [verify_app_sectors.py:54-62](file://scripts/verify_app_sectors.py#L54-L62)

**Section sources**
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [app.py:1-803](file://app.py#L1-L803)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [jhimpir_multispectral_audit.py:338-379](file://scripts/jhimpir_multispectral_audit.py#L338-L379)
- [verify_app_sectors.py:54-62](file://scripts/verify_app_sectors.py#L54-L62)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Dual-season Sentinel-2 NDVI persistence filter for woody canopy detection within 30m RoW buffers.
- Google Earth Engine integration for cloud-native image collection filtering, median temporal compositing, and spectral index calculation.
- Vectorization of persistent canopy clusters into standardized alert features with severity classification.
- Integration of NDWI soil saturation and NDMI moisture stress indices into unified alert records.
- Streamlit visualization layer that fuses optical and radar alerts, displays KPIs, inspector metrics, and exportable advisories.

Key responsibilities:
- Optical pipeline: GEE initialization, corridor ingestion, buffer creation, seasonal compositing, NDVI masking, vector extraction, alert formatting, GeoJSON export.
- Standardization: Normalizing multi-sensor alert fields, injecting NDWI/NDMI/NDVI values, assigning severity and recommendations.
- Radar fusion: APS detrending, LOS-to-vertical conversion, coherence filtering, distance-to-centerline checks, alert generation.
- App: Data loading, caching, sector selection, layer filtering, map rendering, inspector panel, PDF advisory export.

**Section sources**
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:23-89](file://standardize_alerts.py#L23-L89)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:304-388](file://app.py#L304-L388)

## Architecture Overview
The optical processing engine operates on a serverless compute model through Google Earth Engine. It ingests a corridor geometry, constructs a 30-meter buffer, filters Sentinel-2 L2A Harmonized images by season and cloud cover, computes NDVI per season, applies a dual-season persistence mask, and reduces the result to vector centroids representing potential vegetation intrusions. Alerts are exported as GeoJSON and consumed by the Streamlit app alongside radar alerts.

```mermaid
sequenceDiagram
participant User as "Operator"
participant Script as "process_optical.py"
participant EE as "Google Earth Engine"
participant FS as "Filesystem"
participant App as "app.py"
User->>Script : Run optical pipeline
Script->>EE : Initialize project session
Script->>FS : Load data/corridor.geojson
Script->>EE : Create LineString + 30m buffer
Script->>EE : Filter S2_SR_HARMONIZED (dry/wet seasons)<br/>CLOUDY_PIXEL_PERCENTAGE < 15%
Script->>EE : Compute NDVI_DRY and NDVI_WET
Script->>EE : Apply persistence mask (NDVI_DRY >= 0.35 AND NDVI_WET >= 0.45)
Script->>EE : reduceToVectors(scale=10, centroid)
Script->>FS : Export data/optical_alerts.geojson
App->>FS : Load optical_alerts.geojson
App-->>User : Render fused map and inspector
```

**Diagram sources**
- [process_optical.py:23-115](file://scripts/process_optical.py#L23-L115)
- [app.py:304-388](file://app.py#L304-L388)

## Detailed Component Analysis

### Dual-Season Phenological Woody Canopy Detection
The optical engine separates perennial woody canopy from seasonal agriculture by comparing NDVI during two critical periods:
- Dry season (pre-monsoon): Seasonal crops are harvested or fallow; only deep-rooted trees remain green.
- Wet season (post-monsoon): Peak biomass surge after monsoons.

Persistence logic requires both conditions to hold:
- NDVI_dry >= 0.35
- NDVI_wet >= 0.45

This mask isolates persistent woody canopy within the 30-meter Right-of-Way buffer. Resulting pixels are reduced to vector centroids with mean NDVI, enabling severity classification based on thresholds.

```mermaid
flowchart TD
Start(["Start"]) --> Buffer["Construct 30m RoW Buffer around Corridor"]
Buffer --> Dry["Filter S2_L2A (Apr-Jun), Cloud < 15%, Median Composite"]
Dry --> Wet["Filter S2_L2A (Aug-Oct), Cloud < 15%, Median Composite"]
Wet --> NDVI["Compute NDVI_DRY and NDVI_WET"]
NDVI --> Mask{"NDVI_DRY >= 0.35 AND NDVI_WET >= 0.45?"}
Mask --> |Yes| Persist["Persistent Woody Canopy Mask"]
Mask --> |No| Skip["Skip Non-Persistent Pixels"]
Persist --> Reduce["reduceToVectors(scale=10, centroid)"]
Reduce --> Classify{"Mean NDVI > 0.60?"}
Classify --> |Yes| Critical["Severity = CRITICAL"]
Classify --> |No| Warning["Severity = WARNING"]
Critical --> Export["Export GeoJSON Alerts"]
Warning --> Export
Export --> End(["End"])
```

**Diagram sources**
- [process_optical.py:42-84](file://scripts/process_optical.py#L42-L84)
- [process_optical.py:86-115](file://scripts/process_optical.py#L86-L115)

**Section sources**
- [process_optical.py:42-84](file://scripts/process_optical.py#L42-L84)
- [process_optical.py:86-115](file://scripts/process_optical.py#L86-L115)

### Google Earth Engine Integration
The pipeline initializes an Earth Engine session, loads a corridor geometry, and creates a 30-meter buffer. It then queries the COPERNICUS/S2_SR_HARMONIZED collection twice:
- Dry season window: April 1 to June 15
- Wet season window: August 1 to October 20

Both windows apply a cloud percentage filter (CLOUDY_PIXEL_PERCENTAGE < 15%) and compute a median composite clipped to the buffer. NDVI is computed using near-infrared band B8 and red band B4. The combined image includes a binary zone band and the wet-season NDVI band for downstream vector reduction.

```mermaid
flowchart LR
Init["ee.Initialize(project)"] --> Corridor["Load corridor.geojson"]
Corridor --> Buffer["LineString.buffer(30m)"]
Buffer --> S2Dry["FilterBounds + FilterDate(Apr-Jun) + Cloud < 15% + Median"]
Buffer --> S2Wet["FilterBounds + FilterDate(Aug-Oct) + Cloud < 15% + Median"]
S2Dry --> NDVIDry["normalizedDifference(B8,B4) -> NDVI_DRY"]
S2Wet --> NDVIWet["normalizedDifference(B8,B4) -> NDVI_WET"]
NDVIDry --> Combine["Combine + selfMask() + addBands(NDVI_WET)"]
NDVIWet --> Combine
Combine --> Vectors["reduceToVectors(scale=10, centroid)"]
```

**Diagram sources**
- [process_optical.py:23-84](file://scripts/process_optical.py#L23-L84)

**Section sources**
- [process_optical.py:23-84](file://scripts/process_optical.py#L23-L84)

### Vegetation Intrusion Identification Algorithm
After masking persistent woody canopy, the engine converts raster zones to vector features at 10-meter scale. Each feature receives standardized properties including hazard type, severity, metric string, numeric value, coherence, buffer zone label, sensor description, detection date, trend type, and recommendation. Severity is assigned based on mean NDVI exceeding a critical threshold.

```mermaid
flowchart TD
Raster["Zone + NDVI bands"] --> Reduce["reduceToVectors(reducer=mean, scale=10, geometryType=centroid)"]
Reduce --> Format["Set properties:<br/>hazard_type, severity, metric,<br/>numeric_val, coherence, buffer_zone,<br/>sensor, date_detected, trend_type, recommendation"]
Format --> Limit["limit(20)"]
Limit --> Save["Write GeoJSON to data/optical_alerts.geojson"]
```

**Diagram sources**
- [process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

**Section sources**
- [process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

### NDWI Soil Saturation and NDMI Moisture Stress Integration
While the primary optical pipeline focuses on NDVI persistence, NDWI and NDMI indices are integrated into the unified alert schema and displayed in the Streamlit inspector. These indices support soil saturation and moisture stress diagnostics across sectors.

- NDWI soil saturation: Used to detect subgrade moisture accumulation and hydrological risk.
- NDMI moisture stress: Indicates liquid water content and plant stress levels.

The app reads these fields from alert features and presents them in a fused four-metric bar (InSAR shift, NDWI soil, NDMI stress, coherence). Standardization scripts ensure consistent field names and default values when missing.

```mermaid
flowchart LR
Alerts["Alert Features"] --> Read["Read ndwi_soil_saturation, ndmi_moisture_index"]
Read --> Normalize["Standardize fields and defaults"]
Normalize --> Display["Inspector Metrics Bar"]
Display --> Advisory["PDF Executive Advisory"]
```

**Diagram sources**
- [app.py:360-388](file://app.py#L360-L388)
- [standardize_alerts.py:28-89](file://standardize_alerts.py#L28-L89)

**Section sources**
- [app.py:360-388](file://app.py#L360-L388)
- [standardize_alerts.py:28-89](file://standardize_alerts.py#L28-L89)

### Multi-Temporal Vegetation Change Detection
The dual-season NDVI approach inherently captures multi-temporal change by contrasting dry and wet season phenology. Persistent high NDVI across both seasons indicates woody canopy growth, whereas low NDVI in either season suggests seasonal crops or bare soil. The pipeline’s persistence condition enforces continuity, reducing false positives from transient vegetation.

```mermaid
flowchart TD
T1["NDVI_DRY (Apr-Jun)"] --> Compare{"Compare with NDVI_WET"}
T2["NDVI_WET (Aug-Oct)"] --> Compare
Compare --> |Both High| Persistent["Persistent Woody Canopy"]
Compare --> |One Low| Transient["Seasonal Crop / Bare Soil"]
Persistent --> Alert["Generate Encroachment Alert"]
Transient --> NoAlert["No Alert"]
```

**Diagram sources**
- [process_optical.py:67-74](file://scripts/process_optical.py#L67-L74)

**Section sources**
- [process_optical.py:67-74](file://scripts/process_optical.py#L67-L74)

### Integration Between Optical and Radar Data Streams
Optical alerts are fused with radar InSAR alerts in the Streamlit application. Radar processing performs atmospheric phase screen removal, line-of-sight to vertical displacement conversion, coherence filtering, and distance-to-centerline checks to generate geotechnical alerts. The app merges both streams, allowing operators to toggle layers and view fused telemetry.

```mermaid
graph TB
Opt["Optical Alerts (NDVI Persistence)"] --> Fuse["Fused Alert Dataset"]
Rad["Radar Alerts (APS-Corrected InSAR)"] --> Fuse
Fuse --> Viz["Streamlit Map & Inspector"]
Viz --> Export["CSV & PDF Advisory"]
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:465-477](file://app.py#L465-L477)

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:465-477](file://app.py#L465-L477)

## Dependency Analysis
The optical pipeline depends on Google Earth Engine for cloud processing and local filesystem I/O for corridor input and alert output. The Streamlit app depends on pandas, numpy, pydeck, matplotlib, and shapely for visualization and data handling. Radar processing relies on rasterio and geopandas for raster-vector operations.

```mermaid
graph TB
P["process_optical.py"] --> EE["earthengine-api"]
P --> FS["filesystem"]
A["app.py"] --> PD["pandas"]
A --> NP["numpy"]
A --> PK["pydeck"]
A --> MT["matplotlib"]
R["process_radar.py"] --> RS["rasterio"]
R --> GP["geopandas"]
R --> SH["shapely"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [process_optical.py:10-21](file://scripts/process_optical.py#L10-L21)
- [process_radar.py:1-9](file://scripts/process_radar.py#L1-L9)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [process_optical.py:10-21](file://scripts/process_optical.py#L10-L21)
- [process_radar.py:1-9](file://scripts/process_radar.py#L1-L9)

## Performance Considerations
- Cloud filtering: Using CLOUDY_PIXEL_PERCENTAGE < 15% reduces noise and improves composite quality.
- Temporal aggregation: Median compositing mitigates residual cloud artifacts and highlights stable signals.
- Scale and resolution: Vector reduction at 10-meter scale balances detail and performance.
- Coherence thresholds: Radar alerts use strict coherence filtering to ensure reliable scatterers.
- Caching: Streamlit caches GeoJSON reads keyed by file modification time to avoid stale data.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Earth Engine authentication failures: Ensure credentials are initialized or authenticate interactively before running the optical pipeline.
- Missing corridor or alerts files: Verify paths and run processing scripts to generate required datasets.
- Empty alert datasets: Check cloud coverage and date windows; adjust filters if necessary.
- Field mismatches: Use standardization scripts to normalize NDWI/NDMI/NDVI fields across datasets.
- Layer visibility: Toggle optical and radar layers in the app sidebar to isolate sensor-specific alerts.

**Section sources**
- [process_optical.py:17-31](file://scripts/process_optical.py#L17-L31)
- [app.py:304-322](file://app.py#L304-L322)
- [standardize_alerts.py:1-12](file://standardize_alerts.py#L1-L12)

## Conclusion
The optical processing engine delivers robust vegetation encroachment detection by leveraging dual-season NDVI persistence within statutory Right-of-Way buffers. Integrated NDWI and NDMI indices enhance soil saturation and moisture stress diagnostics, while fusion with radar InSAR alerts provides comprehensive asset monitoring. The system’s cloud-native architecture ensures scalable processing, and its visualization layer supports actionable insights and exportable advisories for field operations.

[No sources needed since this section summarizes without analyzing specific files]