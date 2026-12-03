# Dynamic Sector Management System

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [standardize_alerts.py](file://standardize_alerts.py)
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
10. [Appendices](#appendices)

## Introduction
This document explains the dynamic sector management system that enables seamless switching between different infrastructure monitoring types, including utility grids and wind farms. It covers:
- The SECTOR_CATALOG configuration structure for defining sectors and their data sources
- Sector-specific parameter tuning such as buffer zone calculations (60m for utility vs 150m for wind farms), alert threshold customization, and visualization adaptation
- Asset catalog management, corridor geometry processing, and type-specific metadata handling
- Practical examples for adding new monitoring sectors, configuring custom buffer zones, and implementing sector-specific alert classification rules
- Session state management for maintaining user context during sector transitions
- Caching mechanisms that optimize performance across different data sources

## Project Structure
The application is a Streamlit-based interactive dashboard with:
- A main entry point app.py that defines sector catalogs, data ingestion, visualization, and inspector logic
- Scripts for validation and data standardization to ensure consistent input formats
- Data assets under data/ containing GeoJSON corridors and alerts for multiple sectors

```mermaid
graph TB
App["app.py<br/>Sector Catalog, UI, Visualization"] --> Sectors["SECTOR_CATALOG<br/>Utility & Wind Farm Sectors"]
App --> Ingestion["Data Ingestion<br/>GeoJSON Loaders & Cache"]
App --> Inspector["Inspector & KPIs<br/>Buffer Zones & Metrics"]
Validator["scripts/verify_app_sectors.py<br/>Sector Validation"] --> Sectors
Standardizer["standardize_alerts.py<br/>Alert Standardization"] --> Data["data/*.geojson<br/>Corridors & Alerts"]
Audit["scripts/jhimpir_multispectral_audit.py<br/>Corridor Synthesis"] --> Data
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:162-191](file://scripts/jhimpir_multispectral_audit.py#L162-L191)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

## Core Components
- SECTOR_CATALOG: Central registry mapping human-readable sector names to corridor/alert file paths and a type tag used for sector-specific behavior.
- Data Ingestion Pipeline: Resolves file paths, loads GeoJSON with mtime-keyed caching, normalizes features into a DataFrame, and prepares map-ready layers.
- Corridor Geometry Processing: Extracts LineString/MultiLineString coordinates for PyDeck PathLayer rendering.
- Inspector and KPI Rendering: Adapts labels, metrics, and buffer zone envelopes based on sector type; provides station selection, sparkline plots, and export actions.
- Session State Management: Maintains per-sector selected station context across reruns and sector switches.
- Alert Standardization: Produces consistent alert records with severity, hazard classification, color coding, and recommendations.

Key responsibilities and behaviors are implemented primarily in app.py, with supporting scripts ensuring data integrity and consistency.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:560-681](file://app.py#L560-L681)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Architecture Overview
The system follows a modular pipeline:
- Configuration: SECTOR_CATALOG defines available sectors and their data sources.
- Selection: User selects a sector from the sidebar; the active sector info is resolved.
- Ingestion: File paths are resolved and loaded with mtime-aware caching; alerts are normalized into a DataFrame.
- Filtering: Sensor layer toggles and severity filters reduce the dataset for display.
- Visualization: PyDeck renders corridor paths and telemetry scatter points; KPIs adapt to sector type.
- Inspector: Station selection drives detailed telemetry view, buffer zone gauge, sparkline plot, and export actions.
- State: Per-sector station selection is persisted in session state to maintain continuity.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit UI"
participant Catalog as "SECTOR_CATALOG"
participant Loader as "GeoJSON Loader + Cache"
participant Normalizer as "DataFrame Builder"
participant Map as "PyDeck Renderer"
participant Inspector as "Inspector Panel"
User->>UI : Select Monitoring Sector
UI->>Catalog : Resolve active sector info
UI->>Loader : Load corridor & alerts (mtime-keyed)
Loader-->>UI : GeoJSON payloads
UI->>Normalizer : Normalize alerts to DataFrame
Normalizer-->>UI : DataFrame with standardized fields
UI->>Map : Render corridor paths + telemetry scatter
UI->>Inspector : Populate station picker + metrics
User->>Inspector : Select station
Inspector-->>UI : Persist selected station in session state
```

**Diagram sources**
- [app.py:237-271](file://app.py#L237-L271)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:560-681](file://app.py#L560-L681)

## Detailed Component Analysis

### SECTOR_CATALOG Configuration Structure
- Purpose: Defines available monitoring sectors and maps them to corridor/alert GeoJSON files and a type tag.
- Supported Types:
  - Utility grid sectors tagged as "utility"
  - Wind farm sectors tagged as "ipp"
- Fields per sector:
  - corridor: path to corridor GeoJSON
  - alerts: path to alerts GeoJSON
  - type: sector category influencing default parameters and visualization

Example entries include utility grid lines and a wind farm corridor. The type field drives downstream behavior such as buffer zone defaults and KPI labeling.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)

### Buffer Zone Calculations and Sector-Specific Parameter Tuning
- Buffer Envelope:
  - Utility sectors use a 60m geotechnical envelope around the centerline.
  - Wind farm sectors use a 150m geotechnical envelope around turbine access tracks or foundation pads.
- Coherence Defaults:
  - Utility sectors default coherence value differs from wind farm sectors, reflecting sensor characteristics and expected signal quality.
- KPI Adaptation:
  - Utility sectors emphasize tower monitoring, subsidence scatterers, and grid risk posture.
  - Wind farm sectors emphasize turbine track span, foundation breaches, peak NDWI moisture, and plant risk posture.
- Right-of-Way Offset Gauge:
  - Uses the sector-specific max envelope to normalize offset percentage for visual gauges.

These behaviors are applied when building the DataFrame and rendering KPIs and inspector panels.

**Section sources**
- [app.py:362-388](file://app.py#L362-L388)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:720-732](file://app.py#L720-L732)

### Alert Threshold Customization and Classification Rules
- Severity Normalization:
  - Alerts are normalized to CRITICAL, WARNING, or NOMINAL; invalid values default to NOMINAL.
- Color Mapping:
  - Each severity maps to a specific RGB/hex color for consistent visualization.
- Hazard Classification and Recommendations:
  - Default hazard types and recommendations are assigned if missing; these can be overridden by standardized alert datasets.
- Sensor Detection:
  - Features are tagged for InSAR and Optical presence based on sensor strings; fallback logic ensures at least one sensor is assumed if none detected.

Standardized alert generation includes explicit severity assignment, hazard classification, and recommendation text tailored to wind farm scenarios.

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)

### Asset Catalog Management and Type-Specific Metadata Handling
- Asset Identification:
  - Each alert feature receives an id and asset_id; defaults are generated if not present.
- Metadata Fields:
  - Includes numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, dist_to_centerline_m, corridor_km, metric, and recommendation.
- Type-Specific Defaults:
  - Coherence defaults vary by sector type.
  - Sensor detection and fallback logic ensure robustness across heterogeneous datasets.

The normalization function builds a comprehensive DataFrame suitable for both map rendering and inspector analysis.

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)

### Corridor Geometry Processing
- Extraction Logic:
  - Supports LineString and MultiLineString geometries.
  - Converts coordinate arrays to 2D [lon, lat] lists for PyDeck PathLayer.
- Fallback Behavior:
  - If no corridor data exists, the map still renders telemetry scatter points without path overlays.

This processing enables accurate visualization of transmission corridors and wind farm asset alignments.

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)

