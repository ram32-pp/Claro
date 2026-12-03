# Sector Catalog System

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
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
This document explains the dynamic sector catalog system that powers infrastructure monitoring across different asset types, including utility grids and wind farm corridors. It covers:
- The sector configuration schema used to define each monitoring sector
- File path resolution mechanisms for corridor and alert datasets
- Type-specific parameter tuning (utility vs IPP)
- A factory-style approach for creating sector-specific visualizations and processing pipelines
- The sector switching workflow, including validation checks, fallback paths, and error handling
- Practical examples for adding new sector types, configuring sector-specific buffers, and managing asset catalogs
- The verification process using verify_app_sectors.py and troubleshooting common issues

## Project Structure
The sector catalog system is primarily implemented in the Streamlit application and supported by scripts that validate and enrich sector data.

```mermaid
graph TB
UI["Streamlit App<br/>Sector Selection & Visualization"] --> Catalog["SECTOR_CATALOG<br/>Configuration Map"]
Catalog --> Resolver["resolve_filepath()<br/>Path Resolution"]
Resolver --> Loader["load_geojson_with_mtime()<br/>Cached GeoJSON Loader"]
Loader --> Builder["build_sector_dataframe()<br/>Feature Normalization"]
Builder --> Mapper["extract_corridor_paths()<br/>Path Layer Data"]
Builder --> Inspector["Inspector Logic<br/>Type-Specific KPIs & Buffers"]
Validator["verify_app_sectors.py<br/>Pre-flight Validation"] --> Catalog
Enricher["merge_alerts.py / jhimpir_multispectral_audit.py<br/>Data Processing"] --> Alerts["Alert GeoJSON Files"]
Corridors["Corridor GeoJSON Files"] --> Mapper
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

## Core Components
- Sector catalog definition: a mapping from human-readable sector names to dataset paths and a type tag.
- Path resolver: resolves primary or fallback file paths for corridor and alerts.
- Data loader: loads GeoJSON with mtime-based cache invalidation.
- DataFrame builder: normalizes features into a unified schema for visualization and inspection.
- Corridor extractor: converts corridor geometries into PyDeck PathLayer inputs.
- Inspector logic: renders type-specific KPIs, buffers, and recommendations.
- Verification script: validates sector metadata and alert feature integrity.

Key responsibilities:
- Configuration: SECTOR_CATALOG defines available sectors and their types.
- Resolution: resolve_filepath tries multiple candidate paths and returns the first valid one.
- Loading: load_geojson_with_mtime caches GeoJSON keyed by modification time.
- Normalization: build_sector_dataframe standardizes fields like severity, color, coordinates, metrics, coherence, offsets, and sensor flags.
- Visualization: extract_corridor_paths prepares line segments for map rendering; inspector logic adapts to sector type.
- Validation: verify_app_sectors.py asserts file existence, non-empty features, and basic field normalization.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)

## Architecture Overview
The sector catalog drives a pipeline that transforms raw GeoJSON into interactive telemetry views. The flow includes selection, resolution, loading, normalization, filtering, and rendering.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Catalog as "SECTOR_CATALOG"
participant Resolver as "resolve_filepath()"
participant Loader as "load_geojson_with_mtime()"
participant Builder as "build_sector_dataframe()"
participant Mapper as "extract_corridor_paths()"
participant Viz as "PyDeck Layers"
participant Inspector as "Inspector Logic"
User->>App : Select Monitoring Sector
App->>Catalog : Read selected sector metadata
App->>Resolver : Resolve corridor and alerts paths
alt Alerts path resolved
App->>Loader : Load alerts GeoJSON (mtime-keyed)
Loader-->>App : GeoJSON payload
App->>Builder : Normalize features to DataFrame
Builder-->>App : df_alerts
App->>Mapper : Extract corridor paths
Mapper-->>App : Path layer data
App->>Viz : Render map layers
App->>Inspector : Compute type-specific KPIs and buffers
Inspector-->>User : Display telemetry and directives
else Alerts path missing
App-->>User : Error message and stop
end
```

