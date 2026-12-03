# Data Processing Orchestration

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [alerts.geojson](file://data/alerts.geojson)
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
This document describes the data processing orchestration layer that transforms raw GeoJSON telemetry into visualization-ready DataFrames for a dual-sensor infrastructure diagnostic application. It focuses on:
- MTIME-keyed caching using Streamlit’s `@st.cache_data` to avoid stale reads and reduce recomputation.
- Robust GeoJSON loading with fallback path resolution and error handling for missing or empty datasets.
- DataFrame construction pipelines that normalize alert features into standardized schemas, including severity classification, color assignment, metric extraction, and sensor tagging.
- Correlation between Sentinel-1 InSAR and Sentinel-2 Optical sensors, coherence thresholding, and hazard type classification.
- System context diagrams showing data flow from raw GeoJSON through processing to map-ready outputs.
- Performance optimization strategies, memory management considerations, and error handling patterns for corrupted or incomplete data sources.

## Project Structure
The orchestration layer is primarily implemented in the main application file and supported by a standardization script that prepares input datasets.

```mermaid
graph TB
A["Raw GeoJSON<br/>data/alerts*.geojson"] --> B["Path Resolution<br/>resolve_filepath()"]
B --> C["MTIME-Keyed Load<br/>load_geojson_with_mtime()"]
C --> D["DataFrame Construction<br/>build_sector_dataframe()"]
D --> E["Sensor Tagging & Thresholds<br/>has_insar / has_optical / coherence"]
E --> F["Filtering & Visualization<br/>PyDeck Layers + Inspector"]
G["Standardization Script<br/>standardize_alerts.py"] --> A
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [standardize_alerts.py:14-91](file://standardize_alerts.py#L14-L91)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Core Components
- Path resolution and fallback strategy ensure robust ingestion across different deployment layouts.
- MTIME-keyed caching prevents stale reads when files change between Streamlit reruns.
- The DataFrame builder normalizes heterogeneous alert properties into a consistent schema suitable for mapping and inspection.
- Sensor detection logic correlates Sentinel-1 InSAR and Sentinel-2 Optical metadata to enable layered filtering.
- Coherence thresholds vary by sector type (utility vs IPP), aligning geotechnical sensitivity with asset criticality.
- Hazard types are standardized and paired with severity-driven colors and recommendations.

Key responsibilities:
- Resolve file paths safely and return None if not found.
- Cache GeoJSON parsing keyed by mtime.
- Normalize coordinates, severity, colors, metrics, and sensor tags.
- Provide defaults for missing fields to keep downstream rendering stable.
- Generate filtered views for PyDeck layers and inspector panels.

**Section sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-477](file://app.py#L447-L477)

## Architecture Overview
The pipeline ingests GeoJSON, caches parsed content keyed by modification time, constructs normalized DataFrames, applies sensor and severity filters, and renders interactive maps and inspectors.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Resolver as "resolve_filepath()"
participant Loader as "load_geojson_with_mtime()"
participant Builder as "build_sector_dataframe()"
participant Filter as "Layer/Severity Filters"
participant Map as "PyDeck Layers"
participant Inspector as "Inspector Panel"
User->>App : Select Sector and Filters
App->>Resolver : Resolve corridor/alerts paths
alt Alerts missing
App-->>User : Error and stop
else Alerts present
App->>Loader : Load alerts GeoJSON (mtime-keyed)
Loader-->>App : Parsed JSON
App->>Builder : Build normalized DataFrame
Builder-->>App : DataFrame with standardized columns
App->>Filter : Apply sensor and severity masks
Filter-->>App : Filtered DataFrame
App->>Map : Render ScatterplotLayer and PathLayer
App->>Inspector : Populate station details and metrics
end
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-477](file://app.py#L447-L477)
- [app.py:572-638](file://app.py#L572-L638)

## Detailed Component Analysis

### MTIME-Keyed Caching and GeoJSON Loading
- `resolve_filepath()` tries multiple candidate paths and returns the first valid non-empty file; otherwise returns None.
- `load_geojson_with_mtime()` is decorated with `@st.cache_data` and uses the file’s mtime as part of the cache key to invalidate stale entries when files change.
- Missing alerts trigger an error message and early termination to prevent downstream failures.

```mermaid
flowchart TD
Start(["Start"]) --> TryPaths["Try candidate paths"]
TryPaths --> Exists{"File exists and size > 0?"}
Exists --> |Yes| ReturnPath["Return resolved path"]
Exists --> |No| NextCandidate["Try next candidate"]
NextCandidate --> TryPaths
TryPaths --> |All failed| ReturnNone["Return None"]
ReturnPath --> End(["End"])
ReturnNone --> End
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)

