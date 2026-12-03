# Data Management and Storage

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [process_optical.py](file://scripts/process_optical.py)
- [corridor.geojson](file://data/corridor.geojson)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [jhimpir_ipp_asset.geojson](file://data/jhimpir_ipp_asset.geojson)
- [alerts.geojson](file://data/alerts.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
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
10. [Appendices](#appendices)

## Introduction
This document describes the data management and storage model for the geospatial monitoring system. It focuses on entity relationships between corridor geometries, alert features, and station telemetry records; defines GeoJSON field schemas including coordinate systems and validation rules; explains business logic for severity classification; documents data access patterns with MTIME-keyed caching; outlines performance considerations for large datasets; and provides guidance on lifecycle management, file organization, versioning, migration paths, compatibility across sensor types, security, access control, and backup strategies.

## Project Structure
The repository organizes geospatial inputs under a single data directory and uses Python scripts to normalize, merge, and standardize multi-sensor alerts into a unified schema consumed by the Streamlit application.

```mermaid
graph TB
subgraph "Data Layer"
C1["corridor.geojson"]
C2["corridor_jamshoro.geojson"]
C3["corridor_dhabeji.geojson"]
A1["alerts.geojson"]
A2["alerts_jamshoro.geojson"]
A3["alerts_jhimpir.geojson"]
O1["optical_alerts.geojson"]
R1["radar_alerts.geojson"]
J1["jhimpir_ipp_asset.geojson"]
end
subgraph "Processing Scripts"
S1["scripts/merge_alerts.py"]
S2["scripts/process_optical.py"]
S3["standardize_alerts.py"]
end
subgraph "Application"
APP["app.py"]
end
R1 --> S1
O1 --> S1
S1 --> A1
C1 --> S2
S2 --> O1
A3 --> S3
S3 --> A3
APP --> C2
APP --> C3
APP --> J1
APP --> A2
APP --> A3
APP --> A1
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Core Components
- Corridor entities: LineString or MultiLineString geometries representing transmission corridors or wind farm asset routes, with metadata such as operator, voltage, buffers, and CRS information.
- Alert features: Point features representing station-level telemetry anomalies (subsidence, vegetation intrusion), each carrying numeric metrics, coherence, buffer zone, and recommendation text.
- Station telemetry records: Normalized rows derived from alert features, enriched with computed fields for visualization and inspector views.

Key responsibilities:
- Ingestion and normalization of multi-sensor alerts into a common schema.
- Severity classification and color assignment.
- Sensor layer filtering and sector selection.
- MTIME-based cache invalidation for GeoJSON reads.

**Section sources**
- [app.py:318-388](file://app.py#L318-L388)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [standardize_alerts.py:23-84](file://standardize_alerts.py#L23-L84)

## Architecture Overview
The data pipeline ingests raw GeoJSON files, normalizes them into a unified schema, and serves them to the UI via cached DataFrame objects keyed by file modification time.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "app.py"
participant Cache as "st.cache_data"
participant FS as "Filesystem"
participant DF as "DataFrame"
User->>App : Select sector / filters
App->>FS : Resolve corridor/alert paths
App->>Cache : load_geojson_with_mtime(filepath, mtime)
Cache-->>App : GeoJSON payload
App->>DF : build_sector_dataframe(alerts, mtime, type)
DF-->>App : Normalized telemetry table
App->>User : Render map + inspector
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)

## Detailed Component Analysis

### Corridor Geometry Schema
Corridor files define LineString/MultiLineString geometries with properties describing infrastructure context and spatial buffers.

- Geometry:
  - type: "LineString" or "MultiLineString"
  - coordinates: array of [longitude, latitude] pairs; some files include an elevation component which is ignored by the app’s path extraction.
- Properties:
  - id: string identifier for the corridor
  - name: human-readable corridor name
  - operator: utility/operator name
  - voltage_kv: integer or string representation of voltage class
  - crs_epsg: EPSG code for geographic coordinates (e.g., 4326)
  - projected_utm_epsg: EPSG code for projected UTM zone
  - length_km, length_m: total length
  - vertex_count, span_count, mean_span_m, max_span_m, min_span_m: geometric statistics
  - row_inner_buffer_m, geotech_outer_buffer_m: right-of-way and geotechnical envelope radii
  - bbox_center_lat/lon, centroid_lat/lon: bounding box and centroid

Validation rules:
- Coordinates must be valid longitude/latitude pairs within WGS84 bounds.
- Buffer distances are non-negative meters.
- CRS codes should correspond to known EPSG entries.

Business logic:
- The app extracts 2D paths for rendering PathLayer; any third dimension is dropped.
- Sector-specific corridors are selected via the SECTOR_CATALOG mapping.

**Section sources**
- [corridor.geojson:1-232](file://data/corridor.geojson#L1-L232)
- [corridor_jamshoro.geojson:1-232](file://data/corridor_jamshoro.geojson#L1-L232)
- [corridor_dhabeji.geojson:1-509](file://data/corridor_dhabeji.geojson#L1-L509)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:237-253](file://app.py#L237-L253)

### Alert Feature Schema
Alert features represent station-level telemetry anomalies with standardized properties.

- Geometry:
  - type: "Point"
  - coordinates: [longitude, latitude]
- Properties:
  - id: unique feature identifier
  - hazard_type: descriptive category (e.g., subsidence, vegetation intrusion)
  - severity: one of CRITICAL, WARNING, NOMINAL
  - metric: human-readable summary string
  - numeric_val: primary numeric measurement (e.g., mm/yr LOS or NDVI)
  - delta_12d_mm: short-term change over 12 days
  - aps_delay_removed_mm: atmospheric phase screen correction value
  - vertical_rate_mm_yr: annual vertical rate
  - coherence: signal quality measure
  - dist_to_centerline_m: distance from corridor centerline
  - buffer_zone: classification of proximity zone
  - asset_id: asset nomenclature
  - sensor: source sensor description
  - date_detected: detection timestamp
  - baseline_days: temporal baseline window
  - recommendation: maintenance directive text
  - trend_type: trend modeling description
  - trend_dates: list of labels for time series
  - trend_values: list of values aligned with trend_dates
  - legacy_id: optional backward-compatibility reference
  - corridor_km: stationing along corridor
  - corridor_sector: sector name
  - ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover: optical indices where applicable
  - color_hex, color_rgb: display colors (optional)

Validation rules:
- severity must be normalized to uppercase and constrained to allowed set; unknown values default to NOMINAL in the app.
- numeric_val and coherence must be numeric; defaults applied if missing.
- dist_to_centerline_m must be numeric; defaults used when absent.
- trend_dates and trend_values must be lists of equal length when present.

Business logic:
- Color assignment based on severity if not provided.
- Sensor layer flags (has_insar, has_optical) inferred from sensor strings.
- Default coherence and corridor_km fallbacks depend on sector type.

**Section sources**
- [alerts.geojson:1-627](file://data/alerts.geojson#L1-L627)
- [alerts_jamshoro.geojson:1-669](file://data/alerts_jamshoro.geojson#L1-L669)
- [alerts_jhimpir.geojson:1-800](file://data/alerts_jhimpir.geojson#L1-L800)
- [optical_alerts.geojson:1-87](file://data/optical_alerts.geojson#L1-L87)
- [radar_alerts.geojson:1-545](file://data/radar_alerts.geojson#L1-L545)
- [app.py:325-388](file://app.py#L325-L388)

### Station Telemetry Records
Station telemetry records are normalized rows created from alert features for efficient UI rendering and inspection.

Derived fields:
- id, asset_id, hazard_type, severity, metric, recommendation
- lon, lat extracted from geometry coordinates
- corridor_km, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, dist_to_centerline_m
- has_insar, has_optical boolean flags
- color_rgb, color_hex for visualization

Normalization behavior:
- Missing severity defaults to NOMINAL.
- Missing color fields compute RGB/hex based on severity.
- Sensor flags derived from sensor string content.
- Defaults for coherence and corridor_km vary by sector type.

Complexity:
- Linear scan over features; per-feature constant-time operations.

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)

### Data Access Patterns and MTIME-Keyed Caching
Access pattern:
- File resolution supports multiple candidate paths and fallbacks.
- GeoJSON loading is wrapped in a cache function keyed by filepath and mtime to avoid stale reads.
- DataFrame building is also cached with mtime key to prevent recomputation when underlying files do not change.

Caching strategy:
- Key includes both file path and modification time.
- If mtime changes, cache entry is invalidated and reloaded.

Error handling:
- Missing dataset files trigger user-facing errors and stop execution.
- Empty datasets result in error messages and early exit.

**Section sources**
- [app.py:304-323](file://app.py#L304-L323)
- [app.py:318-323](file://app.py#L318-L323)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:447-463](file://app.py#L447-L463)

### Data Lifecycle Management and File Organization
Lifecycle stages:
- Raw ingestion: sensor-specific outputs (radar_alerts.geojson, optical_alerts.geojson).
- Standardization: script-driven enrichment and severity assignment (standardize_alerts.py).
- Consolidation: merging multi-sensor feeds into a unified alerts.geojson (merge_alerts.py).
- Consumption: app.py loads sector-specific files and builds normalized tables.

Organization conventions:
- All geospatial inputs reside under data/.
- Per-sector variants exist for corridors and alerts.
- Processing scripts live under scripts/.

Version control practices:
- Treat GeoJSON files as versioned artifacts; commit updates alongside processing scripts.
- Use meaningful commit messages referencing dataset revisions and schema changes.

Migration paths:
- When adding new fields, ensure backward compatibility by providing defaults in normalization functions.
- Maintain legacy_id mappings where necessary to preserve historical references.

Compatibility handling:
- Sensor strings determine layer visibility; ensure consistent naming across producers.
- Normalize severity and hazard_type to canonical sets during consolidation.

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [app.py:237-253](file://app.py#L237-L253)

### Security, Access Control, and Backup Strategies
Security considerations:
- GeoJSON files may contain sensitive location data; restrict filesystem permissions.
- Avoid committing secrets or credentials; use environment variables for Earth Engine project IDs.

Access control mechanisms:
- Enforce read-only access to data/ for consumers; write access only for processing pipelines.
- Validate inputs before ingestion to prevent malformed payloads.

Backup strategies:
- Periodically snapshot data/ and scripts/ to versioned archives.
- Maintain offsite backups for critical infrastructure monitoring datasets.
- Include checksums or manifests to verify integrity after restore.

[No sources needed since this section provides general guidance]

## Dependency Analysis
Inter-file dependencies:
- merge_alerts.py depends on radar_alerts.geojson and optical_alerts.geojson to produce alerts.geojson.
- process_optical.py depends on corridor.geojson to generate optical_alerts.geojson.
- standardize_alerts.py transforms alerts_jhimpir_multispectral.geojson into alerts_jhimpir.geojson.
- app.py consumes sector-specific corridors and alerts, and optionally merged alerts.

```mermaid
graph LR
R["radar_alerts.geojson"] --> M["scripts/merge_alerts.py"]
O["optical_alerts.geojson"] --> M
M --> A["alerts.geojson"]
C["corridor.geojson"] --> P["scripts/process_optical.py"]
P --> O
J["alerts_jhimpir_multispectral.geojson"] --> S["standardize_alerts.py"]
S --> AJ["alerts_jhimpir.geojson"]
APP["app.py"] --> C2["corridor_jamshoro.geojson"]
APP --> C3["corridor_dhabeji.geojson"]
APP --> JH["jhimpir_ipp_asset.geojson"]
APP --> AJA["alerts_jamshoro.geojson"]
APP --> AJH["alerts_jhimpir.geojson"]
APP --> A
```

**Diagram sources**
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

## Performance Considerations
- Large GeoJSON files increase parsing and DataFrame construction costs; prefer pre-normalized, filtered datasets for active sectors.
- MTIME-keyed caching avoids redundant I/O and JSON parsing when files are unchanged.
- Sensor layer filtering reduces rendered points; keep filter selections minimal for responsiveness.
- Coherence and numeric metrics are used for KPIs; avoid unnecessary recomputation by relying on cached DataFrames.
- For very large datasets, consider partitioning by sector and streaming or chunked processing in scripts.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues:
- Missing dataset files: The app checks for resolved paths and stops with an error if alerts are absent.
- Empty datasets: An empty alerts file results in an error message indicating zero features.
- Invalid severity: Unknown severity values are normalized to NOMINAL; ensure producer scripts emit canonical values.
- Sensor layer mismatch: Ensure sensor strings contain expected tokens for correct layer flags.

Resolution steps:
- Verify that required files exist under data/ and are non-empty.
- Re-run processing scripts to regenerate normalized outputs.
- Inspect GeoJSON structure to confirm required fields are present.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:325-388](file://app.py#L325-L388)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

## Conclusion
The system models corridor geometries, alert features, and station telemetry records using standardized GeoJSON schemas. Normalization and consolidation scripts ensure consistency across sensors, while MTIME-keyed caching improves performance and correctness. Clear file organization, versioning practices, and migration strategies support long-term maintainability. Security and backup recommendations protect critical infrastructure monitoring data.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Field Definitions Summary
- Corridor properties: id, name, operator, voltage_kv, crs_epsg, projected_utm_epsg, length_km, length_m, vertex_count, span_count, mean_span_m, max_span_m, min_span_m, row_inner_buffer_m, geotech_outer_buffer_m, bbox_center_lat/lon, centroid_lat/lon.
- Alert properties: id, hazard_type, severity, metric, numeric_val, delta_12d_mm, aps_delay_removed_mm, vertical_rate_mm_yr, coherence, dist_to_centerline_m, buffer_zone, asset_id, sensor, date_detected, baseline_days, recommendation, trend_type, trend_dates, trend_values, legacy_id, corridor_km, corridor_sector, ndwi_soil_saturation, ndmi_moisture_index, ndvi_surface_cover, color_hex, color_rgb.

**Section sources**
- [corridor.geojson:208-229](file://data/corridor.geojson#L208-L229)
- [alerts.geojson:13-47](file://data/alerts.geojson#L13-L47)
- [alerts_jamshoro.geojson:13-50](file://data/alerts_jamshoro.geojson#L13-L50)
- [alerts_jhimpir.geojson:13-35](file://data/alerts_jhimpir.geojson#L13-L35)
- [optical_alerts.geojson:13-43](file://data/optical_alerts.geojson#L13-L43)
- [radar_alerts.geojson:13-47](file://data/radar_alerts.geojson#L13-L47)

### Severity Classification Rules
- Allowed values: CRITICAL, WARNING, NOMINAL.
- Unknown values default to NOMINAL in the app.
- Color assignment: red for CRITICAL, amber for WARNING, green for NOMINAL when color fields are missing.

**Section sources**
- [app.py:335-351](file://app.py#L335-L351)

### Coordinate Systems and Validation
- Geographic coordinates in WGS84 (EPSG:4326) for most files; some corridor files include elevation components which are ignored during path extraction.
- Validation ensures numeric fields are present and coerced to floats; defaults applied when missing.

**Section sources**
- [corridor.geojson:19-206](file://data/corridor.geojson#L19-L206)
- [corridor_dhabeji.geojson:6-479](file://data/corridor_dhabeji.geojson#L6-L479)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:325-388](file://app.py#L325-L388)