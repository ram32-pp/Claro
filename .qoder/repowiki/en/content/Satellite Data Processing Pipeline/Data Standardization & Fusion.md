# Data Standardization & Fusion

<cite>
**Referenced Files in This Document**
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [app.py](file://app.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [scripts/verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [data/alerts.geojson](file://data/alerts.geojson)
- [data/radar_alerts.geojson](file://data/radar_alerts.geojson)
- [data/optical_alerts.geojson](file://data/optical_alerts.geojson)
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
This document explains the data standardization and fusion pipeline that consolidates multi-spectral alerts from radar (InSAR) and optical (Sentinel-2 MSI) processing engines into unified GeoJSON schemas. It covers:
- Alert standardization: transforming sensor-specific outputs into consistent property structures with standardized severity, recommendations, and metrics.
- Schema consolidation: handling different sources, field mappings, type conversions, and fault tolerance.
- Cross-sensor validation: ensuring integrity and consistency across multiple satellite sensors.
- Examples: merging radar subgrade subsidence alerts and optical vegetation intrusion alerts into a unified dataset.
- Feature validation rules, normalization algorithms, and quality assurance checks.
- Integration with the main application’s sector management system and interactive dashboard.
- Handling common format issues, missing values, and performance considerations for large datasets.

## Project Structure
The pipeline is organized around modular scripts that process each sensor source, normalize features, merge them into a unified schema, and feed the main Streamlit application for visualization and inspection.

```mermaid
graph TB
subgraph "Data Sources"
R["Radar Alerts<br/>data/radar_alerts.geojson"]
O["Optical Alerts<br/>data/optical_alerts.geojson"]
end
subgraph "Processing Scripts"
PR["process_radar.py"]
PO["process_optical.py"]
SA["standardize_alerts.py"]
MA["merge_alerts.py"]
end
subgraph "Unified Outputs"
U["Unified Alerts<br/>data/alerts.geojson"]
JH["Jhimpir Multispectral<br/>data/alerts_jhimpir_multispectral.geojson"]
end
subgraph "Application"
APP["Streamlit App<br/>app.py"]
end
R --> PR
O --> PO
PR --> MA
PO --> MA
SA --> JH
MA --> U
U --> APP
JH --> APP
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:237-253](file://app.py#L237-L253)

## Core Components
- Radar alert processor: extracts InSAR displacement, applies atmospheric phase screen removal, computes LOS and vertical rates, filters persistent scatterers, and emits standardized radar alerts.
- Optical alert processor: uses Sentinel-2 L2A imagery to detect persistent woody canopy within Right-of-Way buffers, classifies severity, and emits standardized optical alerts.
- Standardization script: transforms multispectral audit outputs into a unified schema with hazard types, severity, color codes, metrics, and recommendations.
- Merge consolidator: validates and normalizes features from both sensors, fills defaults, generates trend series, sorts by severity and magnitude, and writes a unified GeoJSON.
- Application integration: loads sector catalogs, builds normalized DataFrames, filters layers and severities, renders interactive maps and inspector panels, and exports CSV/PDF advisories.

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:304-388](file://app.py#L304-L388)

## Architecture Overview
The pipeline follows a clear flow: sensor-specific processors generate normalized alerts; a consolidator merges and validates them; the application consumes unified datasets per sector.

```mermaid
sequenceDiagram
participant Radar as "Radar Processor"
participant Optical as "Optical Processor"
participant Merge as "Merge Consolidator"
participant App as "Streamlit App"
Radar->>Radar : "Load corridor + rasters"
Radar->>Radar : "Remove APS ramp"
Radar->>Radar : "Compute LOS/vertical rates"
Radar->>Radar : "Filter persistent scatterers"
Radar-->>Merge : "Emit radar alerts (GeoJSON)"
Optical->>Optical : "Initialize Earth Engine"
Optical->>Optical : "Query S2 L2A composites"
Optical->>Optical : "Dual-season NDVI filter"
Optical-->>Merge : "Emit optical alerts (GeoJSON)"
Merge->>Merge : "Validate & normalize features"
Merge->>Merge : "Fill defaults & trends"
Merge->>Merge : "Sort CRITICAL first by magnitude"
Merge-->>App : "Write unified alerts.geojson"
App->>App : "Resolve sector catalog"
App->>App : "Build DataFrame & filters"
App-->>App : "Render map + inspector"
```

**Diagram sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)
- [app.py:304-388](file://app.py#L304-L388)

## Detailed Component Analysis

### Radar Alert Processing (Subgrade Subsidence)
The radar engine performs InSAR-based geotechnical analysis:
- Atmospheric Phase Screen removal using planar fitting on high-coherence pixels.
- Conversion from Line-of-Sight to vertical displacement using incidence angle correction.
- Persistent scatterer filtering based on coherence thresholds and annual LOS rate.
- Emission of standardized alerts with hazard classification, severity, buffer zones, and recommendations.

```mermaid
flowchart TD
Start(["Start"]) --> LoadCorridor["Load corridor GeoJSON"]
LoadCorridor --> MaskRaster["Mask displacement & coherence rasters"]
MaskRaster --> RemoveAPS["Remove APS planar ramp"]
RemoveAPS --> ComputeRates["Compute LOS & vertical rates"]
ComputeRates --> FilterPS["Filter persistent scatterers"]
FilterPS --> BuildAlerts["Build standardized alerts"]
BuildAlerts --> Export["Export radar_alerts.geojson"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Optical Alert Processing (Vegetation Encroachment)
The optical engine detects persistent woody canopy within statutory Right-of-Way buffers:
- Initializes Google Earth Engine and queries Sentinel-2 L2A Harmonized collections.
- Constructs dual-season NDVI composites (pre-monsoon and post-monsoon).
- Applies phenological persistence conditions to isolate deep-rooted vegetation.
- Vectorizes clusters and formats alerts with severity, metric, and recommendation fields.

```mermaid
flowchart TD
Start(["Start"]) --> InitEE["Initialize Earth Engine"]
InitEE --> BufferRoW["Buffer corridor 30m RoW"]
BufferRoW --> QueryS2["Query S2 L2A composites"]
QueryS2 --> ComputeNDVI["Compute NDVI dry/wet"]
ComputeNDVI --> PersistFilter["Apply persistence thresholds"]
PersistFilter --> Vectorize["Vectorize clusters"]
Vectorize --> FormatAlerts["Format alerts with severity & recommendation"]
FormatAlerts --> Export["Export optical_alerts.geojson"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Standardization Script (Multispectral Audit)
The standardization script transforms multispectral audit outputs into a unified schema:
- Reads multispectral GeoJSON and iterates over features.
- Assigns asset IDs, hazard types, severity levels, color codes, metrics, and recommendations.
- Injects critical indices for live pitching scenarios.
- Writes standardized output with consistent properties.

```mermaid
flowchart TD
Start(["Start"]) --> ReadInput["Read multispectral GeoJSON"]
ReadInput --> IterateFeatures["Iterate features"]
IterateFeatures --> Classify["Classify severity & hazard"]
Classify --> BuildProps["Build standardized properties"]
BuildProps --> AppendFeature["Append to standardized list"]
AppendFeature --> WriteOutput["Write standardized GeoJSON"]
WriteOutput --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:14-92](file://standardize_alerts.py#L14-L92)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Merge Consolidator (Schema Consolidation)
The merge consolidator ensures cross-sensor compatibility:
- Validates and normalizes feature properties, coordinates, and types.
- Fills default values for missing fields (severity, id, hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, recommendation).
- Generates trend_dates and trend_values when absent.
- Sorts features by severity (CRITICAL first) and absolute magnitude.
- Rewrites unified IDs and exports consolidated GeoJSON.

```mermaid
flowchart TD
Start(["Start"]) --> LoadSAR["Load radar_alerts.geojson"]
LoadSAR --> NormalizeSAR["Normalize SAR features"]
NormalizeSAR --> LoadOPT["Load optical_alerts.geojson"]
LoadOPT --> NormalizeOPT["Normalize OPT features"]
NormalizeOPT --> Combine["Combine all features"]
Combine --> Sort["Sort by severity & magnitude"]
Sort --> ReassignIDs["Reassign unified IDs"]
ReassignIDs --> Export["Export unified alerts.geojson"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

### Application Integration (Sector Management & Dashboard)
The Streamlit app integrates standardized alerts into an interactive dashboard:
- Sector catalog maps sectors to corridor and alerts files.
- Resolves file paths with fallback logic.
- Builds normalized DataFrames from GeoJSON, inferring sensor types and colors.
- Filters by layer (InSAR/Optical) and severity.
- Renders PyDeck map layers and inspector panels with KPIs, sparklines, and directives.
- Exports CSV work orders and PDF executive advisories.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Catalog as "Sector Catalog"
participant Loader as "GeoJSON Loader"
participant Viz as "PyDeck Map"
User->>App : "Select sector"
App->>Catalog : "Resolve corridor & alerts"
Catalog-->>App : "Paths & metadata"
App->>Loader : "Load & normalize GeoJSON"
Loader-->>App : "DataFrame"
App->>Viz : "Render layers & tooltips"
Viz-->>User : "Interactive map"
App->>App : "Inspector panel & exports"
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:568-638](file://app.py#L568-L638)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:568-638](file://app.py#L568-L638)

## Dependency Analysis
Key dependencies and relationships:
- Radar and optical processors produce standardized GeoJSON outputs consumed by the merge consolidator.
- The merge consolidator depends on both sensor feeds and enforces schema consistency.
- The application depends on unified alerts and sector catalogs for visualization and export.
- Validation scripts ensure sector assets and alerts exist and are non-empty.

```mermaid
graph TB
PR["process_radar.py"] --> MA["merge_alerts.py"]
PO["process_optical.py"] --> MA
MA --> U["alerts.geojson"]
SA["standardize_alerts.py"] --> JH["alerts_jhimpir_multispectral.geojson"]
U --> APP["app.py"]
JH --> APP
VA["verify_app_sectors.py"] --> APP
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Performance Considerations
- Large raster operations: Radar processing masks and processes large tifs; consider chunking or region-of-interest processing for very large areas.
- Earth Engine queries: Optical processing relies on server-side compositing; limit date windows and cloud filters to reduce payload size.
- Sorting and reassignment: Merge consolidator sorts all features; for large datasets, consider streaming or batched writes.
- Application caching: Streamlit caches GeoJSON reads keyed by mtime; ensure file updates trigger cache invalidation.
- Memory usage: Building DataFrames from large GeoJSON can be memory-intensive; consider lazy loading or sampling for initial exploration.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing sensor feeds: Merge consolidator logs warnings if radar or optical files are not found; ensure inputs exist before running.
- Invalid severity values: Normalization clamps severity to CRITICAL/WARNING; verify upstream classification logic.
- Missing geometry or coordinates: Default coordinates are applied; validate input geometries.
- Missing trend series: Defaults are generated; ensure downstream visualizations handle lists.
- Application errors: If alerts file is missing or empty, the app stops with an error; run processing scripts first.

**Section sources**
- [scripts/merge_alerts.py:43-61](file://scripts/merge_alerts.py#L43-L61)
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:447-463](file://app.py#L447-L463)

## Conclusion
The data standardization and fusion pipeline successfully consolidates multi-spectral alerts from radar and optical sensors into a unified GeoJSON schema. It enforces consistent property structures, handles missing values, and provides robust validation and sorting. The integrated Streamlit application enables interactive visualization, sector management, and export capabilities, supporting operational decision-making for infrastructure resilience monitoring.

[No sources needed since this section summarizes without analyzing specific files]