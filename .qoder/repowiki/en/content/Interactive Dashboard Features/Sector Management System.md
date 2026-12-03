# Sector Management System

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [standardize_alerts.py](file://standardize_alerts.py)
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
This document explains the sector management system that enables dynamic switching between infrastructure sectors and type-specific parameter tuning. It covers:
- The SECTOR_CATALOG architecture for multiple infrastructure types (utility grid corridors vs wind farm corridors).
- File path resolution with fallback mechanisms to ensure robust data ingestion.
- Session state management for persistent sector selection and station inspection across reruns.
- Sidebar configuration including monitoring sector selection, layer filters for Sentinel-1 InSAR and Sentinel-2 Optical data, and severity filtering.
- How different sector types affect KPI calculations, buffer zone parameters (60m for utility vs 150m for IPP), and alert processing workflows.
- ROI simulator integration and utility economics calculations.

## Project Structure
The application is a Streamlit-based dashboard that loads GeoJSON datasets for corridors and alerts, normalizes them into a DataFrame, and renders interactive maps and inspector panels. A small verification script validates sector metadata and dataset integrity.

```mermaid
graph TB
subgraph "UI Layer"
SIDEBAR["Sidebar Controls<br/>Sector Select, Layers, Severity"]
MAP["PyDeck Map View"]
INSPECTOR["Inspector Panel<br/>Metrics, Gauge, Sparkline"]
TABLE["Telemetry Table"]
end
subgraph "Data Layer"
CAT["SECTOR_CATALOG"]
RESOLVE["resolve_filepath()"]
LOAD["load_geojson_with_mtime()"]
BUILD["build_sector_dataframe()"]
end
subgraph "Utilities"
PDF["generate_executive_advisory_pdf()"]
ROI["ROI Simulator Sliders"]
end
SIDEBAR --> CAT
CAT --> RESOLVE
RESOLVE --> LOAD
LOAD --> BUILD
BUILD --> MAP
BUILD --> INSPECTOR
BUILD --> TABLE
INSPECTOR --> PDF
SIDEBAR --> ROI
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:447-459](file://app.py#L447-L459)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:447-459](file://app.py#L447-L459)

## Core Components
- SECTOR_CATALOG: Defines available sectors with corridor/alert paths and type (utility or ipp).
- resolve_filepath(): Resolves primary or fallback relative paths for corridor and alerts files.
- load_geojson_with_mtime(): Loads GeoJSON keyed by file modification time to avoid stale cache reads.
- build_sector_dataframe(): Normalizes GeoJSON features into a DataFrame with standardized fields, sensor flags, coherence defaults, and derived metrics.
- extract_corridor_paths(): Extracts LineString/MultiLineString coordinates for PyDeck PathLayer.
- generate_executive_advisory_pdf(): Produces a vector PDF advisory memo for selected stations.
- Sidebar controls: Monitoring sector selectbox, layer checkboxes for InSAR/Optical, severity multiselect, and ROI sliders.
- Session state: Persists selected station per sector and syncs map clicks to inspector.

Key behaviors:
- Utility sectors use 60m geotechnical envelope; IPP sectors use 150m envelope.
- Default coherence differs by type (utility 0.72 vs ipp 0.78).
- KPI cards differ by sector type (e.g., “Foundation Breaches” vs “Insar Subsidence”).
- ROI simulator computes net risk ROI multiple based on prevented outage cost and annual monitoring cost.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:495-551](file://app.py#L495-L551)
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:720-732](file://app.py#L720-L732)
- [app.py:767-788](file://app.py#L767-L788)

## Architecture Overview
The system follows a clear pipeline:
- User selects a sector in the sidebar.
- Paths are resolved with fallbacks.
- GeoJSON is loaded and normalized into a DataFrame.
- Data is filtered by sensor layers and severity.
- Map and inspector render telemetry, with session state persisting selections.
- Export actions produce CSV and PDF advisories.
- ROI simulator provides economic context.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit App"
participant Cat as "SECTOR_CATALOG"
participant FS as "Filesystem"
participant DF as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Insp as "Inspector"
User->>UI : Select sector, layers, severity
UI->>Cat : Read active sector info
Cat-->>UI : {corridor, alerts, type}
UI->>FS : resolve_filepath(corridor/alerts)
FS-->>UI : Resolved paths
UI->>DF : load_geojson_with_mtime + build_sector_dataframe(type)
DF-->>UI : DataFrame with normalized fields
UI->>Map : Render PathLayer + ScatterplotLayer
UI->>Insp : Populate selector, metrics, gauge, sparkline
User->>Map : Click scatter point
Map-->>UI : Selected object id
UI->>Insp : Update selected station via session state
User->>UI : Export CSV / Download PDF
UI-->>User : Files generated
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:767-788](file://app.py#L767-L788)

## Detailed Component Analysis

### SECTOR_CATALOG and Dynamic Switching
- The catalog defines three sectors: two utility grid corridors and one IPP wind corridor.
- Each entry includes corridor path, alerts path, and type (“utility” or “ipp”).
- The sidebar’s selectbox uses catalog keys as options and persists the selected key in session state.

Impact on behavior:
- Type determines default coherence values and buffer zone envelopes.
- KPI labels and metrics differ by type (e.g., “Foundation Breaches” for IPP vs “Insar Subsidence” for utility).

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:262-271](file://app.py#L262-L271)
- [app.py:495-551](file://app.py#L495-L551)

### File Path Resolution with Fallbacks
- resolve_filepath() tries multiple candidate paths:
  - Original filepath
  - Basename only
  - Under data/ directory
  - Specific rename fallback for IPP asset naming
- Returns the first existing non-empty file; otherwise None.
- If alerts cannot be resolved, the app shows an error and stops.

Robustness:
- Ensures the app works even if filenames change slightly or are placed in alternate locations.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-452](file://app.py#L447-L452)

### Session State Management for Sector Persistence
- Per-sector station selection is stored in session state using a key composed from the sector name.
- On first run, it defaults to the first CRITICAL station if present, else the first station.
- Map click events update the selected station id in session state, syncing the inspector.

Persistence benefits:
- Maintains user context across reruns triggered by sidebar changes or map interactions.

**Section sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-679](file://app.py#L667-L679)

### Sidebar Configuration
- Monitoring sector: selectbox bound to SECTOR_CATALOG keys.
- Layer filters:
  - Sentinel-1 InSAR checkbox toggles has_insar inclusion.
  - Sentinel-2 Optical checkbox toggles has_optical inclusion.
- Severity filter: multiselect for CRITICAL/WARNING/NOMINAL.
- ROI simulator:
  - Prevented Outage Cost slider (PKR M).
  - Annual Orbital Monitoring constant (PKR M).
  - Net Risk ROI Multiple computed as ratio.

Filtering logic:
- Combines layer masks with OR logic.
- Applies severity filter; if none selected, returns empty dataframe.

**Section sources**
- [app.py:262-284](file://app.py#L262-L284)
- [app.py:286-299](file://app.py#L286-L299)
- [app.py:465-476](file://app.py#L465-L476)

### Alert Processing Workflow and Type-Specific Parameters
- build_sector_dataframe() normalizes each feature:
  - Coordinates parsed to lon/lat.
  - Severity normalized to uppercase and validated against allowed set.
  - Color assignment defaults by severity if missing.
  - Sensor detection sets has_insar/has_optical flags.
  - Coherence defaults differ by type (utility 0.72 vs ipp 0.78).
  - Distances and corridor_km assigned with sensible defaults.
- Filtering applies layer and severity constraints.
- KPI cards compute metrics differently by sector type:
  - IPP: Turbine Track Span, Foundation Breaches (150m envelope), Peak NDWI Moisture, Plant Risk Posture.
  - Utility: Monitored Corridor, Insar Subsidence (60m envelope), Signal Coherence, Grid Risk Posture.

Buffer zones:
- Right-of-way offset gauge uses max_env = 150.0 for IPP, 60.0 for utility.

Coherence defaults:
- Utility: 0.72
- IPP: 0.78

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:495-551](file://app.py#L495-L551)
- [app.py:720-732](file://app.py#L720-L732)

### Inspector Panel and Actions
- Station picker prioritizes critical/warning alerts and sorts by stationing.
- Displays fused metrics: InSAR shift, NDWI soil, NDMI stress, coherence.
- Shows RoW offset gauge with type-specific envelope.
- Renders a sparkline trend plot (uses provided trend_dates/trend_values if available).
- Action buttons:
  - Export CSV queue (filtered dataframe).
  - Download PDF advisory (vector PDF memo).

Export details:
- CSV filename includes sector type.
- PDF advisory includes sector name, station id, severity posture, hazard classification, stationing, fused telemetry, and maintenance directive.

**Section sources**
- [app.py:658-679](file://app.py#L658-L679)
- [app.py:681-718](file://app.py#L681-L718)
- [app.py:720-732](file://app.py#L720-L732)
- [app.py:734-757](file://app.py#L734-L757)
- [app.py:767-788](file://app.py#L767-L788)
- [app.py:411-444](file://app.py#L411-L444)

### ROI Simulator Integration and Utility Economics
- ROI inputs:
  - Prevented Outage Cost (PKR M) via slider.
  - Annual Orbital Monitoring cost fixed at PKR 1.25M.
- Output:
  - Net Risk ROI Multiple = Prevented Outage Cost / Annual Monitoring Cost.

Economic interpretation:
- Higher prevented outage costs increase ROI multiple, justifying monitoring investment.

**Section sources**
- [app.py:286-299](file://app.py#L286-L299)

### Verification Script for Sectors
- verify_app_sectors.py contains a parallel SECTOR_CATALOG mapping and asserts:
  - Corridor and alerts files exist.
  - Alerts contain features.
  - Normalizes properties and prints summary stats.

Purpose:
- Validates sector metadata and dataset integrity before running the app.

**Section sources**
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)

### Standardization Script for Alerts
- standardize_alerts.py transforms multispectral input into standardized alerts:
  - Assigns severity, hazard_type, colors, metrics, distances, coherence, sensor tags, recommendations.
  - Injects critical foundation breaches for specific indices to demonstrate live pitching.

Output:
- Writes standardized GeoJSON to data/alerts_jhimpir.geojson.

Relevance:
- Provides sample data used by the IPP sector alerts path.

**Section sources**
- [standardize_alerts.py:1-15](file://standardize_alerts.py#L1-L15)
- [standardize_alerts.py:17-84](file://standardize_alerts.py#L17-L84)
- [standardize_alerts.py:86-92](file://standardize_alerts.py#L86-L92)

## Dependency Analysis
High-level dependencies:
- UI depends on SECTOR_CATALOG for sector options.
- Data ingestion depends on filesystem resolution and mtime-keyed caching.
- DataFrame builder depends on sector type for defaults and derived fields.
- Rendering depends on filtered DataFrame and session state.
- Exports depend on filtered DataFrame and selected station row.

```mermaid
graph LR
CAT["SECTOR_CATALOG"] --> RES["resolve_filepath()"]
RES --> LMT["load_geojson_with_mtime()"]
LMT --> BLD["build_sector_dataframe()"]
BLD --> FILT["Filter by Layers & Severity"]
FILT --> MAP["PyDeck Map"]
FILT --> INS["Inspector Panel"]
INS --> EXP["Export CSV / PDF"]
SID["Sidebar Controls"] --> CAT
SID --> FILT
ROI["ROI Simulator"] --> SID
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:658-679](file://app.py#L658-L679)
- [app.py:767-788](file://app.py#L767-L788)
- [app.py:286-299](file://app.py#L286-L299)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:658-679](file://app.py#L658-L679)
- [app.py:767-788](file://app.py#L767-L788)
- [app.py:286-299](file://app.py#L286-L299)

## Performance Considerations
- Caching: GeoJSON loading is cached by mtime to prevent redundant I/O and parsing.
- Filtering: Layer and severity masks are applied early to reduce rendering load.
- Zoom calculation: Auto zoom based on coordinate span avoids excessive detail for large areas.
- Coherence defaults: Type-specific defaults avoid heavy computation when missing.
- Recommendations:
  - Keep datasets lean and pre-normalized.
  - Use appropriate zoom levels for large corridors.
  - Limit severity selections to relevant subsets during exploration.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file:
  - Symptom: Error message indicating missing alerts file.
  - Cause: resolve_filepath() could not find any valid candidate.
  - Fix: Ensure alerts GeoJSON exists under expected paths or adjust filenames; run standardization script if needed.
- Empty dataset:
  - Symptom: Error stating zero alert features.
  - Cause: Alerts file exists but contains no features.
  - Fix: Validate with verification script; regenerate alerts with standardization script.
- No results after filtering:
  - Symptom: Empty table and map.
  - Cause: Severity filter empty or layer filters exclude all records.
  - Fix: Adjust severity multiselect or enable both InSAR and Optical layers.
- Incorrect buffer visualization:
  - Symptom: Offset gauge appears off-scale.
  - Cause: dist_to_centerline_m exceeds type-specific envelope.
  - Fix: Verify asset location and corridor alignment; confirm sector type selection.

Validation utilities:
- Run scripts/verify_app_sectors.py to assert sector metadata and dataset presence.
- Use standardize_alerts.py to produce standardized alerts for IPP sector.

**Section sources**
- [app.py:447-452](file://app.py#L447-L452)
- [app.py:461-463](file://app.py#L461-L463)
- [app.py:465-476](file://app.py#L465-L476)
- [verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [standardize_alerts.py:86-92](file://standardize_alerts.py#L86-L92)

## Conclusion
The sector management system provides a robust, type-aware framework for dynamic sector switching, resilient data ingestion, and focused analysis of infrastructure telemetry. By leveraging SECTOR_CATALOG, fallback path resolution, session state persistence, and type-specific parameters, it delivers tailored KPIs, buffer zones, and alert workflows for both utility grid corridors and IPP wind corridors. The integrated ROI simulator adds economic context, while export capabilities support actionable field advisories.

[No sources needed since this section summarizes without analyzing specific files]