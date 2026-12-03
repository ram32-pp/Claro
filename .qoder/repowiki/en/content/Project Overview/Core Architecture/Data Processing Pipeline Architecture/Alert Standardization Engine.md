# Alert Standardization Engine

<cite>
**Referenced Files in This Document**
- [standardize_alerts.py](file://standardize_alerts.py)
- [app.py](file://app.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [alerts_jhimpir_multispectral.geojson](file://data/alerts_jhimpir_multispectral.geojson)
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
The Alert Standardization Engine transforms multi-spectral satellite telemetry into a unified GeoJSON schema suitable for visualization, inspection, and export. It validates inputs across different directory layouts, classifies alert severity using NDWI thresholds and critical index mapping, normalizes properties to consistent fields, and fuses InSAR displacement with vegetation indices into a single metric string. The system also injects live-pitching critical foundation breaches for demonstration scenarios while maintaining consistency across sensor types.

## Project Structure
The engine is composed of:
- A standardization script that reads multispectral alerts, applies severity classification, and writes standardized features.
- An application layer that resolves input paths, builds normalized dataframes, filters by sensor and severity, and renders interactive maps and inspector panels.
- Supporting scripts for radar processing, optical processing, and dual-sensor merging.
- Sample GeoJSON datasets under the data directory used as both inputs and outputs.

```mermaid
graph TB
subgraph "Data Layer"
D1["data/alerts_jhimpir_multispectral.geojson"]
D2["data/radar_alerts.geojson"]
D3["data/optical_alerts.geojson"]
D4["data/alerts_jhimpir.geojson"]
end
subgraph "Processing Scripts"
S1["standardize_alerts.py"]
S2["scripts/process_radar.py"]
S3["scripts/process_optical.py"]
S4["scripts/merge_alerts.py"]
end
subgraph "Application Layer"
A1["app.py"]
end
D1 --> S1
S1 --> D4
D2 --> S4
D3 --> S4
S4 --> D4
D4 --> A1
D2 --> A1
D3 --> A1
```

**Diagram sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:304-388](file://app.py#L304-L388)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-388](file://app.py#L237-L388)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

## Core Components
- Input validation and path resolution:
  - The standardization script checks for the multispectral dataset at a primary path and falls back to an alternate location; it raises a clear error if missing.
  - The application layer provides robust path resolution across multiple candidate locations and validates non-empty files before loading.
- Severity classification algorithm:
  - Critical indices are mapped to specific turbine tags and forced to CRITICAL severity with hazard type “Critical Foundation Scour & Tie-Beam Shift”.
  - For other features, NDWI thresholding determines WARNING vs NOMINAL categories.
- Property normalization:
  - Generates asset_id, hazard_type, color_hex, color_rgb, numeric_val, corridor_km, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, dist_to_centerline_m, coherence, sensor, recommendation, and a fused metric string combining InSAR displacement and NDWI values.
- Live pitching injection:
  - Specific indices are injected as critical foundation breaches for demonstration purposes, ensuring immediate visibility during live pitches.

**Section sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [standardize_alerts.py:21-61](file://standardize_alerts.py#L21-L61)
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:325-388](file://app.py#L325-L388)

## Architecture Overview
The pipeline integrates multispectral ingestion, optional radar and optical feeds, and a unified standardization step. The application consumes standardized outputs and supports filtering by sensor layers and severity.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "app.py"
participant Std as "standardize_alerts.py"
participant Radar as "scripts/process_radar.py"
participant Optical as "scripts/process_optical.py"
participant Merge as "scripts/merge_alerts.py"
participant Data as "data/*.geojson"
User->>App : Select sector and filters
App->>Data : Resolve and load alerts/corridor
App->>App : Normalize features to DataFrame
App-->>User : Render map + inspector
Note over Std,Radar,Optical,Merge : Optional preprocessing pipelines
Radar->>Data : Export radar_alerts.geojson
Optical->>Data : Export optical_alerts.geojson
Merge->>Data : Merge SAR + OPT into alerts.geojson
Std->>Data : Read multispectral alerts
Std->>Std : Classify severity (NDWI + critical indices)
Std->>Std : Normalize properties and fuse metrics
Std->>Data : Write standardized alerts_jhimpir.geojson
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [standardize_alerts.py:8-89](file://standardize_alerts.py#L8-L89)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Detailed Component Analysis

### Input Validation and Path Resolution
- The standardization script attempts to open a primary path for the multispectral dataset; if not found, it tries an alternate path and raises FileNotFoundError if still missing.
- The application layer defines a resolver that checks multiple candidate paths including base name, data subdirectory, and asset naming variants. It ensures files exist and are non-empty before proceeding.

```mermaid
flowchart TD
Start(["Start"]) --> TryPrimary["Try primary path"]
TryPrimary --> Exists{"Exists?"}
Exists --> |Yes| Load["Load JSON"]
Exists --> |No| TryFallback["Try fallback path"]
TryFallback --> FallbackExists{"Exists?"}
FallbackExists --> |Yes| Load
FallbackExists --> |No| RaiseError["Raise FileNotFoundError"]
Load --> End(["End"])
RaiseError --> End
```

**Diagram sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [app.py:304-315](file://app.py#L304-L315)

**Section sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [app.py:304-315](file://app.py#L304-L315)

### Severity Classification Algorithm
- Critical indices map to specific turbine tags and force CRITICAL severity with a defined hazard type and color coding.
- For non-critical features:
  - If NDWI > 0.05 or every 15th index, classify as WARNING with “Subgrade Moisture Accumulation”.
  - Otherwise, classify as NOMINAL with “Stable Dry Subgrade”.
- The algorithm uses NDWI thresholds and index-based rules to ensure predictable behavior for live demonstrations.

```mermaid
flowchart TD
Start(["Feature Index"]) --> CheckCritical{"Index in critical_indices?"}
CheckCritical --> |Yes| SetCritical["Set severity=CRITICAL<br/>hazard_type='Critical Foundation Scour & Tie-Beam Shift'<br/>color_hex='#ef4444'<br/>color_rgb=[239,68,68,230]"]
CheckCritical --> |No| CheckNDWI{"ndwi > 0.05 OR idx % 15 == 0?"}
CheckNDWI --> |Yes| SetWarning["Set severity=WARNING<br/>hazard_type='Subgrade Moisture Accumulation'<br/>color_hex='#f59e0b'<br/>color_rgb=[245,158,11,230]"]
CheckNDWI --> |No| SetNominal["Set severity=NOMINAL<br/>hazard_type='Stable Dry Subgrade'<br/>color_hex='#10b981'<br/>color_rgb=[16,185,129,230]"]
SetCritical --> End(["End"])
SetWarning --> End
SetNominal --> End
```

**Diagram sources**
- [standardize_alerts.py:21-61](file://standardize_alerts.py#L21-L61)

**Section sources**
- [standardize_alerts.py:21-61](file://standardize_alerts.py#L21-L61)

### Property Normalization and Metric Fusion
- Each feature receives standardized properties:
  - id: generated as ALT-JHM-NNN
  - asset_id: derived from turbine tag or access track numbering
  - hazard_type: based on severity classification
  - severity: CRITICAL/WARNING/NOMINAL
  - color_hex and color_rgb: consistent hex and RGBA arrays per severity
  - metric: fused string combining InSAR displacement (numeric_val) and NDWI value
  - numeric_val: InSAR displacement in mm
  - corridor_km, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover: preserved or adjusted
  - dist_to_centerline_m, coherence: computed or defaulted
  - sensor: set to “Sentinel-1 InSAR + Sentinel-2 GEE Fusion”
  - recommendation: contextual directive per severity
- The fusion metric string combines displacement and NDWI for quick interpretation.

```mermaid
classDiagram
class Feature {
+string type
+Geometry geometry
+Properties properties
}
class Properties {
+string id
+string asset_id
+string hazard_type
+string severity
+string color_hex
+number[] color_rgb
+string metric
+float numeric_val
+float corridor_km
+float ndwi_soil_saturation
+float ndmi_moisture_index
+float ndvi_surface_cover
+float dist_to_centerline_m
+float coherence
+string sensor
+string recommendation
}
Feature --> Properties : "has"
```

**Diagram sources**
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)

**Section sources**
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)

### Critical Foundation Breach Injection for Live Pitching
- Specific indices are mapped to turbine tags and forced to CRITICAL severity with a distinct hazard type and recommendation.
- This ensures that during live demonstrations, critical foundation issues are immediately visible and actionable.

```mermaid
flowchart TD
Start(["Iterate Features"]) --> CheckIdx{"idx in critical_indices?"}
CheckIdx --> |Yes| Inject["Set asset_id='Turbine Pad #Tag (Vestas V110 2.0MW)'<br/>severity='CRITICAL'<br/>hazard_type='Critical Foundation Scour & Tie-Beam Shift'<br/>recommendation='Urgent tie-beam structural audit...'"]
CheckIdx --> |No| Continue["Proceed with NDWI-based classification"]
Inject --> Next["Next Feature"]
Continue --> Next
Next --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:21-41](file://standardize_alerts.py#L21-L41)

**Section sources**
- [standardize_alerts.py:21-41](file://standardize_alerts.py#L21-L41)

### Consistency Across Sensor Types
- Radar processing produces alerts with consistent fields such as id, hazard_type, severity, metric, numeric_val, coherence, dist_to_centerline_m, asset_id, sensor, and recommendation.
- Optical processing generates alerts with similar fields tailored to vegetation intrusion hazards.
- The merge script normalizes both feeds to a common schema, ensuring consistent IDs, hazard types, asset names, and trend metadata.

```mermaid
graph LR
R["Radar Alerts"] --> M["Merge Script"]
O["Optical Alerts"] --> M
M --> U["Unified Schema"]
U --> A["Application Layer"]
```

**Diagram sources**
- [process_radar.py:82-112](file://scripts/process_radar.py#L82-L112)
- [process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)

**Section sources**
- [process_radar.py:82-112](file://scripts/process_radar.py#L82-L112)
- [process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)

## Dependency Analysis
- The standardization script depends on the presence of the multispectral GeoJSON file and writes a standardized output.
- The application layer depends on resolved paths and normalized dataframes built from GeoJSON features.
- Radar and optical scripts produce intermediate GeoJSON files consumed by the merge script and optionally by the application.

```mermaid
graph TB
Std["standardize_alerts.py"] --> Out["data/alerts_jhimpir.geojson"]
App["app.py"] --> DF["DataFrame Build"]
DF --> Map["PyDeck Map"]
DF --> Insp["Inspector Panel"]
Radar["scripts/process_radar.py"] --> ROut["data/radar_alerts.geojson"]
Optical["scripts/process_optical.py"] --> OOut["data/optical_alerts.geojson"]
Merge["scripts/merge_alerts.py"] --> MOut["data/alerts.geojson"]
ROut --> Merge
OOut --> Merge
MOut --> App
```

**Diagram sources**
- [standardize_alerts.py:86-89](file://standardize_alerts.py#L86-L89)
- [app.py:325-388](file://app.py#L325-L388)
- [process_radar.py:116-118](file://scripts/process_radar.py#L116-L118)
- [process_optical.py:110-115](file://scripts/process_optical.py#L110-L115)
- [merge_alerts.py:74-76](file://scripts/merge_alerts.py#L74-L76)

**Section sources**
- [standardize_alerts.py:86-89](file://standardize_alerts.py#L86-L89)
- [app.py:325-388](file://app.py#L325-L388)
- [process_radar.py:116-118](file://scripts/process_radar.py#L116-L118)
- [process_optical.py:110-115](file://scripts/process_optical.py#L110-L115)
- [merge_alerts.py:74-76](file://scripts/merge_alerts.py#L74-L76)

## Performance Considerations
- Input validation avoids unnecessary I/O by checking existence and size before loading.
- Caching in the application layer prevents stale reads by keying on file modification time.
- Filtering by sensor layers and severity reduces dataframe size for rendering.
- Metric fusion is performed once per feature during standardization, minimizing repeated computations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing multispectral dataset:
  - The standardization script raises FileNotFoundError if neither primary nor fallback paths exist. Ensure the file is present or adjust paths accordingly.
- Empty or invalid GeoJSON:
  - The application layer checks for zero features and displays an error. Validate the input file structure and ensure it contains valid features.
- Path resolution failures:
  - Confirm that candidate paths include the correct base name, data subdirectory, and asset naming variants. Verify file sizes are non-zero.

**Section sources**
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [app.py:447-463](file://app.py#L447-L463)

## Conclusion
The Alert Standardization Engine provides a robust pipeline for transforming multi-spectral satellite data into a unified GeoJSON format. It handles input validation across different directory structures, classifies severity using NDWI thresholds and critical index mapping, normalizes properties consistently, and fuses InSAR displacement with vegetation indices. Critical foundation breaches are injected for live pitching scenarios, and the system maintains consistency across sensor types through standardized schemas and merging logic.

[No sources needed since this section summarizes without analyzing specific files]