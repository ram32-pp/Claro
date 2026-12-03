# Transmission Line Corridor Analysis

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [corridor.geojson](file://data/corridor.geojson)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [alerts_dhabeji.geojson](file://data/alerts_dhabeji.geojson)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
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
This document explains how transmission line corridor analysis is implemented and used within the utility grid monitoring system. It focuses on geometric processing around power lines, including 60-meter geotechnical envelope buffer zones, corridor geometry validation, tower station identification, and spatial relationship calculations between infrastructure assets and satellite-derived alerts. The Jamshoro–Karachi 500kV Line and Dhabeji–Bin Qasim 132kV Grid corridors are documented with their coordinate systems and buffer zone parameters. Practical examples cover corridor data loading, geometry validation workflows, and integration with the main dashboard interface. Performance considerations for large-scale datasets and optimization techniques for real-time corridor analysis are also provided.

## Project Structure
The project provides a Streamlit-based dashboard that loads corridor geometries and alert features, normalizes them into tabular telemetry, and visualizes them on an interactive map. Supporting scripts process radar and optical satellite data to generate alerts and compute corridor-aligned metrics.

```mermaid
graph TB
subgraph "Dashboard"
APP["Streamlit App<br/>app.py"]
end
subgraph "Corridor Data"
CJ["Jamshoro Corridor<br/>data/corridor_jamshoro.geojson"]
CD["Dhabeji Corridor<br/>data/corridor_dhabeji.geojson"]
CG["Generic Corridor<br/>data/corridor.geojson"]
end
subgraph "Alert Data"
AJ["Jamshoro Alerts<br/>data/alerts_jamshoro.geojson"]
AD["Dhabeji Alerts<br/>data/alerts_dhabeji.geojson"]
end
subgraph "Processing Scripts"
PR["Radar Processing<br/>scripts/process_radar.py"]
PO["Optical Processing<br/>scripts/process_optical.py"]
JA["Multispectral Audit<br/>scripts/jhimpir_multispectral_audit.py"]
end
APP --> CJ
APP --> CD
APP --> AJ
APP --> AD
PR --> AJ
PO --> AJ
JA --> CG
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [corridor_dhabeji.geojson:1-509](file://data/corridor_dhabeji.geojson#L1-L509)
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [alerts_dhabeji.geojson:1-800](file://data/alerts_dhabeji.geojson#L1-L800)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)
- [jhimpir_multispectral_audit.py:190-208](file://scripts/jhimpir_multispectral_audit.py#L190-L208)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [corridor_dhabeji.geojson:1-509](file://data/corridor_dhabeji.geojson#L1-L509)
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [alerts_dhabeji.geojson:1-800](file://data/alerts_dhabeji.geojson#L1-L800)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)
- [jhimpir_multispectral_audit.py:190-208](file://scripts/jhimpir_multispectral_audit.py#L190-L208)

## Core Components
- Sector catalog and file resolution: The dashboard defines sector entries mapping names to corridor and alert GeoJSON files, then resolves actual paths with fallback logic.
- Alert normalization: Alert GeoJSON features are converted into a DataFrame with standardized fields such as severity, sensor type flags, numeric values, coherence, distance to centerline, corridor stationing, and recommendations.
- Corridor path extraction: Corridor LineString or MultiLineString coordinates are extracted into 2D lists for visualization.
- Buffer zone definitions: Corridor metadata includes inner right-of-way (RoW) and outer geotechnical buffers; the Jamshoro corridor specifies 30m inner RoW and 60m outer geotechnical envelope.
- Radar alert filtering by geotechnical envelope: Radar processing filters scatterers within 60 meters of the projected centerline and labels zones accordingly.
- Optical buffer usage: Optical processing constructs a 30-meter statutory RoW buffer around the corridor for vegetation intrusion detection.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)

## Architecture Overview
The architecture integrates satellite-derived alerts with corridor geometry to provide actionable insights for transmission line maintenance. The dashboard orchestrates data ingestion, normalization, filtering, and visualization.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App<br/>app.py"
participant FS as "File System<br/>GeoJSON"
participant Norm as "Normalization<br/>build_sector_dataframe"
participant Map as "PyDeck Layers"
participant Radar as "Radar Processing<br/>process_radar.py"
participant Optical as "Optical Processing<br/>process_optical.py"
User->>App : Select Monitoring Sector
App->>FS : Resolve Corridor & Alerts Paths
App->>Norm : Load & Normalize Alerts
Norm-->>App : DataFrame with standardized fields
App->>Map : Extract Corridor Paths & Build Layers
Radar-->>App : Alerts filtered within 60m Geotech Envelope
Optical-->>App : Alerts derived from 30m RoW Buffer
App-->>User : Interactive Map + Inspector Panel
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)

## Detailed Component Analysis

### Corridor Geometry Validation and Buffer Zones
- Coordinate reference systems: The Jamshoro corridor metadata declares WGS84 (EPSG:4326) and UTM Zone 42N (EPSG:32642). Lengths, spans, and centroids are included for validation and reporting.
- Buffer zones: Inner RoW buffer is 30 meters; outer geotechnical envelope is 60 meters. These define critical inspection zones for subsidence and vegetation intrusion.
- Path extraction: The dashboard extracts LineString/MultiLineString coordinates into 2D arrays for rendering.

```mermaid
flowchart TD
Start(["Load Corridor GeoJSON"]) --> ValidateCRS["Validate CRS EPSG:4326<br/>and Projected EPSG:32642"]
ValidateCRS --> ComputeLength["Compute Length & Spans"]
ComputeLength --> DefineBuffers["Define Buffers:<br/>Inner RoW = 30m<br/>Outer Geotech = 60m"]
DefineBuffers --> ExtractPaths["Extract 2D Paths for Visualization"]
ExtractPaths --> End(["Ready for Dashboard Layers"])
```

**Diagram sources**
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [app.py:391-408](file://app.py#L391-L408)

**Section sources**
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [app.py:391-408](file://app.py#L391-L408)

### Tower Station Identification Algorithms
- Station IDs and asset nomenclature: Alert features include unique IDs and asset identifiers referencing specific pylons or spans.
- Distance to centerline: Each alert carries a computed offset from the corridor centerline, enabling precise station localization along the route.
- Severity classification: Alerts are classified as CRITICAL, WARNING, or NOMINAL based on displacement rates and proximity to the centerline.

```mermaid
classDiagram
class AlertFeature {
+string id
+string asset_id
+float dist_to_centerline_m
+string severity
+float numeric_val
+float coherence
+string hazard_type
+string recommendation
+float corridor_km
}
class CorridorMetadata {
+string name
+int voltage_kv
+float row_inner_buffer_m
+float geotech_outer_buffer_m
+float length_km
+int span_count
}
AlertFeature --> CorridorMetadata : "uses buffer zones & stationing"
```

**Diagram sources**
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)

**Section sources**
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)

### Spatial Relationship Calculations Between Assets and Satellite-Derived Alerts
- Radar processing: Scatterers are projected to UTM, distances to the centerline are computed, and only those within 60 meters are retained. Zone labels distinguish inner foundation core (≤30m) and outer geotech shear zone (30–60m). Severity thresholds combine LOS rate and distance.
- Optical processing: A 30-meter statutory RoW buffer is constructed around the corridor for vegetation intrusion detection using dual-season Sentinel-2 composites.

```mermaid
flowchart TD
RStart(["Raster Pixels"]) --> ProjectUTM["Project to UTM Zone 42N"]
ProjectUTM --> DistCalc["Compute Distance to Centerline"]
DistCalc --> Filter60{"Distance ≤ 60m?"}
Filter60 --> |Yes| LabelZone["Label Zone:<br/>Inner ≤30m / Outer 30-60m"]
Filter60 --> |No| Discard["Discard Pixel"]
LabelZone --> Severity["Assign Severity Based on LOS Rate & Offset"]
Severity --> REnd(["Alert Feature"])
```

**Diagram sources**
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)

**Section sources**
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)

### Jamshoro–Karachi 500kV Line Specifications
- Corridor identity: Jamshoro–Karachi 500kV Double Circuit Lattice Tower Line.
- Metadata: Includes operator, voltage, circuit type, CRS, projected UTM, length, vertex count, span count, mean/max/min span lengths, and buffer parameters.
- Coordinates: WGS84 LineString coordinates define the route; centroid and bounding box are provided.

**Section sources**
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)

### Dhabeji–Bin Qasim 132kV Grid Specifications
- Corridor identity: Dhabeji–Bin Qasim 132kV/220kV Grid Interconnect.
- Metadata: Operator, voltage range, and total length are included. Coordinates are provided as a LineString with elevation placeholder values.

**Section sources**
- [corridor_dhabeji.geojson:481-500](file://data/corridor_dhabeji.geojson#L481-L500)

### Practical Examples: Corridor Data Loading and Geometry Validation Workflows
- File resolution: The dashboard resolves primary or fallback relative paths for corridor and alert files, ensuring robust loading even if filenames vary.
- Normalization: Alert features are normalized into a DataFrame with consistent fields for visualization and inspector panels.
- Path extraction: Corridor paths are extracted for PyDeck PathLayer rendering.

```mermaid
sequenceDiagram
participant App as "Streamlit App"
participant FS as "File System"
participant Norm as "Normalization"
participant Deck as "PyDeck"
App->>FS : resolve_filepath(corridor/alerts)
FS-->>App : Resolved Paths
App->>Norm : load_geojson_with_mtime()
Norm-->>App : GeoJSON Objects
App->>Norm : build_sector_dataframe()
Norm-->>App : DataFrame
App->>Deck : extract_corridor_paths()
Deck-->>App : Path Lists
```

**Diagram sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)

**Section sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)

### Integration With Main Dashboard Interface
- Sector selection: Sidebar selectbox chooses among predefined sectors, each mapped to corridor and alert files.
- Layer toggles: InSAR and optical layers can be toggled; severity filters further refine displayed alerts.
- KPI cards: Metrics include monitored corridor length, scatterer counts, signal coherence, and risk posture.
- Inspector panel: Displays selected station details, fused telemetry metrics, RoW offset gauge, time-series sparkline, and action directives.
- Export options: CSV export and PDF advisory generation are available per station.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:273-284](file://app.py#L273-L284)
- [app.py:488-551](file://app.py#L488-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The dashboard depends on corridor and alert GeoJSON files, while processing scripts produce or filter alerts based on geotechnical envelopes and RoW buffers.

```mermaid
graph TB
APP["app.py"]
CJ["corridor_jamshoro.geojson"]
CD["corridor_dhabeji.geojson"]
AJ["alerts_jamshoro.geojson"]
AD["alerts_dhabeji.geojson"]
PR["process_radar.py"]
PO["process_optical.py"]
JA["jhimpir_multispectral_audit.py"]
APP --> CJ
APP --> CD
APP --> AJ
APP --> AD
PR --> AJ
PO --> AJ
JA --> CJ
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [corridor_dhabeji.geojson:1-509](file://data/corridor_dhabeji.geojson#L1-L509)
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [alerts_dhabeji.geojson:1-800](file://data/alerts_dhabeji.geojson#L1-L800)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)
- [jhimpir_multispectral_audit.py:190-208](file://scripts/jhimpir_multispectral_audit.py#L190-L208)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [corridor_dhabeji.geojson:1-509](file://data/corridor_dhabeji.geojson#L1-L509)
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [alerts_dhabeji.geojson:1-800](file://data/alerts_dhabeji.geojson#L1-L800)
- [process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [process_optical.py:32-65](file://scripts/process_optical.py#L32-L65)
- [jhimpir_multispectral_audit.py:190-208](file://scripts/jhimpir_multispectral_audit.py#L190-L208)

## Performance Considerations
- Caching: GeoJSON loading uses mtime-keyed caching to avoid stale reads and reduce I/O overhead during repeated reruns.
- Filtering: Sensor layer and severity filters reduce dataset size before visualization, improving interactivity.
- Projection efficiency: Radar processing projects to UTM once and computes distances efficiently; consider batching operations for very large rasters.
- Buffer computation: Optical processing constructs a single 30m buffer around the corridor; reuse this buffer across image collections to minimize redundant computations.
- Rendering: PathLayer and ScatterplotLayer configurations use minimal pixel widths and radii to balance clarity and performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing dataset files: If the resolved alert file does not exist, the app displays an error and stops execution. Ensure processing scripts have run and output files are present.
- Empty alert datasets: If the alert GeoJSON contains zero features, the app reports an error. Verify preprocessing pipelines and input raster coverage.
- Coordinate issues: Ensure corridor coordinates are in WGS84 and that UTM projections are applied consistently when computing distances.
- Buffer mismatches: Confirm that inner RoW and outer geotechnical buffers match corridor metadata; discrepancies can cause incorrect zone labeling.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)

## Conclusion
The transmission line corridor analysis pipeline integrates corridor geometry, satellite-derived alerts, and dashboard visualization to support proactive maintenance of high-voltage infrastructure. The Jamshoro–Karachi 500kV Line and Dhabeji–Bin Qasim 132kV Grid corridors are defined with clear coordinate systems and buffer zones. Radar and optical processing enforce geotechnical envelopes and statutory RoW constraints, enabling accurate spatial relationships between assets and alerts. The dashboard provides intuitive controls, KPIs, and inspector tools to interpret telemetry and generate actionable advisories. Optimizations such as caching, filtering, and efficient projection/buffering ensure scalability for large datasets and real-time analysis.