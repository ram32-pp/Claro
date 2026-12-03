# Core Architecture

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [requirements.txt](file://requirements.txt)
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
Claro is a spaceborne infrastructure diagnostic platform that combines satellite telemetry with an interactive dashboard to support operational decision-making for critical corridors and energy assets. The system follows a modular pipeline architecture:

- A Streamlit-based frontend provides a zero-truncation flexbox UI, sector selection, layer filtering, severity filtering, map visualization, inspector panels, CSV export, and PDF advisory generation.
- A Python processing backend implements separate radar and optical modules, plus data standardization and schema consolidation.
- A dual-sensor fusion approach integrates Sentinel-1 InSAR geotechnical displacement with Sentinel-2 optical vegetation intrusion into unified alert schemas.
- External services such as Google Earth Engine are integrated through the optical processing module to perform cloud-native multispectral analysis.

The result is a clear separation between ingestion, processing, standardization, fusion, and visualization, enabling maintainable evolution of each stage while preserving a consistent user experience.

## Project Structure
At a high level, Claro organizes code around three layers:

- Frontend orchestrator: `app.py`
- Processing scripts: `scripts/process_radar.py`, `scripts/process_optical.py`, `scripts/merge_alerts.py`
- Data standardization: `standardize_alerts.py`
- Runtime dependencies: `requirements.txt`

```mermaid
graph TB
App["Streamlit Frontend<br/>app.py"] --> Radar["Radar Processing<br/>scripts/process_radar.py"]
App --> Optical["Optical Processing<br/>scripts/process_optical.py"]
App --> Merge["Alert Consolidation<br/>scripts/merge_alerts.py"]
App --> Standardize["Data Standardization<br/>standardize_alerts.py"]
Optical --> GEE["Google Earth Engine<br/>External Service"]
Radar --> Raster["Raster & Vector IO<br/>rasterio / geopandas"]
App --> GeoJSON["GeoJSON Alert Datasets<br/>data/alerts*.geojson"]
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
Claro’s core components can be grouped into four functional areas:

1. **Frontend Orchestrator (`app.py`)**
   - Sector catalog and sidebar configuration
   - GeoJSON resolution and mtime-keyed caching
   - DataFrame normalization from GeoJSON features
   - PyDeck map rendering with corridor paths and scatterplot alerts
   - Inspector panel with fused metrics, right-of-way offset gauge, sparkline trend plot, and action buttons
   - Executive advisory PDF generation
   - Session state management for selected station and sector context

2. **Radar Processing (`scripts/process_radar.py`)**
   - Atmospheric Phase Screen removal using planar regression over high-coherence pixels
   - Line-of-sight to vertical displacement conversion using incidence angle
   - Persistent scatterer filtering based on coherence and annual subsidence thresholds
   - Point extraction within a 60-meter corridor buffer
   - Severity classification and recommendation generation
   - Output to radar-specific GeoJSON

3. **Optical Processing (`scripts/process_optical.py`)**
   - Google Earth Engine initialization and authentication fallback
   - Corridor ingestion and 30-meter Right-of-Way buffer construction
   - Dual-season Sentinel-2 L2A compositing (pre-monsoon arid summer and post-monsoon biomass surge)
   - Phenological persistence filter separating woody canopy from seasonal crops
   - Vectorization of persistent canopy clusters and centroid extraction
   - Output to optical-specific GeoJSON

4. **Data Standardization and Fusion (`standardize_alerts.py`, `scripts/merge_alerts.py`)**
   - Schema normalization across sensor feeds
   - Default field injection for missing metadata
   - Trend date/value synthesis when absent
   - Fault-tolerant merging of radar and optical alerts
   - Sorting by severity and metric magnitude
   - Unified alert schema output consumed by the frontend

**Section sources**
- [app.py:234-459](file://app.py#L234-L459)
- [app.py:485-803](file://app.py#L485-L803)
- [scripts/process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

## Architecture Overview
The Claro platform uses a layered architecture where the Streamlit application orchestrates data loading and visualization, while dedicated scripts handle domain-specific processing. External services like Google Earth Engine are invoked only during optical processing, keeping the frontend lightweight and responsive.

```mermaid
graph TB
subgraph "Frontend"
UI["Streamlit UI<br/>Sector Selection, Filters, Map, Inspector"]
State["Session State<br/>Selected Station, Sector Context"]
Cache["Mtime-Keyed Cache<br/>GeoJSON Load Caching"]
end
subgraph "Processing Pipeline"
Radar["InSAR Radar Module<br/>APS Removal, LOS-to-Vertical, Scatterer Filter"]
Optical["Optical Module<br/>GEE Sentinel-2 Dual-Season Filter"]
Merge["Schema Consolidator<br/>Fault-Tolerant Merge & Sort"]
Standardize["Standardizer<br/>Multispectral Schema Normalization"]
end
subgraph "Data Layer"
RadarGeo["radar_alerts.geojson"]
OpticalGeo["optical_alerts.geojson"]
AlertsGeo["alerts.geojson / Per-Sector Alerts"]
CorridorGeo["corridor.geojson / Sector Corridors"]
end
subgraph "External Services"
GEE["Google Earth Engine<br/>Sentinel-2 L2A Composites"]
end
UI --> Cache
UI --> State
UI --> AlertsGeo
UI --> CorridorGeo
Radar --> RadarGeo
Optical --> GEE
Optical --> OpticalGeo
Merge --> AlertsGeo
Standardize --> AlertsGeo
```

**Diagram sources**
- [app.py:302-459](file://app.py#L302-L459)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)

## Detailed Component Analysis

### Frontend Orchestrator (`app.py`)
The frontend orchestrates the entire user workflow:

- **Page Configuration and Styling**: Sets dark theme, wide layout, and custom CSS for zero-truncation flexbox KPI cards, inspector metrics bar, badges, gauges, and directive boxes.
- **Sector Catalog**: Maps sector names to corridor and alert GeoJSON files, including utility and IPP asset types.
- **Sidebar Controls**: Sector selector, InSAR/Optical layer toggles, severity multiselect, and ROI simulator sliders.
- **Data Ingestion and Caching**: Resolves primary or fallback file paths; loads GeoJSON with mtime-keyed cache to avoid stale reads.
- **DataFrame Normalization**: Converts GeoJSON features into a pandas DataFrame with standardized fields such as severity, color, coordinates, coherence, offsets, and recommendations.
- **Map Rendering**: Builds PyDeck layers for corridor paths and telemetry scatterpoints; computes view state and zoom based on coordinate span.
- **Inspector Panel**: Selects stations prioritized by severity, displays fused metrics (InSAR shift, NDWI soil saturation, NDMI stress, coherence), shows right-of-way offset gauge, renders sparkline trends, and generates maintenance directives.
- **Export Actions**: CSV export of filtered queue and single-page PDF executive advisory per station.
- **Session State Management**: Persists selected station per sector, syncs map click selection, and ensures robust defaults.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit UI"
participant Cache as "Mtime-Keyed Cache"
participant DF as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
participant Export as "CSV/PDF Export"
User->>UI : Select Sector, Layers, Severity
UI->>Cache : Load GeoJSON with mtime key
Cache-->>UI : GeoJSON payload
UI->>DF : Normalize features to DataFrame
DF-->>UI : DataFrame with standardized fields
UI->>Map : Render PathLayer + ScatterplotLayer
Map-->>UI : Selection event
UI->>Inspector : Update selected station via session state
User->>Inspector : View metrics, gauge, sparkline
User->>Export : Download CSV or PDF Advisory
```

**Diagram sources**
- [app.py:234-459](file://app.py#L234-L459)
- [app.py:485-803](file://app.py#L485-L803)

**Section sources**
- [app.py:16-232](file://app.py#L16-L232)
- [app.py:234-459](file://app.py#L234-L459)
- [app.py:485-803](file://app.py#L485-L803)

### Radar Processing Module (`scripts/process_radar.py`)
The radar module performs geotechnical displacement analysis:

- **Atmospheric Phase Screen Removal**: Fits a 2D planar ramp over high-coherence reference scatterers to remove regional tropospheric water vapor delay.
- **LOS-to-Vertical Conversion**: Uses Sentinel-1 IW mid-swath incidence angle to convert line-of-sight displacement to vertical displacement.
- **Annual Rate Estimation**: Computes annual LOS and vertical rates using baseline days.
- **Persistent Scatterer Filtering**: Applies strict coherence thresholds and subsidence rate cutoffs; falls back to relaxed thresholds if no alerts are found.
- **Point Extraction and Classification**: Extracts points within a 60-meter corridor buffer, classifies severity, and assigns zone labels.
- **Output Generation**: Produces radar-specific GeoJSON with standardized properties, including recommendations and synthetic trend values.

```mermaid
flowchart TD
Start(["Start Radar Processing"]) --> LoadCorridor["Load Corridor Geometry"]
LoadCorridor --> MaskRasters["Mask Displacement & Coherence Rasters"]
MaskRasters --> APSRemoval["Remove Planar APS Ramp"]
APSRemoval --> ConvertLOS["Convert LOS to Vertical Displacement"]
ConvertLOS --> AnnualRates["Compute Annual LOS & Vertical Rates"]
AnnualRates --> FilterScatterers["Apply Coherence & Subsidence Thresholds"]
FilterScatterers --> ExtractPoints["Extract Points Within 60m Buffer"]
ExtractPoints --> ClassifySeverity["Classify CRITICAL/WARNING"]
ClassifySeverity --> BuildFeatures["Build GeoJSON Features"]
BuildFeatures --> WriteOutput["Write radar_alerts.geojson"]
WriteOutput --> End(["End"])
```

**Diagram sources**
- [scripts/process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Optical Processing Module (`scripts/process_optical.py`)
The optical module performs vegetation intrusion detection using Sentinel-2 imagery:

- **Earth Engine Integration**: Initializes and authenticates Google Earth Engine; handles missing API gracefully.
- **Buffer Construction**: Reads corridor geometry and constructs a 30-meter Right-of-Way buffer.
- **Dual-Season Compositing**: Queries pre-monsoon arid summer and post-monsoon biomass surge Sentinel-2 L2A collections; applies cloud percentage filters and median compositing.
- **Phenological Persistence Filter**: Requires persistent green foliage during drought and peak growth phase to identify woody canopy encroachment.
- **Vectorization**: Reduces persistent canopy masks to vectors and extracts centroids.
- **Alert Formatting**: Assigns hazard type, severity, metric, coherence, buffer zone, sensor label, date, trend type, and recommendations.
- **Output Generation**: Writes optical-specific GeoJSON.

```mermaid
flowchart TD
Start(["Start Optical Processing"]) --> InitGEE["Initialize Google Earth Engine"]
InitGEE --> LoadCorridor["Load Corridor Geometry"]
LoadCorridor --> BufferRoW["Construct 30m RoW Buffer"]
BufferRoW --> SeasonDry["Query Pre-Monsoon Sentinel-2"]
SeasonDry --> SeasonWet["Query Post-Monsoon Sentinel-2"]
SeasonWet --> ComputeNDVI["Compute NDVI for Both Seasons"]
ComputeNDVI --> PersistFilter["Apply Woody Canopy Persistence Filter"]
PersistFilter --> Vectorize["Reduce to Vectors & Centroids"]
Vectorize --> FormatAlerts["Format Alert Properties"]
FormatAlerts --> WriteOutput["Write optical_alerts.geojson"]
WriteOutput --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Data Standardization and Fusion (`standardize_alerts.py`, `scripts/merge_alerts.py`)
These components ensure interoperability across sensor feeds:

- **Standardization**: Transforms multispectral input into a unified schema, injecting severity, hazard type, colors, metrics, coherence, offsets, sensor labels, and recommendations. It also supports targeted critical injections for live pitching scenarios.
- **Fusion**: Validates and normalizes features from both radar and optical feeds, injects default fields, synthesizes trend dates/values when missing, sorts by severity and metric magnitude, reassigns unified IDs, and writes consolidated alerts.

```mermaid
classDiagram
class Standardizer {
+read_input(input_path)
+normalize_features(features)
+inject_critical_targets(indices)
+write_output(output_path)
}
class Merger {
+validate_and_normalize_feature(feat, prefix, idx)
+merge_sensor_feeds(sar_path, opt_path, output_path)
+sort_by_severity_and_magnitude(features)
+write_unified_alerts(output_path)
}
Standardizer --> Merger : "produces normalized schema"
Merger --> Standardizer : "consumes standardized fields"
```

**Diagram sources**
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [scripts/merge_alerts.py:5-76](file://scripts/merge_alerts.py#L5-L76)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

## Dependency Analysis
Claro’s dependency graph reflects clear boundaries between frontend orchestration, processing modules, and external services:

- `app.py` depends on Streamlit, PyDeck, Matplotlib, NumPy, Pandas, and JSON handling.
- `scripts/process_radar.py` depends on NumPy, rasterio, geopandas, and Shapely for raster-vector operations and geospatial math.
- `scripts/process_optical.py` depends on the Google Earth Engine API for cloud-based Sentinel-2 analysis.
- `scripts/merge_alerts.py` depends only on JSON and basic math utilities.
- `standardize_alerts.py` depends on JSON and OS utilities.
- `requirements.txt` declares production dependencies targeting Python 3.11/3.12/3.14 LTS.

```mermaid
graph TB
App["app.py"] --> Streamlit["streamlit"]
App --> PyDeck["pydeck"]
App --> Matplotlib["matplotlib"]
App --> NumPy["numpy"]
App --> Pandas["pandas"]
Radar["scripts/process_radar.py"] --> NumPy
Radar --> Rasterio["rasterio"]
Radar --> GeoPandas["geopandas"]
Radar --> Shapely["shapely"]
Optical["scripts/process_optical.py"] --> EE["earthengine-api"]
Merge["scripts/merge_alerts.py"] --> JSON["json"]
Standardize["standardize_alerts.py"] --> JSON
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/process_optical.py:10-18](file://scripts/process_optical.py#L10-L18)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/process_optical.py:10-18](file://scripts/process_optical.py#L10-L18)

## Performance Considerations
- **Caching Strategy**: The frontend uses mtime-keyed caching to prevent stale GeoJSON reads and reduce redundant I/O.
- **Map Rendering**: PyDeck layers are constructed conditionally; empty datasets skip scatterplot rendering to minimize overhead.
- **Sensor Filtering**: Layer toggles and severity filters reduce dataset size before visualization.
- **Raster Operations**: Radar processing applies strict coherence thresholds and fallback logic to limit false positives and computational load.
- **Cloud Processing**: Optical processing delegates heavy lifting to Google Earth Engine, avoiding local resource constraints.
- **Export Efficiency**: CSV export operates on filtered DataFrames; PDF generation creates single-page advisories per station.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:

- **Missing Dataset Files**: If the resolved alerts path is missing, the app stops with an error instructing users to run processing first. Ensure `data/alerts_jamshoro.geojson`, `data/alerts_dhabeji.geojson`, or `data/alerts_jhimpir.geojson` exists depending on the selected sector.
- **Empty Alert Datasets**: If the GeoJSON contains zero features, the app stops with an error indicating an empty dataset. Re-run processing scripts to populate alerts.
- **Earth Engine Authentication**: If the Earth Engine API is not installed or credentials are missing, the optical module prints a notice and returns without processing. Run in a cloud environment with Earth Engine credentials or install the API locally.
- **File Resolution Fallbacks**: The frontend resolves primary or fallback relative paths, including alternate naming conventions for IPP assets. Verify file names and directory structure.
- **Severity Normalization**: Missing or invalid severity values are normalized to safe defaults; verify upstream processing outputs to ensure correct severity assignment.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [scripts/merge_alerts.py:43-61](file://scripts/merge_alerts.py#L43-L61)

## Conclusion
Claro’s architecture cleanly separates concerns across frontend orchestration, radar processing, optical processing, and data standardization/fusion. The Streamlit interface provides a responsive, zero-truncation flexbox UI with rich inspector functionality, while the backend pipelines deliver robust dual-sensor fusion. External services like Google Earth Engine are integrated only where necessary, preserving performance and modularity. This design enables scalable monitoring of infrastructure corridors and energy assets, supporting actionable insights through unified alert schemas and visual analytics.

[No sources needed since this section summarizes without analyzing specific files]