**Diagram sources**
- [app.py:262-271](file://app.py#L262-L271)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:447-459](file://app.py#L447-L459)

## Detailed Component Analysis

### Sector Configuration Schema
The sector catalog maps display names to dataset paths and a type tag:
- Keys: Human-readable sector names
- Values: Objects containing:
  - corridor: Path to corridor GeoJSON
  - alerts: Path to alerts GeoJSON
  - type: Either "utility" or "ipp"

Example entries:
- Utility grid sectors use "type": "utility"
- Wind farm corridor uses "type": "ipp"

This schema enables:
- Dynamic UI population of sector options
- Type-driven parameter tuning (coherence defaults, buffer sizes, KPI labels)
- Consistent validation and processing across sectors

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)

### File Path Resolution Mechanisms
The resolver attempts multiple candidates to locate corridor and alerts files:
- Primary path from catalog
- Basename only
- Under data/ directory
- Fallback renaming for IPP assets (e.g., jhimpir_ipp_asset -> jhimpir_iip_asset)

It returns the first existing, non-empty file path or None if none are found.

```mermaid
flowchart TD
Start(["Resolve filepath"]) --> TryPrimary["Try primary path"]
TryPrimary --> Exists{"Exists and non-empty?"}
Exists --> |Yes| ReturnPrimary["Return primary path"]
Exists --> |No| TryBasename["Try basename only"]
TryBasename --> Exists2{"Exists and non-empty?"}
Exists2 --> |Yes| ReturnBasename["Return basename path"]
Exists2 --> |No| TryDataDir["Try data/basename"]
TryDataDir --> Exists3{"Exists and non-empty?"}
Exists3 --> |Yes| ReturnDataDir["Return data/basename path"]
Exists3 --> |No| TryFallback["Try renamed fallback (IPP)"]
TryFallback --> Exists4{"Exists and non-empty?"}
Exists4 --> |Yes| ReturnFallback["Return fallback path"]
Exists4 --> |No| ReturnNone["Return None"]
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)

### Type-Specific Parameter Tuning
The system tunes parameters based on sector type:
- Coherence default:
  - Utility: 0.72
  - IPP: 0.78
- Buffer envelope:
  - Utility: 60m right-of-way offset
  - IPP: 150m geotechnical envelope
- KPI labels and titles adapt to sector type (e.g., towers vs turbine tracks, structural vs geotechnical inspector)

These tunings appear in:
- DataFrame builder coherence default
- Inspector gauge max_env calculation
- KPI text and headings

**Section sources**
- [app.py:362](file://app.py#L362)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:722](file://app.py#L722)

### Factory Pattern Implementation for Sector-Specific Visualizations and Pipelines
While not implemented as explicit classes, the codebase exhibits a factory-like pattern:
- Input: sector_type ("utility" or "ipp")
- Output: differentiated behavior in:
  - DataFrame normalization (coherence default)
  - KPI rendering (labels, envelopes)
  - Inspector title and buffer sizing
  - Export naming conventions

This pattern centralizes sector-specific logic around a single type discriminator, enabling easy extension for new sector types.

```mermaid
classDiagram
class SectorFactory {
+create_visualization(sector_type)
+create_pipeline(sector_type)
}
class UtilityPipeline {
+coherence_default = 0.72
+buffer_m = 60
+kpi_labels()
}
class IppPipeline {
+coherence_default = 0.78
+buffer_m = 150
+kpi_labels()
}
SectorFactory --> UtilityPipeline : "sector_type == 'utility'"
SectorFactory --> IppPipeline : "sector_type == 'ipp'"
```

**Diagram sources**
- [app.py:362](file://app.py#L362)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:722](file://app.py#L722)

Note: The above diagram conceptualizes the factory pattern present in the code’s conditional branching by sector_type.

**Section sources**
- [app.py:362](file://app.py#L362)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:722](file://app.py#L722)

### Sector Switching Workflow
When a user selects a sector:
1. The app reads the selected sector metadata from SECTOR_CATALOG.
2. It resolves corridor and alerts file paths via resolve_filepath.
3. If alerts path is missing, it shows an error and stops execution.
4. It loads corridor GeoJSON (optional) and builds the alerts DataFrame.
5. If the DataFrame is empty, it shows an error and stops.
6. It applies layer filters (InSAR/Optical) and severity filters.
7. It computes viewport center and zoom based on coordinate spans.
8. It renders map layers and inspector content tailored to sector_type.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Catalog as "SECTOR_CATALOG"
participant Resolver as "resolve_filepath()"
participant Loader as "load_geojson_with_mtime()"
participant Builder as "build_sector_dataframe()"
participant Filters as "Filters"
participant Renderer as "Map & Inspector"
User->>App : Change sector selection
App->>Catalog : Get active sector info
App->>Resolver : Resolve corridor and alerts
alt Alerts missing
App-->>User : Show error and stop
else Alerts present
App->>Loader : Load corridor (if exists)
App->>Builder : Build alerts DataFrame
alt DataFrame empty
App-->>User : Show error and stop
else DataFrame has rows
App->>Filters : Apply layer and severity filters
Filters-->>App : Filtered DataFrame
App->>Renderer : Render map and inspector
Renderer-->>User : Display telemetry and directives
end
end
```

