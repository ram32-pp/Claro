# Sector Management System

<cite>
**Referenced Files in This Document**   
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [jhimpir_ipp_asset.geojson](file://data/jhimpir_ipp_asset.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [alerts_dhabeji.geojson](file://data/alerts_dhabeji.geojson)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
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
This document explains the sector management subsystem that powers the infrastructure diagnostic application. It focuses on how sectors are declared, resolved, loaded, and visualized for two infrastructure families: utility grids and wind farm corridors. It also documents alert standardization, corridor geometry processing, buffer zone behavior, sensor-specific filtering, and concrete configuration examples for Jamshoro-Karachi 500kV line, Dhabeji-Bin Qasim 132kV grid, and Jhimpir wind corridor.

The goal is to make the system understandable for both operators and developers, while providing actionable guidance for configuration, data preparation, and troubleshooting.

## Project Structure
At runtime, the application reads a small catalog of sectors from the main entry point. Each sector points to:
- A corridor asset file (utility centerline or wind turbine assets).
- An alerts GeoJSON file with standardized telemetry records.
- A sector type that controls visualization defaults and buffer envelopes.

```mermaid
graph TB
App["Application Entry<br/>Sector Selection"] --> Catalog["SECTOR_CATALOG<br/>Utility Grids + Wind Corridors"]
Catalog --> Resolver["File Path Resolver<br/>Fallback Handling"]
Resolver --> Corridor["Corridor GeoJSON<br/>LineString / MultiLineString"]
Resolver --> Alerts["Alerts GeoJSON<br/>Standardized Features"]
Alerts --> DataFrame["Normalized DataFrame<br/>Severity + Sensor Flags"]
DataFrame --> Map["PyDeck Visualization<br/>PathLayer + ScatterplotLayer"]
DataFrame --> Inspector["Inspector Panel<br/>Metrics + Advisory"]
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-628](file://app.py#L572-L628)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:447-459](file://app.py#L447-L459)

## Core Components
- SECTOR_CATALOG: Declares available monitoring sectors, their corridor and alerts files, and their infrastructure type.
- File path resolver: Resolves primary paths, fallback basenames, data directory prefixes, and IPP asset filename variants.
- Alert loader and normalizer: Converts raw GeoJSON features into a unified DataFrame with severity, color, sensor flags, coherence, offset, stationing, and recommendations.
- Corridor extractor: Parses LineString and MultiLineString geometries into PyDeck PathLayer-compatible paths.
- Sector type logic: Controls default coherence, buffer envelope size, KPI labels, inspector title, and export naming.

Key responsibilities by component:
- Sector declaration and selection: app.py
- Data normalization and visualization parameters: app.py
- Alert standardization pipeline: standardize_alerts.py
- Sector validation helper: scripts/verify_app_sectors.py
- Dual-sensor consolidation helper: scripts/merge_alerts.py

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [merge_alerts.py:1-23](file://scripts/merge_alerts.py#L1-L23)

## Architecture Overview
The sector management flow begins with user selection, resolves data files, loads and normalizes alerts, extracts corridor paths, computes view parameters, and renders map layers plus an inspector panel.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit UI"
participant Catalog as "SECTOR_CATALOG"
participant Resolver as "resolve_filepath()"
participant Loader as "load_geojson_with_mtime()"
participant Builder as "build_sector_dataframe()"
participant Extractor as "extract_corridor_paths()"
participant Deck as "PyDeck Layers"
User->>UI : Select Monitoring Sector
UI->>Catalog : Read selected sector metadata
UI->>Resolver : Resolve corridor and alerts paths
Resolver-->>UI : Resolved file paths
UI->>Loader : Load corridor GeoJSON
Loader-->>UI : Corridor object
UI->>Builder : Normalize alerts to DataFrame
Builder-->>UI : DataFrame with standardized fields
UI->>Extractor : Extract LineString/MultiLineString paths
Extractor-->>UI : PathLayer data
UI->>Deck : Render PathLayer + ScatterplotLayer
Deck-->>User : Interactive map and inspector
```

**Diagram sources**
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:572-628](file://app.py#L572-L628)

## Detailed Component Analysis

### SECTOR_CATALOG Data Structure
The catalog defines three example sectors:
- Utility grid sectors: Jamshoro-Karachi 500kV line and Dhabeji-Bin Qasim 132kV grid.
- Wind corridor sector: Jhimpir 50MW wind corridor.

Each entry includes:
- corridor: Path to corridor asset GeoJSON.
- alerts: Path to standardized alerts GeoJSON.
- type: Infrastructure classification ("utility" or "ipp").

Concrete examples:
- Jamshoro-Karachi 500kV line uses corridor_jamshoro.geojson and alerts_jamshoro.geojson with type "utility".
- Dhabeji-Bin Qasim 132kV grid uses corridor_dhabeji.geojson and alerts_dhabeji.geojson with type "utility".
- Jhimpir wind corridor uses jhimpir_ipp_asset.geojson and alerts_jimpir.geojson with type "ipp".

Impact of type:
- Default coherence values differ between utility and wind corridor sectors.
- Buffer envelope sizes differ: 60m for utility, 150m for wind corridor.
- KPI labels and inspector titles adapt to the sector family.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:654-656](file://app.py#L654-L656)
- [app.py:722-732](file://app.py#L722-L732)

### File Path Resolution and Fallback Handling
The resolver supports multiple candidate paths:
- Primary path from the catalog.
- Basename-only resolution.
- Prefixing with the data directory.
- Filename variant correction for IPP assets (jhimpir_ipp_asset vs jhimpir_iip_asset).

It returns the first existing non-empty file; otherwise None.

```mermaid
flowchart TD
Start(["Resolve Filepath"]) --> Candidate1["Use catalog path"]
Candidate1 --> Exists1{"Exists and non-empty?"}
Exists1 --> |Yes| Return1["Return catalog path"]
Exists1 --> |No| Candidate2["Use basename only"]
Candidate2 --> Exists2{"Exists and non-empty?"}
Exists2 --> |Yes| Return2["Return basename path"]
Exists2 --> |No| Candidate3["Prefix 'data/' to basename"]
Candidate3 --> Exists3{"Exists and non-empty?"}
Exists3 --> |Yes| Return3["Return data/basename path"]
Exists3 --> |No| Candidate4["Replace 'jhimpir_ipp_asset' with 'jhimpir_iip_asset'"]
Candidate4 --> Exists4{"Exists and non-empty?"}
Exists4 --> |Yes| Return4["Return corrected IPP asset path"]
Exists4 --> |No| Fail["Return None"]
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)

Operational notes:
- If alerts cannot be resolved, the application stops with an error instructing users to run processing first.
- If corridor is missing, the map still renders alerts without a corridor path layer.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-459](file://app.py#L447-L459)

### Dynamic Sector Loading Based on User Selection
The sidebar selectbox exposes all keys in SECTOR_CATALOG. The selected key determines:
- active_sector_info: The sector metadata dictionary.
- sector_type: Used throughout the app to adjust defaults and labels.

After selection, the app resolves corridor and alerts paths, loads them with mtime-based caching, builds the normalized DataFrame, filters by sensor layers and severity, and computes viewport center and zoom based on coordinate span.

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Selectbox"
participant App as "App Logic"
participant Catalog as "SECTOR_CATALOG"
participant Resolver as "resolve_filepath()"
participant Loader as "load_geojson_with_mtime()"
participant Builder as "build_sector_dataframe()"
User->>Sidebar : Choose sector
Sidebar->>App : selected_sector_name
App->>Catalog : Lookup metadata
App->>Resolver : Resolve corridor and alerts
Resolver-->>App : Paths
App->>Loader : Load corridor GeoJSON
Loader-->>App : Corridor object
App->>Builder : Build normalized DataFrame
Builder-->>App : DataFrame
```

**Diagram sources**
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:447-459](file://app.py#L447-L459)

**Section sources**
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:447-459](file://app.py#L447-L459)

### Sector Type Detection Logic
The sector type is read directly from the catalog entry under the "type" key. It is used to:
- Set default coherence values when missing in alerts.
- Adjust buffer envelope maximums for right-of-way offset gauges.
- Change KPI labels and inspector titles.
- Influence export filenames.

Type mapping:
- "utility": Transmission/substation grid assets.
- "ipp": Independent Power Producer wind corridor assets.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:362-362](file://app.py#L362-L362)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:654-656](file://app.py#L654-L656)
- [app.py:722-732](file://app.py#L722-L732)
- [app.py:774-774](file://app.py#L774-L774)

### Corridor Geometry Processing for Different Asset Types
The corridor extractor handles:
- LineString: Single continuous path.
- MultiLineString: Multiple segments aggregated into separate paths.

For utility sectors, the corridor typically represents a transmission line centerline. For wind corridors, the corridor asset may represent turbine access tracks or asset footprints. Regardless of asset type, the extractor converts coordinates to 2D lists suitable for PyDeck PathLayer.

```mermaid
flowchart TD
Input["Corridor GeoJSON"] --> Iterate["Iterate Features"]
Iterate --> CheckType{"Geometry Type"}
CheckType --> |LineString| ParseLS["Parse Coordinates to 2D List"]
CheckType --> |MultiLineString| ParseMLS["Iterate Lines and Parse Coordinates"]
ParseLS --> Append["Append Path Object"]
ParseMLS --> Append
Append --> Output["List of Path Objects for PyDeck"]
```

**Diagram sources**
- [app.py:391-408](file://app.py#L391-L408)

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)

### Alert Data Standardization Across Sectors
The standardization script transforms raw multispectral inputs into a consistent schema expected by the application:
- Assigns IDs, asset names, hazard types, severities, colors, metrics, numeric values, NDWI/NDMI indices, offsets, coherence, sensor strings, and recommendations.
- Injects critical foundation breach scenarios at specific indices for demonstration.
- Outputs a FeatureCollection aligned with the application’s DataFrame builder.

The application’s DataFrame builder further normalizes:
- Severity to one of CRITICAL, WARNING, NOMINAL.
- Color RGB/hex based on severity if not provided.
- Sensor flags based on sensor string presence.
- Coherence default depending on sector type.
- Offset and stationing defaults when missing.

```mermaid
flowchart TD
Raw["Raw Multispectral GeoJSON"] --> Loop["Iterate Features"]
Loop --> Classify{"Index or Threshold Rules"}
Classify --> Critical["Critical Foundation Breach"]
Classify --> Warning["Moisture Accumulation"]
Classify --> Nominal["Stable Dry Subgrade"]
Critical --> Fields["Assign ID, Asset, Hazard, Severity, Colors, Metrics"]
Warning --> Fields
Nominal --> Fields
Fields --> Output["Standardized FeatureCollection"]
```

**Diagram sources**
- [standardize_alerts.py:17-84](file://standardize_alerts.py#L17-L84)

Application-side normalization adds:
- Sensor detection flags.
- Coherence defaults per sector type.
- Missing field defaults for visualization.

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:325-388](file://app.py#L325-L388)

### Relationship Between Sector Selection and Visualization Parameters
Selection affects:
- Active sector metadata and type.
- Resolved file paths for corridor and alerts.
- Viewport center and zoom computed from alert coordinates.
- Layer visibility based on sensor checkboxes.
- Severity filter dropdown.
- KPI labels and inspector titles.
- Right-of-way offset gauge maximums.
- Export filenames.

```mermaid
graph TB
Selection["Selected Sector"] --> Metadata["Sector Metadata"]
Metadata --> Type["Sector Type"]
Type --> Defaults["Default Coherence + Buffer Envelope"]
Type --> Labels["KPI Labels + Inspector Title"]
Selection --> Paths["Resolved File Paths"]
Paths --> Data["Loaded Alerts + Corridor"]
Data --> View["Viewport Center + Zoom"]
Data --> Layers["Sensor Layer Filters"]
Layers --> Map["PyDeck Rendering"]
```

**Diagram sources**
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:478-483](file://app.py#L478-L483)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:572-628](file://app.py#L572-L628)
- [app.py:722-732](file://app.py#L722-L732)

**Section sources**
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:478-483](file://app.py#L478-L483)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:572-628](file://app.py#L572-L628)
- [app.py:722-732](file://app.py#L722-L732)

### Buffer Zone Calculations and Right-of-Way Offsets
Buffer zones are represented through the right-of-way offset gauge:
- Utility sectors use a 60m envelope.
- Wind corridor sectors use a 150m envelope.

The gauge percentage is calculated relative to the envelope maximum, clamped between 10% and 100%.

```mermaid
flowchart TD
Start(["Offset Value"]) --> EnvCheck{"Sector Type"}
EnvCheck --> |Utility| MaxU["Max Envelope = 60m"]
EnvCheck --> |Wind IPP| MaxW["Max Envelope = 150m"]
MaxU --> Calc["Gauge % = min(100, max(10, (offset/max)*100))"]
MaxW --> Calc
Calc --> Render["Render Gauge Bar"]
```

**Diagram sources**
- [app.py:722-732](file://app.py#L722-L732)

**Section sources**
- [app.py:722-732](file://app.py#L722-L732)

### Sensor-Specific Processing Workflows
Sensor detection is performed using substring matching on the sensor property:
- InSAR indicators: "Sentinel-1", "InSAR".
- Optical indicators: "Sentinel-2", "Optical", "GEE".

If neither indicator is present, the record defaults to InSAR for display purposes.

Filtering:
- Users can toggle InSAR and Optical layers.
- Records are included if they match any enabled layer.
- Severity multiselect further narrows results.

```mermaid
flowchart TD
Record["Alert Record"] --> Detect["Detect Sensor Strings"]
Detect --> HasINSAR{"Has InSAR?"}
Detect --> HasOPT{"Has Optical?"}
HasINSAR --> |Yes| FlagINSAR["has_insar = True"]
HasINSAR --> |No| DefaultINSAR["has_insar = True (default)"]
HasOPT --> |Yes| FlagOPT["has_optical = True"]
HasOPT --> |No| NoOPT["has_optical = False"]
FlagINSAR --> Filter["Apply Layer Filters"]
FlagOPT --> Filter
DefaultINSAR --> Filter
NoOPT --> Filter
```

**Diagram sources**
- [app.py:353-358](file://app.py#L353-L358)
- [app.py:466-476](file://app.py#L466-L476)

**Section sources**
- [app.py:353-358](file://app.py#L353-L358)
- [app.py:466-476](file://app.py#L466-L476)

### Concrete Configuration Examples

#### Jamshoro-Karachi 500kV Line
- Sector name: Sector 1: Jamshoro-Karachi 500kV Line.
- Corridor file: data/corridor_jamshoro.geojson.
- Alerts file: data/alerts_jamshoro.geojson.
- Type: utility.
- Expected behavior:
  - Utility KPI labels and inspector title.
  - 60m buffer envelope.
  - Default coherence tuned for persistent scatterers.

**Section sources**
- [app.py:237-242](file://app.py#L237-L242)
- [app.py:527-551](file://app.py#L527-L551)
- [app.py:654-656](file://app.py#L654-L656)
- [app.py:722-732](file://app.py#L722-L732)

#### Dhabeji-Bin Qasim 132kV Grid
- Sector name: Sector 2: Dhabeji-Bin Qasim 132kV Grid.
- Corridor file: data/corridor_dhabeji.geojson.
- Alerts file: data/alerts_dhabeji.geojson.
- Type: utility.
- Expected behavior: Same utility defaults as above.

**Section sources**
- [app.py:243-247](file://app.py#L243-L247)
- [app.py:527-551](file://app.py#L527-L551)
- [app.py:654-656](file://app.py#L654-L656)
- [app.py:722-732](file://app.py#L722-L732)

#### Jhimpir Wind Corridor
- Sector name: Sector 3: Jhimpir 50MW Wind Corridor (IPP).
- Corridor file: data/jhimpir_ipp_asset.geojson.
- Alerts file: data/alerts_jhimpir.geojson.
- Type: ipp.
- Expected behavior:
  - Wind corridor KPI labels and inspector title.
  - 150m buffer envelope.
  - Default coherence tuned for wind assets.
  - Filename fallback to jhimpir_iip_asset.geojson if needed.

**Section sources**
- [app.py:248-253](file://app.py#L248-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:501-526](file://app.py#L501-L526)
- [app.py:654-656](file://app.py#L654-L656)
- [app.py:722-732](file://app.py#L722-L732)

## Dependency Analysis
The sector management subsystem depends on:
- Streamlit UI components for selection and interaction.
- PyDeck for geospatial rendering.
- Pandas for DataFrame operations.
- JSON loaders for GeoJSON ingestion.
- Optional scripts for data preparation and validation.

```mermaid
graph TB
App["app.py"] --> Streamlit["Streamlit UI"]
App --> PyDeck["PyDeck Layers"]
App --> Pandas["Pandas DataFrame"]
App --> JSON["JSON Loader"]
App --> Scripts["Validation & Prep Scripts"]
Scripts --> Verify["verify_app_sectors.py"]
Scripts --> Merge["merge_alerts.py"]
Scripts --> Standardize["standardize_alerts.py"]
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:572-628](file://app.py#L572-L628)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [merge_alerts.py:1-23](file://scripts/merge_alerts.py#L1-L23)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:263-271](file://app.py#L263-L271)
- [app.py:572-628](file://app.py#L572-L628)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [merge_alerts.py:1-23](file://scripts/merge_alerts.py#L1-L23)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Performance Considerations
- Caching: GeoJSON loading is cached keyed by file modification time to avoid stale reads.
- Filtering: Early filtering by sensor layers and severity reduces DataFrame size before visualization.
- Viewport computation: Zoom level adapts to coordinate span to keep the map readable.
- Layer construction: PathLayer is added only when corridor paths exist; ScatterplotLayer is added only when filtered data exists.

Recommendations:
- Keep alerts GeoJSON compact and pre-normalized.
- Avoid excessive feature counts in corridor files; prefer simplified LineStrings.
- Use severity filters to limit interactive load during exploration.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

Common issues and resolutions:
- Missing alerts dataset:
  - Symptom: Application stops with an error indicating missing dataset file.
  - Cause: resolve_filepath returned None for alerts.
  - Resolution: Run the alert standardization script to generate the required alerts GeoJSON file.

- Empty alerts dataset:
  - Symptom: Application stops with an error indicating zero alert features.
  - Cause: Alerts file exists but contains no features.
  - Resolution: Re-run standardization or merge scripts to populate features.

- Corridor file missing:
  - Symptom: Map renders without corridor path layer.
  - Cause: Corridor path could not be resolved or file is empty.
  - Resolution: Ensure the correct corridor GeoJSON exists and matches the sector catalog entry.

- IPP asset filename mismatch:
  - Symptom: Jhimpir sector fails to load corridor asset.
  - Cause: Filename variant difference (jhimpir_ipp_asset vs jhimpir_iip_asset).
  - Resolution: The resolver attempts a fallback replacement; ensure at least one variant exists.

- Sensor layer not visible:
  - Symptom: Selected sector shows no points after enabling a sensor layer.
  - Cause: Alert records lack corresponding sensor string indicators.
  - Resolution: Update alerts to include appropriate sensor strings or rely on default InSAR flagging.

- Severity filter hides all records:
  - Symptom: Inspector and table show no data.
  - Cause: Severity multiselect excludes all records.
  - Resolution: Adjust severity selection to include desired levels.

Verification helpers:
- scripts/verify_app_sectors.py validates sector files and basic schema assumptions.
- scripts/merge_alerts.py consolidates dual-sensor feeds with fault tolerance.
- standardize_alerts.py produces standardized alerts for wind corridor demonstrations.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:466-476](file://app.py#L466-L476)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [merge_alerts.py:1-23](file://scripts/merge_alerts.py#L1-L23)

## Conclusion
The sector management subsystem provides a robust, extensible framework for monitoring diverse infrastructure assets. By centralizing sector declarations, implementing resilient file path resolution, standardizing alert schemas, and adapting visualization parameters to sector type, it enables clear operational insights across utility grids and wind corridors. Operators can dynamically switch sectors, filter by sensor and severity, and inspect detailed telemetry, while developers can extend the catalog and processing pipelines with minimal friction.

[No sources needed since this section summarizes without analyzing specific files]