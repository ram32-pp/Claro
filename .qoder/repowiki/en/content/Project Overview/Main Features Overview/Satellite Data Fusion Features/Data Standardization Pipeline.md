# Data Standardization Pipeline

<cite>
**Referenced Files in This Document**
- [standardize_alerts.py](file://standardize_alerts.py)
- [app.py](file://app.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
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
This document describes the multi-spectral alert standardization pipeline that consolidates cross-sensor schemas with fault tolerance. It explains how InSAR displacement measurements and optical vegetation indices are harmonized into a unified alert schema, how property validation and normalization ensure data quality across different sensor types and processing pipelines, and how severity ranking and sorting classify alerts based on combined metrics from multiple sensors. Practical examples include schema consolidation techniques, error handling strategies for malformed data, automated feature validation workflows, and integration patterns between standardized alerts and the Streamlit dashboard visualization layer, including CSV export formats for work order management systems.

## Project Structure
The repository implements a modular pipeline:
- Radar (InSAR) processing produces subsidence alerts with APS correction and vertical decomposition.
- Optical (Sentinel-2) processing extracts persistent woody canopy encroachment within Right-of-Way buffers.
- A merge step normalizes both feeds into a common GeoJSON schema with consistent properties and severity.
- A Jhimpir multispectral audit generates a rich Sentinel-2 index dataset along a 50m-stationed corridor.
- A standardization script transforms multispectral outputs into a unified telemetry model with severity, hazard type, color coding, and recommendations.
- The Streamlit application ingests standardized alerts, builds a DataFrame, filters by sensor layers and severity, renders an interactive map, inspector panel, and exports CSV/PDF artifacts.

```mermaid
graph TB
subgraph "Data Sources"
R["Radar Alerts<br/>radar_alerts.geojson"]
O["Optical Alerts<br/>optical_alerts.geojson"]
M["Multispectral Audit<br/>alerts_jhimpir_multispectral.geojson"]
end
subgraph "Processing Scripts"
PR["process_radar.py"]
PO["process_optical.py"]
MA["jhimpir_multispectral_audit.py"]
MG["merge_alerts.py"]
ST["standardize_alerts.py"]
end
subgraph "Unified Outputs"
UG["alerts.geojson"]
UA["alerts_jhimpir.geojson"]
end
subgraph "Visualization"
APP["Streamlit App<br/>app.py"]
end
R --> PR
O --> PO
M --> MA
PR --> MG
PO --> MG
MG --> UG
MA --> ST
ST --> UA
UG --> APP
UA --> APP
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:1-803](file://app.py#L1-L803)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:1-803](file://app.py#L1-L803)

## Core Components
- Radar InSAR Processing: Produces APS-corrected LOS and vertical displacement rates, applies strict coherence thresholds, and classifies severity based on rate and distance to centerline.
- Optical Vegetation Processing: Uses dual-season Sentinel-2 composites to detect persistent woody canopy within RoW buffers and assigns severity based on NDVI thresholds.
- Merge Consolidator: Normalizes radar and optical features into a unified schema, validates properties, fills defaults, and sorts by severity and magnitude.
- Multispectral Audit: Samples Sentinel-2 indices at 50m intervals along a corridor, classifies soil saturation risk, and exports a comprehensive GeoJSON.
- Standardization Engine: Transforms multispectral outputs into a unified telemetry model with consistent fields like id, asset_id, hazard_type, severity, metric, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, dist_to_centerline_m, coherence, sensor, recommendation, and color codes.
- Streamlit Dashboard: Loads standardized alerts, builds a normalized DataFrame, filters by sensor layers and severity, renders PyDeck maps, inspector panels, and provides CSV/PDF exports.

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:1-803](file://app.py#L1-L803)

## Architecture Overview
The pipeline integrates multiple sensor streams into a single standardized alert model consumed by the dashboard.

```mermaid
sequenceDiagram
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant Merge as "Merge Consolidator"
participant Audit as "Multispectral Audit"
participant Std as "Standardization Engine"
participant App as "Streamlit App"
Radar->>Merge : "Normalized SAR features"
Optical->>Merge : "Normalized OPT features"
Merge-->>App : "Unified alerts.geojson"
Audit->>Std : "Multispectral GeoJSON"
Std-->>App : "Standardized alerts_jhimpir.geojson"
App->>App : "Load & normalize DataFrame"
App->>App : "Filter by sensor layers & severity"
App->>App : "Render map + inspector"
App->>App : "Export CSV / PDF"
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:1-803](file://app.py#L1-L803)

## Detailed Component Analysis

### Unified Alert Schema Design
The unified schema harmonizes disparate sensor outputs into a consistent set of properties:
- Identification: id, asset_id, hazard_type, severity
- Metrics: numeric_val, metric string, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover
- Geospatial: geometry coordinates, dist_to_centerline_m, corridor_km
- Quality: coherence
- Context: sensor, recommendation
- Visualization: color_hex, color_rgb

This design ensures that downstream components can rely on stable field names and types regardless of the originating sensor or processing stage.

```mermaid
classDiagram
class AlertFeature {
+string id
+string asset_id
+string hazard_type
+string severity
+float numeric_val
+string metric
+float ndwi_soil_saturation
+float ndmi_moisture_index
+float ndvi_surface_cover
+float dist_to_centerline_m
+float corridor_km
+float coherence
+string sensor
+string recommendation
+string color_hex
+array color_rgb
+geometry coordinates
}
```

**Diagram sources**
- [standardize_alerts.py:63-84](file://standardize_alerts.py#L63-L84)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

### Property Validation and Normalization
Validation and normalization ensure robustness against missing or inconsistent fields:
- Severity normalization: Enforces CRITICAL/WARNING/NOMINAL; invalid values default to NOMINAL in the app and WARNING in the merge step.
- Numeric coercion: Ensures numeric_val, coherence, dist_to_centerline_m, corridor_km are floats with safe defaults.
- Geometry rounding: Coordinates rounded to six decimals for consistency.
- Trend generation: If trend_dates/trend_values are absent, synthetic trends are generated based on numeric_val.
- Sensor detection: Flags has_insar and has_optical based on sensor strings for filtering.

These steps prevent runtime errors and maintain consistent display logic across the dashboard.

```mermaid
flowchart TD
Start(["Input Feature"]) --> ValidateProps["Validate Properties"]
ValidateProps --> NormalizeSev["Normalize Severity"]
NormalizeSev --> CoerceNumeric["Coerce Numeric Fields"]
CoerceNumeric --> RoundCoords["Round Coordinates"]
RoundCoords --> FillDefaults["Fill Missing Defaults"]
FillDefaults --> GenerateTrends["Generate Trends if Missing"]
GenerateTrends --> Output(["Normalized Feature"])
```

**Diagram sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:326-388](file://app.py#L326-L388)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:1-803](file://app.py#L1-L803)

### Severity Ranking and Sorting Algorithms
Severity classification combines sensor-specific metrics:
- Radar: Classifies CRITICAL when LOS rate is below thresholds and proximity to centerline is within critical zones; otherwise WARNING.
- Optical: Assigns CRITICAL when NDVI exceeds threshold indicating dense persistent canopy; otherwise WARNING.
- Multispectral: Classifies based on NDWI thresholds for soil saturation risk.
- Merge sort: Prioritizes CRITICAL first, then sorts by absolute magnitude of numeric_val descending.
- App picker: Sorts by severity rank (CRITICAL=0, WARNING=1, NOMINAL=2) and corridor_km ascending for intuitive selection.

```mermaid
flowchart TD
Input(["Sensor Alerts"]) --> Classify["Classify Severity"]
Classify --> MergeSort["Merge & Sort by Severity + Magnitude"]
MergeSort --> PickerRank["Picker Rank by Severity + Stationing"]
PickerRank --> Display(["Sorted Alerts"])
```

**Diagram sources**
- [scripts/process_radar.py:74-112](file://scripts/process_radar.py#L74-L112)
- [scripts/process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)
- [scripts/merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)
- [app.py:658-677](file://app.py#L658-L677)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:1-803](file://app.py#L1-L803)

### Schema Consolidation Techniques
Consolidation bridges heterogeneous inputs:
- Radar outputs include LOS rates, vertical rates, delta_12d_mm, buffer_zone, baseline_days, trend_type, trend_dates/values.
- Optical outputs include buffer_zone, date_detected, trend_type, recommendation.
- Multispectral outputs include ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, ndbi_ground_disturbance, hazard_classification, action_directive.
- Merge step normalizes these into shared fields and adds buffer_zone for optical.
- Standardization step enriches with color codes, metric strings, and consistent asset naming.

```mermaid
erDiagram
ALERT {
string id PK
string asset_id
string hazard_type
enum severity
float numeric_val
string metric
float ndwi_soil_saturation
float ndmi_moisture_index
float ndvi_surface_cover
float dist_to_centerline_m
float corridor_km
float coherence
string sensor
string recommendation
string color_hex
array color_rgb
}
```

**Diagram sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [standardize_alerts.py:63-84](file://standardize_alerts.py#L63-L84)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Error Handling Strategies for Malformed Data
Robust error handling includes:
- File existence checks before loading; raises FileNotFoundError if required datasets are missing.
- Try/except around Earth Engine initialization and authentication; falls back to deterministic simulation when unavailable.
- Graceful handling of empty datasets; displays user-friendly errors and stops execution.
- Safe parsing of coordinates and properties with defaults to avoid crashes.
- Filtering out points beyond geotechnical envelopes to reduce noise.

```mermaid
flowchart TD
Load(["Load Dataset"]) --> Exists{"File Exists?"}
Exists -- No --> RaiseError["Raise FileNotFoundError"]
Exists -- Yes --> Parse["Parse JSON/GeoJSON"]
Parse --> Valid{"Valid Features?"}
Valid -- No --> Fallback["Use Defaults / Skip"]
Valid -- Yes --> Process["Process & Normalize"]
Process --> Export["Export Output"]
```

**Diagram sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [app.py:447-463](file://app.py#L447-L463)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [app.py:1-803](file://app.py#L1-L803)

### Automated Feature Validation Workflows
Automated validation ensures data integrity:
- Coordinate rounding to six decimals for precision.
- Severity enforcement to valid enums.
- Numeric field coercion with safe defaults.
- Trend generation when missing.
- Sensor flags derived from metadata for filtering.
- Distance-to-centerline calculations and envelope filtering.

**Section sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:326-388](file://app.py#L326-L388)

### Integration Patterns with Streamlit Dashboard
Integration patterns include:
- Sector catalog mapping corridors and alerts files per monitoring sector.
- Path resolution with fallbacks for alternate filenames and directories.
- Mtime-keyed caching to prevent stale reads.
- DataFrame normalization building has_insar/has_optical flags and defaulting missing fields.
- Layer filtering by sensor checkboxes and severity multiselect.
- Interactive PyDeck map with tooltips and selection sync to inspector.
- Inspector panel showing fused metrics, right-of-way offset gauge, sparkline plot, and directive box.
- CSV export of filtered alerts for work order management systems.
- PDF advisory generation with vector graphics and embedded telemetry.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Loader as "GeoJSON Loader"
participant DF as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Insp as "Inspector Panel"
participant Export as "CSV/PDF Export"
User->>App : "Select Sector & Filters"
App->>Loader : "Resolve & Load Files"
Loader-->>App : "GeoJSON Data"
App->>DF : "Build & Normalize DataFrame"
DF-->>App : "Filtered Alerts"
App->>Map : "Render Layers"
App->>Insp : "Show Selected Station"
User->>Export : "Download CSV / PDF"
Export-->>User : "Work Orders / Advisory"
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:558-677](file://app.py#L558-L677)
- [app.py:768-788](file://app.py#L768-L788)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)

## Dependency Analysis
External dependencies enable geospatial processing, visualization, and Earth Engine integration:
- Core libraries: streamlit, pydeck, matplotlib, geopandas, rasterio, numpy, pandas, shapely.
- Optional: earthengine-api for Sentinel-2 processing; gracefully handled when unavailable.
- Requirements file pins versions for reproducibility.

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
- Caching: Mtime-keyed caching prevents redundant loads and stale reads.
- Filtering: Early filtering by sensor layers and severity reduces DataFrame size for rendering.
- Sampling: Radar processing limits output to a fixed number of alerts to control payload size.
- Earth Engine: Server-side compositing and masking minimize local compute load; fallback simulation avoids blocking when credentials are unavailable.
- Visualization: PyDeck layers use pickable options and auto-highlight for responsive interactions.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset files: Ensure processing scripts have run and outputs exist; app displays explicit errors and halts gracefully.
- Earth Engine auth failures: Script attempts interactive auth and falls back to deterministic simulation; verify project ID and credentials.
- Empty datasets: App shows warnings and stops; re-run processing to generate features.
- Invalid severity values: Normalization enforces valid enums; check source data for typos.
- Coordinate precision: Coordinates are rounded; ensure input geometries are valid WGS84 points.

**Section sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [app.py:447-463](file://app.py#L447-L463)

## Conclusion
The multi-spectral alert standardization pipeline successfully consolidates InSAR and optical sensor outputs into a unified, validated schema. Robust normalization, severity ranking, and sorting ensure consistent classification and prioritization. The Streamlit dashboard integrates seamlessly with standardized alerts, providing interactive visualization, detailed inspection, and export capabilities for operational workflows. Fault-tolerant design and automated validation enhance reliability across diverse environments and data conditions.

[No sources needed since this section summarizes without analyzing specific files]