**Diagram sources**
- [app.py:262-271](file://app.py#L262-L271)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-483](file://app.py#L465-L483)

**Section sources**
- [app.py:262-271](file://app.py#L262-L271)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-483](file://app.py#L465-L483)

### Validation Checks, Fallback Paths, and Error Handling
- Missing alerts file:
  - The app displays an error and halts execution.
- Empty alerts dataset:
  - The app displays an error and halts execution.
- Corridor file optional:
  - If missing, map still renders without corridor paths.
- Fallback path resolution:
  - Tries multiple candidates including renamed IPP asset path.
- Severity normalization:
  - Unknown severities default to NOMINAL.
- Sensor detection:
  - Defaults to InSAR presence when neither InSAR nor Optical detected.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:335-362](file://app.py#L335-L362)
- [app.py:447-459](file://app.py#L447-L459)

### Practical Examples

#### Adding a New Sector Type
Steps:
1. Add a new entry to SECTOR_CATALOG with:
   - corridor: path to corridor GeoJSON
   - alerts: path to alerts GeoJSON
   - type: choose "utility" or "ipp", or introduce a new type
2. Implement type-specific logic:
   - Update coherence default in build_sector_dataframe
   - Update buffer envelope in inspector gauge
   - Update KPI labels and inspector titles
   - Update export naming if needed
3. Ensure data files exist and match expected schemas.
4. Run verify_app_sectors.py to validate sector metadata and alert features.

Relevant locations:
- Sector catalog definition
- DataFrame builder coherence default
- Inspector gauge buffer
- KPI rendering blocks
- Export button naming

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:362](file://app.py#L362)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:722](file://app.py#L722)
- [app.py:774](file://app.py#L774)

#### Configuring Sector-Specific Buffers
- Utility grids:
  - Buffer envelope: 60m
  - Used in inspector gauge and KPI subtext
- Wind farms (IPP):
  - Buffer envelope: 150m
  - Used in inspector gauge and KPI subtext

Implementation references:
- Gauge max_env calculation
- KPI subtext mentioning envelope size

**Section sources**
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:722](file://app.py#L722)

#### Managing Asset Catalogs
- Corridor GeoJSON provides vector paths for map visualization.
- Alerts GeoJSON contains point features with properties such as:
  - id, asset_id, hazard_type, severity
  - numeric_val, ndwi_soil_saturation, ndmi_moisture_index
  - coherence, dist_to_centerline_m, corridor_km
  - recommendation, sensor metadata
- The merge_alerts.py script normalizes and validates features during processing.
- The multispectral audit script demonstrates enrichment and synthetic generation for wind corridors.

**Section sources**
- [merge_alerts.py:5-23](file://scripts/merge_alerts.py#L5-L23)
- [jhimpir_multispectral_audit.py:162-191](file://scripts/jhimpir_multispectral_audit.py#L162-L191)
- [alerts_jhimpir_multispectral.geojson:1813-1856](file://data/alerts_jhimpir_multispectral.geojson#L1813-L1856)

### Verification Process Using verify_app_sectors.py
The verification script:
- Iterates over its own SECTOR_CATALOG entries
- Asserts corridor and alerts files exist
- Loads alerts GeoJSON and ensures at least one feature
- Normalizes fields similar to the app (coordinates, severity, colors, numeric values)
- Prints summary statistics per sector

Usage:
- Run the script to pre-validate sector configurations before launching the app.
- Fix any missing files or malformed features reported by assertions.

**Section sources**
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)

## Dependency Analysis
The sector catalog system depends on:
- Streamlit for UI and state management
- PyDeck for map rendering
- Pandas for DataFrame operations
- JSON and OS modules for file handling
- Matplotlib for PDF advisory generation

Inter-module relationships:
- app.py orchestrates sector selection, data loading, normalization, and visualization
- verify_app_sectors.py mirrors validation logic for pre-flight checks
- merge_alerts.py and jhimpir_multispectral_audit.py provide data processing utilities and synthetic generation

```mermaid
graph LR
App["app.py"] --> Streamlit["Streamlit"]
App --> PyDeck["PyDeck"]
App --> Pandas["Pandas"]
App --> Matplotlib["Matplotlib"]
Verify["verify_app_sectors.py"] --> Pandas
Merge["merge_alerts.py"] --> JSON["JSON"]
Audit["jhimpir_multispectral_audit.py"] --> NumPy["NumPy"]
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [verify_app_sectors.py:1-3](file://scripts/verify_app_sectors.py#L1-L3)
- [merge_alerts.py:1-3](file://scripts/merge_alerts.py#L1-L3)
- [jhimpir_multispectral_audit.py:1-20](file://scripts/jhimpir_multispectral_audit.py#L1-L20)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [verify_app_sectors.py:1-3](file://scripts/verify_app_sectors.py#L1-L3)
- [merge_alerts.py:1-3](file://scripts/merge_alerts.py#L1-L3)
- [jhimpir_multispectral_audit.py:1-20](file://scripts/jhimpir_multispectral_audit.py#L1-L20)

## Performance Considerations
- Caching: GeoJSON loading uses mtime-keyed caching to avoid stale reads and reduce I/O overhead.
- Filtering: Early application of layer and severity masks reduces dataset size for rendering.
- Viewport computation: Zoom level adapts to coordinate span to balance detail and performance.
- Rendering: PyDeck layers are conditionally added only when data exists.

Recommendations:
- Keep GeoJSON files compact and well-indexed where possible.
- Avoid excessive feature counts in alerts for large sectors.
- Use appropriate severity filters to limit rendered points.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing alerts file:
  - Symptom: App shows error about missing dataset file and stops.
  - Action: Ensure alerts GeoJSON exists at the configured path or adjust SECTOR_CATALOG.
- Empty alerts dataset:
  - Symptom: App shows error about zero alert features.
  - Action: Verify alerts GeoJSON contains at least one feature with valid geometry and properties.
- Incorrect sector type:
  - Symptom: Wrong buffer envelope or KPI labels.
  - Action: Confirm sector_type in SECTOR_CATALOG matches intended asset class.
- Fallback path not taken:
  - Symptom: APP cannot find renamed IPP asset path.
  - Action: Ensure fallback filename exists or correct the rename mapping in resolve_filepath.
- Verification failures:
  - Symptom: verify_app_sectors.py raises assertion errors.
  - Action: Fix missing files, ensure features array is non-empty, and normalize required fields.

Operational checks:
- Run verify_app_sectors.py before launching the app to catch configuration issues early.
- Validate GeoJSON structure and properties using merge_alerts.py normalization rules.

**Section sources**
- [app.py:447-459](file://app.py#L447-L459)
- [verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)
- [merge_alerts.py:5-23](file://scripts/merge_alerts.py#L5-L23)

## Conclusion
The dynamic sector catalog system provides a robust, extensible framework for monitoring diverse infrastructure assets. By centralizing sector configuration, implementing resilient file path resolution, and applying type-specific parameter tuning, the system supports both utility grids and wind farm corridors with clear validation and error handling. The factory-like pattern around sector_type enables straightforward expansion to new asset classes. Using verify_app_sectors.py and following the documented workflows ensures reliable operation and easier maintenance of the sector catalog and associated data pipelines.

[No sources needed since this section summarizes without analyzing specific files]