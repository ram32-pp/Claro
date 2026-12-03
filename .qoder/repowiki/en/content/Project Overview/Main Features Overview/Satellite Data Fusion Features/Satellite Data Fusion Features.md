# Satellite Data Fusion Features

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [data/alerts_jhimpir_multispectral.geojson](file://data/alerts_jhimpir_multispectral.geojson)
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
This document explains the dual-sensor satellite data fusion features that combine Sentinel-1 InSAR subsidence detection with Sentinel-2 optical vegetation encroachment monitoring. It covers atmospheric phase screen correction, persistent scatterer filtering, line-of-sight to vertical displacement conversion, phenological analysis using NDVI thresholding for woody canopy persistence within right-of-way buffers, multi-spectral alert standardization with fault tolerance, and automated severity classification based on combined sensor data. Practical examples of fused telemetry metrics combining InSAR shift measurements with NDWI soil saturation and NDMI moisture stress indices are included.

## Project Structure
The project implements a modular pipeline:
- Radar processing extracts APS-corrected InSAR displacements and generates alerts.
- Optical processing performs dual-season phenological analysis to detect persistent woody canopy within statutory RoW buffers.
- A merge step consolidates both feeds into a unified schema with fault tolerance.
- An application layer visualizes fused telemetry, computes KPIs, and exports advisory artifacts.

```mermaid
graph TB
subgraph "Radar Pipeline"
R1["process_radar.py<br/>APS Correction + LOS->Vertical"]
R2["data/radar_alerts.geojson"]
end
subgraph "Optical Pipeline"
O1["process_optical.py<br/>Dual-Season NDVI Filter"]
O2["data/optical_alerts.geojson"]
end
subgraph "Fusion & Standardization"
M1["merge_alerts.py<br/>Schema Consolidation"]
S1["standardize_alerts.py<br/>Multispectral Audit Standardizer"]
J1["jhimpir_multispectral_audit.py<br/>GEE Indices + Classification"]
D1["data/alerts_jhimpir_multispectral.geojson"]
end
subgraph "Application Layer"
A1["app.py<br/>Visualization, KPIs, Advisory PDF"]
end
R1 --> R2
O1 --> O2
R2 --> M1
O2 --> M1
M1 --> A1
J1 --> D1
D1 --> S1
S1 --> A1
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [app.py:1-803](file://app.py#L1-L803)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [app.py:1-803](file://app.py#L1-L803)

## Core Components
- Atmospheric Phase Screen (APS) correction and persistent scatterer filtering for InSAR.
- Line-of-sight to vertical displacement conversion using incidence angle cosine correction.
- Dual-season phenological analysis for woody canopy persistence detection within RoW buffers.
- Multi-spectral index computation (NDWI, NDMI, NDVI, NDBI) and hazard classification.
- Fault-tolerant schema consolidation across radar and optical feeds.
- Application visualization and advisory generation with fused telemetry metrics.

**Section sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:45-54](file://scripts/process_radar.py#L45-L54)
- [scripts/process_radar.py:56-80](file://scripts/process_radar.py#L56-L80)
- [scripts/process_optical.py:42-75](file://scripts/process_optical.py#L42-L75)
- [scripts/jhimpir_multispectral_audit.py:315-325](file://scripts/jhimpir_multispectral_audit.py#L315-L325)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:325-388](file://app.py#L325-L388)

## Architecture Overview
The system processes two independent sensor streams and fuses them into a unified alert schema. The radar stream focuses on geotechnical subsidence; the optical stream focuses on vegetation encroachment. Both outputs are normalized and merged, then consumed by the application layer for visualization and reporting.

```mermaid
sequenceDiagram
participant Radar as "Radar Engine<br/>process_radar.py"
participant Optical as "Optical Engine<br/>process_optical.py"
participant Merge as "Merge & Standardize<br/>merge_alerts.py / standardize_alerts.py"
participant App as "App Layer<br/>app.py"
Radar->>Radar : "Load corridor rasters"
Radar->>Radar : "Remove APS ramp"
Radar->>Radar : "LOS -> Vertical conversion"
Radar->>Radar : "Persistent scatterer filter"
Radar-->>Merge : "radar_alerts.geojson"
Optical->>Optical : "Initialize GEE"
Optical->>Optical : "Dual-season NDVI composite"
Optical->>Optical : "Woody canopy mask"
Optical-->>Merge : "optical_alerts.geojson"
Merge->>Merge : "Validate & normalize schema"
Merge-->>App : "alerts.geojson"
App->>App : "Build DataFrame, compute KPIs"
App->>App : "Render map, inspector, PDF advisory"
```

**Diagram sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [app.py:325-388](file://app.py#L325-L388)

## Detailed Component Analysis

### InSAR Processing: APS Correction, Persistent Scatterers, and LOS-to-Vertical Conversion
- Atmospheric Phase Screen removal fits a planar ramp across high-coherence reference pixels to remove regional tropospheric bias.
- Coherence-based persistent scatterer filtering isolates reliable points; strict thresholds are applied with fallbacks.
- Line-of-sight displacement is converted to vertical displacement using the cosine of the mid-swath incidence angle. Annual rates are derived from the baseline days.

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load disp.tif and corr.tif"]
Load --> Mask["Mask to corridor buffer"]
Mask --> APS["Fit planar APS ramp<br/>remove regional bias"]
APS --> LOS["Compute LOS mm/year"]
LOS --> Vert["Convert LOS to vertical<br/>divide by cos(theta)"]
Vert --> Filter["Apply coherence >= 0.65<br/>and annual LOS <= -10 mm/yr"]
Filter --> Fallback{"Any points?"}
Fallback --> |No| Relax["Relax thresholds<br/>coherence >= 0.50, LOS <= -5 mm/yr"]
Fallback --> |Yes| Sample["Sample points along corridor"]
Relax --> Sample
Sample --> Classify["Classify CRITICAL/WARNING<br/>by rate and distance"]
Classify --> Export["Export GeoJSON alerts"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:45-80](file://scripts/process_radar.py#L45-L80)
- [scripts/process_radar.py:80-118](file://scripts/process_radar.py#L80-L118)

**Section sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:45-54](file://scripts/process_radar.py#L45-L54)
- [scripts/process_radar.py:56-80](file://scripts/process_radar.py#L56-L80)
- [scripts/process_radar.py:80-118](file://scripts/process_radar.py#L80-L118)

### Optical Processing: Phenological Analysis and Woody Canopy Persistence Detection
- Dual-season Sentinel-2 L2A composites are created: pre-monsoon arid summer and post-monsoon peak biomass.
- NDVI thresholding requires persistent green foliage during drought (NDVI_dry >= 0.35) and robust growth in wet season (NDVI_wet >= 0.45).
- Vectorized centroids within the 30m statutory Right-of-Way buffer are classified as CRITICAL or WARNING based on mean NDVI.

```mermaid
flowchart TD
StartO(["Start"]) --> Init["Initialize Earth Engine"]
Init --> Buffer["Create 30m RoW buffer"]
Buffer --> Dry["Pre-monsoon composite (Apr-Jun)"]
Dry --> Wet["Post-monsoon composite (Aug-Oct)"]
Wet --> NDVI["Compute NDVI_DRY and NDVI_WET"]
NDVI --> Mask["Woody persistence mask<br/>NDVI_DRY >= 0.35 AND NDVI_WET >= 0.45"]
Mask --> Vectors["Vectorize centroids within buffer"]
Vectors --> ClassifyO["Severity: CRITICAL if mean > 0.60 else WARNING"]
ClassifyO --> ExportO["Export optical_alerts.geojson"]
ExportO --> EndO(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:23-31](file://scripts/process_optical.py#L23-L31)
- [scripts/process_optical.py:42-75](file://scripts/process_optical.py#L42-L75)
- [scripts/process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

**Section sources**
- [scripts/process_optical.py:23-31](file://scripts/process_optical.py#L23-L31)
- [scripts/process_optical.py:42-75](file://scripts/process_optical.py#L42-L75)
- [scripts/process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

### Multi-Spectral Indices and Hazard Classification (Jhimpir Wind Corridor)
- Sentinel-2 L2A Harmonized imagery is cloud-masked and composited.
- Indices computed include NDWI (soil saturation), NDMI (moisture stress), NDVI (vegetation cover), and NDBI (ground disturbance).
- Hazard classification rules assign CRITICAL, WARNING, or NOMINAL based on NDWI thresholds and engineering directives.

```mermaid
flowchart TD
StartJ(["Start"]) --> EE["Initialize GEE"]
EE --> BufferJ["150m corridor buffer"]
BufferJ --> Composite["Cloud-masked median composite"]
Composite --> Indices["Compute NDWI, NDMI, NDVI, NDBI"]
Indices --> Sample["Sample at 50m intervals"]
Sample --> ClassifyJ["Classify hazards by NDWI thresholds"]
ClassifyJ --> ExportJ["Export multispectral GeoJSON"]
ExportJ --> EndJ(["End"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:256-325](file://scripts/jhimpir_multispectral_audit.py#L256-L325)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:256-325](file://scripts/jhimpir_multispectral_audit.py#L256-L325)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)

### Multi-Spectral Alert Standardization and Fault-Tolerant Consolidation
- The standardizer reads a multispectral GeoJSON and injects active critical foundation breaches for live pitching, normalizing fields like asset_id, severity, hazard_type, metric, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, dist_to_centerline_m, coherence, sensor, and recommendation.
- The merger validates and normalizes features from both radar and optical feeds, fills defaults, ensures consistent IDs, sorts by severity and magnitude, and reassigns sequential IDs.

```mermaid
classDiagram
class Standardizer {
+validate_and_normalize_feature(feat, default_prefix, idx)
+merge_sensor_feeds(sar_path, opt_path, output_path)
}
class Feature {
+geometry
+properties
}
class Properties {
+id
+asset_id
+hazard_type
+severity
+metric
+numeric_val
+ndwi_soil_saturation
+ndmi_moisture_index
+ndvi_surface_cover
+dist_to_centerline_m
+coherence
+sensor
+recommendation
+trend_dates
+trend_values
+trend_type
}
Standardizer --> Feature : "normalizes"
Feature --> Properties : "has"
```

**Diagram sources**
- [standardize_alerts.py:17-84](file://standardize_alerts.py#L17-L84)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)

**Section sources**
- [standardize_alerts.py:17-84](file://standardize_alerts.py#L17-L84)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Application Layer: Fused Telemetry Visualization and Advisory Generation
- The app builds a DataFrame from standardized alerts, computes KPIs (corridor length, scatterers count, mean coherence, critical counts), and renders a PyDeck map with selectable stations.
- The inspector displays fused metrics: InSAR shift (mm), NDWI soil saturation, NDMI moisture stress, and coherence percentage.
- Executive advisory PDFs summarize station details, severity posture, fused telemetry, and maintenance directives.

```mermaid
sequenceDiagram
participant UI as "Streamlit UI"
participant App as "app.py"
participant DF as "DataFrame"
participant Map as "PyDeck Map"
participant PDF as "PDF Advisory"
UI->>App : "Select sector, layers, severity"
App->>DF : "build_sector_dataframe()"
DF-->>App : "Normalized rows"
App->>Map : "Render ScatterplotLayer"
UI->>App : "Click station"
App->>App : "Compute fused metrics bar"
App->>PDF : "generate_executive_advisory_pdf()"
PDF-->>UI : "Downloadable PDF"
```

**Diagram sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:485-551](file://app.py#L485-L551)
- [app.py:569-638](file://app.py#L569-L638)
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:485-551](file://app.py#L485-L551)
- [app.py:569-638](file://app.py#L569-L638)
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:411-444](file://app.py#L411-L444)

## Dependency Analysis
Key dependencies enable geospatial processing, raster operations, and visualization:
- Geoprocessing: geopandas, shapely
- Raster I/O: rasterio
- Numerics: numpy, pandas
- Visualization: matplotlib, pydeck, streamlit
- Optional Earth Engine integration for optical pipelines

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
- APS fitting uses least-squares over high-coherence pixels; ensure sufficient valid points to avoid degenerate solutions.
- Persistent scatterer filtering applies strict thresholds with fallbacks to maintain coverage under varying coherence conditions.
- Optical pipelines rely on server-side GEE compositing; use appropriate date windows and cloud masks to minimize retrieval time.
- Application caching keyed by file mtime prevents stale reads and reduces recomputation when datasets change.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing datasets: The app checks for resolved alert files and stops with an error if absent; ensure processing scripts have run and produced expected outputs.
- Earth Engine authentication: Optical pipelines gracefully handle missing credentials by printing notices and returning early; verify project initialization in Colab or cloud environments.
- Schema mismatches: The merger and standardizer fill defaults and validate severity values; inspect feature properties if unexpected types appear.
- Coherence and thresholds: If no alerts are detected, relax thresholds or verify input rasters and corridor geometry alignment.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:17-31](file://scripts/process_optical.py#L17-L31)
- [scripts/merge_alerts.py:43-61](file://scripts/merge_alerts.py#L43-L61)
- [scripts/process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)

## Conclusion
The dual-sensor fusion pipeline integrates APS-corrected InSAR subsidence detection with dual-season optical phenology to produce actionable, standardized alerts. Robust filtering, coherent LOS-to-vertical conversion, and NDVI thresholding yield reliable hazard classifications. The application layer presents fused telemetry metrics and executive advisories, enabling informed maintenance decisions across infrastructure corridors.

[No sources needed since this section summarizes without analyzing specific files]