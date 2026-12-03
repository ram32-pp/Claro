# Core Application Architecture

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [config.toml](file://.streamlit/config.toml)
- [requirements.txt](file://requirements.txt)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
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
This document describes the architectural design of the main Streamlit application that powers the Claro infrastructure diagnostic platform. The application provides an enterprise-grade, dark-themed interactive dashboard for monitoring spaceborne telemetry across multiple infrastructure sectors, including utility grid corridors and wind farm assessments. It combines zero-truncation flexbox UI patterns, session state-driven interactivity, a sector catalog system, PyDeck-based geospatial visualization, and MTIME-keyed caching to deliver responsive performance with large datasets.

The system ingests standardized alert data produced by offline processing pipelines, normalizes it into a unified DataFrame, and renders it through a dual-pane interface: a geospatial viewport on the left and a telemetry inspector panel on the right. Users can switch sectors, filter layers and severity levels, inspect station-level metrics, export work orders, and download executive advisory PDFs.

## Project Structure
At runtime, the application is centered around a single-page Streamlit entry point that orchestrates configuration, sector selection, data loading, filtering, visualization, and export. Supporting scripts generate or standardize input datasets consumed by the app.

```mermaid
graph TB
App["Streamlit Entry Point<br/>app.py"] --> Config[".streamlit/config.toml"]
App --> SectorCatalog["Sector Catalog<br/>Utility & IPP Sectors"]
App --> DataIngest["Data Ingestion & Caching<br/>GeoJSON + MTIME Keying"]
DataIngest --> AlertsDF["Normalized Alerts DataFrame"]
AlertsDF --> Viz["PyDeck Geospatial Viewport"]
AlertsDF --> Inspector["Telemetry Inspector Panel"]
Inspector --> ExportCSV["Export CSV Queue"]
Inspector --> ExportPDF["Executive Advisory PDF"]
OfflinePipelines["Offline Processing Pipelines"] --> AlertsDF
```

**Diagram sources**
- [app.py:17-24](file://app.py#L17-L24)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Enterprise Dark Theme and Zero-Truncation Flexbox UI: Custom CSS overrides establish a consistent dark theme, compact header bar, KPI cards, inspector metric bars, badges, gauges, directive boxes, and styled form controls. The layout uses flexible columns and clamp-based typography to avoid truncation across screen sizes.
- Sector Catalog System: A dictionary maps human-readable sector names to GeoJSON paths and infrastructure types (utility vs IPP). The sidebar select box drives sector switching and updates all downstream components.
- Data Ingestion and Normalization: File path resolution supports primary and fallback locations; GeoJSON features are normalized into a DataFrame with standardized fields such as id, asset_id, hazard_type, severity, color values, coordinates, corridor stationing, sensor flags, metrics, coherence, offsets, and recommendations.
- Geospatial Visualization Layer: PyDeck renders corridor paths and scatterplot points with custom tooltips, selection mode, and automatic highlighting. Basemap rendering relies on Streamlit’s Carto provider configured by the dark theme.
- Telemetry Inspector Panel: Displays selected station metadata, fused four-metric flex bar, right-of-way offset gauge, sparkline trend plot, maintenance directive, and action buttons for CSV export and PDF advisory generation.
- Session State Management: Selected station identifiers are persisted per sector using keys derived from the active sector name, enabling synchronized interaction between map clicks and inspector dropdowns.
- Executive Advisory PDF Generation: Matplotlib generates a vector PDF memo with station details, severity posture, fused telemetry, and maintenance directives.

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

## Architecture Overview
The application follows a modular pipeline architecture:

- Configuration Layer: Streamlit page config and theme settings define layout, colors, fonts, and padding.
- Sector Selection Layer: Sidebar controls allow users to choose a sector, toggle InSAR/Optical layers, and filter severities.
- Data Processing Layer: Offline scripts produce standardized alerts; the app loads and caches them keyed by file modification time.
- Visualization Layer: PyDeck renders corridor paths and telemetry scatterpoints; user selections update session state.
- Inspector Layer: Station-level metrics, gauges, trends, and directives are computed and displayed.
- Export Layer: CSV queue export and PDF advisory generation provide actionable outputs.

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit Runtime"
participant SectorCatalog as "Sector Catalog"
participant DataLoader as "Data Loader & Cache"
participant DataFrame as "Alerts DataFrame"
participant PyDeck as "PyDeck Viewport"
participant Inspector as "Inspector Panel"
participant Exporter as "Exporter (CSV/PDF)"
User->>Streamlit : Select Sector / Filters
Streamlit->>SectorCatalog : Resolve Sector Info
SectorCatalog-->>Streamlit : Corridor + Alerts Paths
Streamlit->>DataLoader : Load GeoJSON (MTIME-Keyed)
DataLoader-->>DataFrame : Normalize Features
DataFrame-->>PyDeck : Render Layers
PyDeck-->>Streamlit : Selection Event
Streamlit->>Inspector : Update Selected Station
Inspector->>Exporter : Generate CSV / PDF
Exporter-->>User : Download Outputs
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Sector Catalog and Dynamic Sector Switching
The sector catalog defines three sectors: two utility grid corridors and one IPP wind corridor. Each entry includes corridor and alerts GeoJSON paths plus an infrastructure type used to tailor KPIs and inspector labels. The sidebar select box persists the chosen sector and drives subsequent data loading and visualization.

```mermaid
flowchart TD
Start(["App Startup"]) --> ReadCatalog["Read SECTOR_CATALOG"]
ReadCatalog --> SidebarSelect["Sidebar Select Box"]
SidebarSelect --> ResolvePaths["Resolve Corridor + Alerts Paths"]
ResolvePaths --> ValidateFiles{"Files Exist?"}
ValidateFiles --> |No| ShowError["Show Missing Dataset Error"]
ValidateFiles --> |Yes| LoadAndCache["Load GeoJSON with MTIME Key"]
LoadAndCache --> BuildDF["Build Alerts DataFrame"]
BuildDF --> RenderKPIs["Render Sector-Specific KPIs"]
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:495-553](file://app.py#L495-L553)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:495-553](file://app.py#L495-L553)

### Data Ingestion and MTIME-Keyed Caching
File path resolution tries multiple candidate paths and returns the first valid non-empty file. GeoJSON loading and DataFrame construction are cached via Streamlit’s cache decorator, with mtime included as a key parameter to invalidate stale entries when underlying files change.

```mermaid
flowchart TD
InputPath["Input Path"] --> Candidates["Candidate Paths"]
Candidates --> ExistsCheck{"Exists & Non-Empty?"}
ExistsCheck --> |Yes| ReturnPath["Return Resolved Path"]
ExistsCheck --> |No| NextCandidate["Try Next Candidate"]
NextCandidate --> ExistsCheck
ReturnPath --> LoadCached["Load GeoJSON (MTIME-Keyed)"]
LoadCached --> Normalize["Normalize Features to DataFrame"]
Normalize --> CachedDF["Cached Alerts DataFrame"]
```

**Diagram sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)

**Section sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)

### Geospatial Visualization Layer (PyDeck Integration)
The left column renders a PyDeck Deck with two layers:
- PathLayer for corridor geometry
- ScatterplotLayer for telemetry points with color mapping and selection enabled

View state is computed from the bounding box of all alerts, ensuring appropriate zoom and center. Tooltips are styled to match the enterprise dark theme. Selection events trigger reruns and update the inspector panel via session state.

```mermaid
classDiagram
class Deck {
+layers
+initial_view_state
+map_style
+tooltip
}
class ViewState {
+longitude
+latitude
+zoom
+pitch
}
class PathLayer {
+id
+data
+get_path
+get_color
+width_scale
+get_width
}
class ScatterplotLayer {
+id
+data
+get_position
+get_color
+get_radius
+pickable
+auto_highlight
}
Deck --> ViewState : "uses"
Deck --> PathLayer : "contains"
Deck --> ScatterplotLayer : "contains"
```

**Diagram sources**
- [app.py:572-606](file://app.py#L572-L606)
- [app.py:608-638](file://app.py#L608-L638)

**Section sources**
- [app.py:572-606](file://app.py#L572-L606)
- [app.py:608-638](file://app.py#L608-L638)

### Telemetry Inspector Panel and Session State
The inspector panel prioritizes critical/warning stations in its picker, sorts by severity rank and corridor stationing, and synchronizes selection with the map via session state. It displays:
- Station badge and metadata card
- Fused four-metric flex bar (InSAR shift, NDWI soil saturation, NDMI stress, coherence)
- Right-of-way offset gauge with sector-specific envelope
- Sparkline trend plot with fallback monthly series if no trend data exists
- Maintenance directive box
- Action buttons for CSV export and PDF advisory generation

```mermaid
sequenceDiagram
participant Map as "PyDeck Map"
participant State as "Session State"
participant Inspector as "Inspector Panel"
participant Plot as "Sparkline Plot"
participant Export as "Exporter"
Map->>State : Set selected_station_{sector}
Inspector->>State : Read selected_station_{sector}
Inspector->>Inspector : Sort picker by severity rank
Inspector->>Plot : Render trend sparkline
Inspector->>Export : Generate CSV / PDF
Export-->>Inspector : Download payloads
```

**Diagram sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:650-681](file://app.py#L650-L681)
- [app.py:686-757](file://app.py#L686-L757)
- [app.py:767-788](file://app.py#L667-L788)

**Section sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:650-681](file://app.py#L650-L681)
- [app.py:686-757](file://app.py#L686-L757)
- [app.py:767-788](file://app.py#L767-L788)

### Executive Advisory PDF Generation
The PDF generator creates a single-page vector memo using Matplotlib. It formats station identity, severity posture, asset nomenclature, hazard classification, corridor stationing, fused telemetry values, and maintenance directives. The output is returned as bytes for Streamlit’s download button.

```mermaid
flowchart TD
Row["Station Row"] --> SeverityColor["Map Severity to Color"]
SeverityColor --> Layout["Matplotlib Figure Layout"]
Layout --> TextElements["Title, Headers, Metrics, Directive"]
TextElements --> SavePDF["Save BytesIO as PDF"]
SavePDF --> ReturnBytes["Return Bytes for Download"]
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)

### Offline Processing Pipelines
Two primary pipelines feed the application:
- Radar/InSAR Pipeline: Computes APS-corrected line-of-sight displacement, vertical decomposition, persistent scatterer filtering, and exports standardized alerts.
- Optical Pipeline: Uses Google Earth Engine to perform dual-season phenological woody canopy filtering and exports vegetation intrusion alerts.
- Standardization Script: Injects active critical foundation breaches and harmonizes fields for wind farm sector demonstrations.

```mermaid
graph TB
Radar["Radar Pipeline<br/>process_radar.py"] --> AlertsGeoJSON["alerts.geojson"]
Optical["Optical Pipeline<br/>process_optical.py"] --> AlertsGeoJSON
Standardize["Standardize Alerts<br/>standardize_alerts.py"] --> AlertsGeoJSON
AlertsGeoJSON --> App["Claro App<br/>app.py"]
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [app.py:304-388](file://app.py#L304-L388)

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)

## Dependency Analysis
The application depends on Streamlit for UI orchestration, PyDeck for advanced geospatial rendering, Matplotlib for PDF generation, and geospatial libraries for data handling. The requirements file pins versions compatible with modern Python runtimes.

```mermaid
graph TB
App["app.py"] --> Streamlit["streamlit>=1.35.0"]
App --> PyDeck["pydeck>=0.9.0"]
App --> Matplotlib["matplotlib>=3.8.0"]
App --> GeoPandas["geopandas>=0.14.0"]
App --> NumPy["numpy>=1.26.0"]
App --> Pandas["pandas>=2.2.0"]
App --> Shapely["shapely>=2.0.0"]
App --> Rasterio["rasterio>=1.3.9"]
App --> Folium["folium>=0.16.0"]
App --> StreamlitFolium["streamlit-folium>=0.20.0"]
App --> Plotly["plotly>=5.20.0"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- MTIME-Keyed Caching: GeoJSON loading and DataFrame normalization are cached with file modification time as part of the cache key, preventing stale reads and reducing recomputation when datasets change.
- Efficient Filtering: Boolean masks based on layer toggles and severity filters minimize DataFrame operations before rendering.
- View State Computation: Zoom and center are calculated from the full dataset bounds to ensure optimal initial framing without excessive re-renders.
- Lightweight Sparklines: Trend plots use small figures and close matplotlib figures promptly to free memory.
- Vector PDF Output: Executive advisories are generated as vector PDFs for crisp printing and smaller file sizes compared to raster images.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing Dataset Files: If the resolved alerts path does not exist or contains zero features, the app displays an error and stops execution. Ensure offline pipelines have run and produced valid GeoJSON files.
- Sector Switching Issues: Verify that the selected sector’s corridor and alerts paths resolve correctly; fallback path logic handles common naming variations.
- Map Rendering Problems: The basemap relies on Streamlit’s Carto provider configured by the dark theme; do not override map_style with raw Mapbox URLs without a token.
- Inspector Selection Sync: If the inspector does not reflect map clicks, confirm that selection_mode is set and that session state keys are unique per sector.
- Export Failures: CSV export requires a non-empty filtered DataFrame; PDF generation requires valid station row fields. Check field presence and formatting.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:608-638](file://app.py#L608-L638)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:767-788](file://app.py#L767-L788)

## Conclusion
The Claro Streamlit application implements a robust, modular architecture for spaceborne infrastructure diagnostics. It combines enterprise-grade styling, sector-driven data workflows, PyDeck-powered geospatial visualization, and session state synchronization to deliver an interactive experience suitable for utility grid corridors and wind farm assessments. MTIME-keyed caching ensures performance stability with evolving datasets, while offline processing pipelines provide standardized inputs for consistent visualization and reporting.

[No sources needed since this section summarizes without analyzing specific files]