**Section sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:447-452](file://app.py#L447-L452)

### DataFrame Construction Pipeline
`build_sector_dataframe()` performs normalization and enrichment:
- Extracts geometry coordinates and converts them to numeric longitude/latitude.
- Normalizes severity to one of CRITICAL, WARNING, NOMINAL; defaults to NOMINAL if invalid.
- Assigns color RGB and hex values based on severity or existing properties.
- Detects sensor presence via string matching in the sensor field; defaults to InSAR if neither tag is present.
- Extracts numeric metrics: displacement value, NDWI soil saturation, NDMI moisture index, coherence, distance to centerline, corridor kilometer marking.
- Sets default coherence thresholds depending on sector type: utility uses a lower threshold than IPP.
- Produces standardized columns: id, asset_id, hazard_type, severity, color_rgb, color_hex, lon, lat, corridor_km, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, dist_to_centerline_m, has_insar, has_optical, metric, recommendation.

```mermaid
flowchart TD
Entry(["Entry: build_sector_dataframe"]) --> ReadJSON["Read cached GeoJSON"]
ReadJSON --> Iterate["Iterate features"]
Iterate --> ParseProps["Parse properties and geometry"]
ParseProps --> NormalizeCoords["Extract lon/lat"]
NormalizeCoords --> ClassifySeverity["Classify severity"]
ClassifySeverity --> AssignColors["Assign color_rgb/color_hex"]
AssignColors --> DetectSensors["Detect has_insar/has_optical"]
DetectSensors --> ExtractMetrics["Extract numeric_val, ndwi, ndmi, coherence, offset, km"]
ExtractMetrics --> SetDefaults["Apply defaults and thresholds"]
SetDefaults --> AppendRow["Append normalized row"]
AppendRow --> Iterate
Iterate --> Done(["Build DataFrame"])
```

**Diagram sources**
- [app.py:325-388](file://app.py#L325-L388)

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)

### Sensor Correlation and Coherence Thresholding
- Sensor correlation is determined by inspecting the sensor property:
  - Sentinel-1 InSAR indicators include “Sentinel-1” or “InSAR”.
  - Sentinel-2 Optical indicators include “Sentinel-2”, “Optical”, or “GEE”.
- If neither indicator is present, the feature defaults to InSAR for display purposes.
- Coherence thresholds:
  - Utility sectors use a default coherence of 0.72.
  - IPP sectors use a default coherence of 0.78.
- These thresholds reflect differing geotechnical sensitivities and asset criticality profiles.

```mermaid
flowchart TD
S1["Sensor String"] --> CheckInSAR{"Contains 'Sentinel-1' or 'InSAR'?"}
CheckInSAR --> |Yes| HasInsar["has_insar = True"]
CheckInSAR --> |No| CheckOptical{"Contains 'Sentinel-2', 'Optical', or 'GEE'?"}
CheckOptical --> |Yes| HasOptical["has_optical = True"]
CheckOptical --> |No| DefaultInsar["Default has_insar = True"]
HasInsar --> Threshold{"Sector type?"}
HasOptical --> Threshold
DefaultInsar --> Threshold
Threshold --> |Utility| CohU["coherence default = 0.72"]
Threshold --> |IPP| CohI["coherence default = 0.78"]
```

**Diagram sources**
- [app.py:353-363](file://app.py#L353-L363)

**Section sources**
- [app.py:353-363](file://app.py#L353-L363)

### Hazard Type Classification and Color Assignment
- Hazard types are standardized per feature; defaults to “Subgrade Ground Subsidence” when absent.
- Severity classification ensures consistent UI badges and color coding:
  - CRITICAL maps to red (#ef4444).
  - WARNING maps to amber (#f59e0b).
  - NOMINAL maps to green (#10b981).
- If explicit color properties exist, they override defaults; otherwise, severity drives color assignment.

```mermaid
flowchart TD
H1["hazard_type present?"] --> |Yes| UseHazard["Use provided hazard_type"]
H1 --> |No| DefaultHazard["Set 'Subgrade Ground Subsidence'"]
S1["severity present?"] --> |Valid| KeepSeverity["Keep CRITICAL/WARNING/NOMINAL"]
S1 --> |Invalid| SetNominal["Set 'NOMINAL'"]
C1["color_rgb present?"] --> |Yes| UseColor["Use provided color_rgb and color_hex"]
C1 --> |No| SeverityColor["Derive color from severity"]
```

**Diagram sources**
- [app.py:335-351](file://app.py#L335-L351)
- [app.py:370-373](file://app.py#L370-L373)

**Section sources**
- [app.py:335-351](file://app.py#L335-L351)
- [app.py:370-373](file://app.py#L370-L373)

### Standardization Script for Multispectral Inputs
The standardization script prepares multispectral inputs by assigning severity, hazard type, colors, metrics, and sensor fusion labels. It also injects critical foundation breach scenarios for specific indices to demonstrate live pitching behavior.

```mermaid
flowchart TD
Start(["Start: read multispectral GeoJSON"]) --> Loop["Iterate features"]
Loop --> Decide{"Index in critical set?"}
Decide --> |Yes| Critical["Set CRITICAL, hazard, color, recommendation"]
Decide --> |No| MoistureCheck{"NDWI > 0.05 or periodic marker?"}
MoistureCheck --> |Yes| Warning["Set WARNING, hazard, color, recommendation"]
MoistureCheck --> |No| Nominal["Set NOMINAL, hazard, color, recommendation"]
Critical --> Append["Append standardized feature"]
Warning --> Append
Nominal --> Append
Append --> Loop
Loop --> Export["Write standardized GeoJSON"]
```

**Diagram sources**
- [standardize_alerts.py:23-84](file://standardize_alerts.py#L23-L84)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Dependency Analysis
The orchestration layer depends on:
- Filesystem access for GeoJSON ingestion.
- Streamlit caching for performance.
- Pandas for DataFrame operations.
- PyDeck for map rendering.
- Matplotlib for PDF advisory generation.

```mermaid
graph TB
App["app.py"] --> Cache["@st.cache_data"]
App --> IO["File I/O"]
App --> Pandas["pandas.DataFrame"]
App --> PyDeck["pydeck.Deck/Layers"]
App --> Plot["matplotlib.pyplot"]
Std["standardize_alerts.py"] --> IO
Std --> JSON["json.load/dump"]
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [standardize_alerts.py:1-15](file://standardize_alerts.py#L1-L15)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:318-322](file://app.py#L318-L322)
- [standardize_alerts.py:1-15](file://standardize_alerts.py#L1-L15)

## Performance Considerations
- MTIME-keyed caching reduces recomputation when files do not change; ensure mtime is passed explicitly to invalidate cache on updates.
- Avoid unnecessary re-parsing by caching at the GeoJSON level before DataFrame construction.
- For large datasets:
  - Pre-filter features during iteration to minimize memory footprint.
  - Use vectorized pandas operations where possible after initial normalization.
  - Consider chunked processing if GeoJSON exceeds available memory.
- Rendering performance:
  - Limit visible points via sensor and severity filters.
  - Use appropriate radius ranges and pickable layers to balance interactivity and GPU load.
- Memory management:
  - Close matplotlib figures after generating PDFs to free resources.
  - Reuse computed bounds and zoom levels to avoid repeated calculations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file:
  - Symptom: Application shows an error and stops.
  - Cause: `resolve_filepath()` returns None for alerts.
  - Action: Ensure the alerts GeoJSON exists in one of the candidate paths and is non-empty.
- Empty dataset:
  - Symptom: Error indicating zero alert features.
  - Cause: GeoJSON contains no features.
  - Action: Validate the input GeoJSON structure and regenerate via the standardization script if necessary.
- Invalid severity or missing color:
  - Symptom: Unexpected colors or nominal severity.
  - Cause: Properties missing or malformed.
  - Action: Ensure severity is one of CRITICAL, WARNING, NOMINAL; provide color_rgb if overriding defaults.
- Sensor detection mismatch:
  - Symptom: Layer filters hide expected points.
  - Cause: Sensor string does not match expected keywords.
  - Action: Update sensor metadata to include “Sentinel-1”, “InSAR”, “Sentinel-2”, “Optical”, or “GEE”.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:335-351](file://app.py#L335-L351)
- [app.py:353-363](file://app.py#L353-L363)

## Conclusion
The data processing orchestration layer provides a robust, cache-aware pipeline that normalizes heterogeneous GeoJSON telemetry into standardized, visualization-ready DataFrames. It integrates sensor correlation, coherence thresholding, and hazard classification to support dual-sensor diagnostics. With careful attention to caching keys, filtering strategies, and memory usage, the system scales to larger datasets while maintaining responsive interactivity and reliable error handling.

[No sources needed since this section summarizes without analyzing specific files]