### Visualization Adaptation Across Sectors
- KPI Cards:
  - Utility sectors show monitored corridor length, scatterer counts, mean coherence, and grid risk posture.
  - Wind farm sectors show turbine track span, foundation breach counts, peak NDWI moisture, and plant risk posture.
- Inspector Titles:
  - Utility sectors label the panel as “Structural Telemetry Inspector.”
  - Wind farm sectors label it as “Geotechnical Telemetry Inspector.”
- Export Filenames:
  - CSV exports include sector type suffix for easy identification.

These adaptations ensure domain-appropriate insights and workflows for each sector type.

**Section sources**
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:650-656](file://app.py#L650-L656)
- [app.py:770-778](file://app.py#L770-L778)

### Session State Management for Sector Transitions
- Per-Sector Station Key:
  - A unique key is created per sector name to store the selected station id.
- Initialization:
  - On first run for a sector, the system defaults to the first critical station if available, otherwise the first station.
- Interaction Sync:
  - Clicking a map scatter updates the selected station in session state.
  - Inspector dropdown changes also update session state, keeping map and inspector synchronized.

This approach maintains user context across reruns and sector switches, improving UX continuity.

**Section sources**
- [app.py:560-681](file://app.py#L560-L681)

### Caching Mechanisms for Performance Optimization
- Mtime-Keyed Loading:
  - GeoJSON files are loaded via a cache keyed by file modification time to avoid stale reads.
- DataFrame Building Cache:
  - The normalization function is cached to prevent recomputation when inputs do not change.
- File Resolution:
  - Multiple candidate paths are tried to locate valid files, including fallbacks for naming variations.

These optimizations reduce I/O overhead and improve responsiveness when switching sectors or refreshing the UI.

**Section sources**
- [app.py:304-388](file://app.py#L304-L388)

## Dependency Analysis
The following diagram shows how core components depend on each other:

```mermaid
graph LR
Catalog["SECTOR_CATALOG"] --> Selector["Sidebar Sector Selector"]
Selector --> Resolver["File Path Resolver"]
Resolver --> Loader["GeoJSON Loader (Cached)"]
Loader --> Normalizer["DataFrame Builder"]
Normalizer --> Filter["Sensor & Severity Filters"]
Filter --> Map["PyDeck Layers"]
Filter --> Inspector["Inspector Panel"]
Inspector --> State["Session State"]
```

**Diagram sources**
- [app.py:237-271](file://app.py#L237-L271)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:560-681](file://app.py#L560-L681)

**Section sources**
- [app.py:237-271](file://app.py#L237-L271)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:560-681](file://app.py#L560-L681)

## Performance Considerations
- Use mtime-keyed caching to prevent unnecessary reprocessing when data files are unchanged.
- Keep GeoJSON files minimal and well-structured to reduce parsing overhead.
- Limit displayed features using sensor and severity filters to improve map rendering speed.
- Avoid excessive recomputation by leveraging Streamlit’s built-in caching decorators.
- For large datasets, consider pre-aggregating metrics or downsampling telemetry points before rendering.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing Dataset Files:
  - If the alerts file cannot be resolved, the app displays an error and stops execution. Ensure the correct filename and path exist in data/.
- Empty Alert Datasets:
  - If the alerts GeoJSON contains zero features, the app reports an error. Validate the dataset generation pipeline.
- Invalid Severity Values:
  - Non-standard severity values default to NOMINAL. Standardize alert outputs to include valid severity tags.
- Sensor Detection Failures:
  - If sensor strings are missing, fallback logic assumes at least one sensor. Ensure sensor metadata is populated for accurate filtering.
- Sector Validation Failures:
  - Use the verification script to assert corridor and alerts existence and non-empty features for all configured sectors.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)

## Conclusion
The dynamic sector management system provides a flexible, extensible framework for monitoring diverse infrastructure types. By centralizing sector definitions, standardizing alert metadata, adapting visualizations per sector, and maintaining user context through session state, the platform delivers a cohesive experience for utility grids and wind farms. The caching strategy and robust data ingestion pipeline ensure responsive performance even as datasets evolve. Extending the system to new sector types involves updating SECTOR_CATALOG, aligning data schemas, and optionally adding sector-specific logic for thresholds and visualization.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Examples

#### Adding a New Monitoring Sector
Steps:
- Define a new entry in SECTOR_CATALOG with corridor, alerts, and type fields.
- Provide corresponding GeoJSON files under data/.
- Optionally add sector-specific logic in KPIs and inspector panels if needed.
- Validate using the verification script to ensure files exist and contain features.

References:
- [app.py:237-253](file://app.py#L237-L253)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

#### Configuring Custom Buffer Zones
- Utility sectors: 60m envelope around centerline.
- Wind farm sectors: 150m envelope around turbine access tracks/foundation pads.
- Adjustments are reflected in the right-of-way offset gauge and KPI labels.

References:
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:720-732](file://app.py#L720-L732)

#### Implementing Sector-Specific Alert Classification Rules
- Standardize alert outputs to include severity, hazard_type, color_hex, color_rgb, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, dist_to_centerline_m, coherence, sensor, and recommendation.
- Use conditional logic to assign CRITICAL/WARNING/NOMINAL based on domain thresholds (e.g., NDWI values, index patterns).
- Generate actionable recommendations tailored to the sector type.

References:
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [app.py:325-388](file://app.py#L325-L388)