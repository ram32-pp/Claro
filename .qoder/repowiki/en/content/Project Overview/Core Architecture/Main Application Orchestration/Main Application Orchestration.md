# Main Application Orchestration

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [pipeline_runner.ipynb](file://pipeline_runner.ipynb)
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
This document explains the main application orchestration layer of the Claro platform, centered on `app.py`. It is a Streamlit-based enterprise dashboard that coordinates:

- Data ingestion from GeoJSON alert and corridor datasets
- Processing pipeline execution through normalized DataFrame construction
- Visualization rendering using PyDeck for geospatial telemetry and Matplotlib for inspector sparklines
- Zero-truncation flexbox UI design with custom CSS for an enterprise dark theme
- Dual-sensor fusion coordination between Sentinel-1 InSAR and Sentinel-2 optical data streams
- File resolution with fallback paths and modification time-based caching to prevent stale reads

The orchestrator exposes sector switching, severity filtering, interactive map-inspector synchronization, CSV export, and PDF advisory generation.

## Project Structure
At runtime, `app.py` is the single-page Streamlit application. Supporting scripts produce or merge dual-sensor alert datasets consumed by the dashboard.

```mermaid
graph TB
A["app.py<br/>Streamlit Orchestrator"] --> B["data/alerts.geojson<br/>Fused Alerts"]
A --> C["data/corridor_*.geojson<br/>Sector Corridors"]
D["scripts/merge_alerts.py<br/>Dual-Sensor Merge"] --> B
E["standardize_alerts.py<br/>Alert Standardization"] --> B
F["scripts/process_radar.py<br/>InSAR Radar Processing"] --> D
G["pipeline_runner.ipynb<br/>Pipeline Execution Notebook"] --> D
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:63-91](file://standardize_alerts.py#L63-L91)
- [scripts/process_radar.py:29-31](file://scripts/process_radar.py#L29-L31)
- [pipeline_runner.ipynb:212-247](file://pipeline_runner.ipynb#L212-L247)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
The orchestration layer is organized into six logical phases inside `app.py`:

| Phase | Responsibility | Key Implementation Points |
|---|---|---|
| Page Configuration and Dark Theme | Sets Streamlit page layout and injects enterprise dark CSS | Wide layout, transparent header, subdued sidebar, zero-truncation KPI cards, inspector metric bars |
| Sector Catalog and Sidebar Controls | Defines monitoring sectors and user controls | Sector selector, InSAR/Optical layer toggles, severity multiselect, ROI slider |
| Data Ingestion and Caching | Resolves dataset paths and caches GeoJSON loads | Fallback path resolution, mtime-keyed cache keys |
| DataFrame Normalization | Converts GeoJSON features into inspection-ready rows | Severity normalization, sensor flags, default coherence and offset values |
| Map and Inspector Rendering | Renders PyDeck layers and inspector metrics | ScatterplotLayer, PathLayer, selection sync, sparkline plots |
| Export and Advisory Generation | Produces CSV work orders and PDF advisories | Vector PDF memo with fused telemetry fields |

**Section sources**
- [app.py:16-24](file://app.py#L16-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-408](file://app.py#L304-L408)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:793-803](file://app.py#L793-L803)

## Architecture Overview
The application follows a linear Streamlit rerun model with explicit state synchronization between the map viewport and the inspector panel.

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit Runtime"
participant App as "app.py Orchestrator"
participant FS as "Filesystem"
participant Cache as "Streamlit Cache"
participant Deck as "PyDeck Renderer"
participant Inspector as "Inspector Panel"
User->>Streamlit : Open Dashboard
Streamlit->>App : Execute app.py top-level script
App->>FS : Resolve corridor and alerts paths
FS-->>App : Resolved file paths or None
App->>Cache : Load GeoJSON with mtime key
Cache-->>App : Parsed GeoJSON objects
App->>App : Build normalized DataFrame
App->>Deck : Render map layers
Deck-->>Streamlit : Selection event
Streamlit->>App : Rerun with selected object
App->>Inspector : Update selected station row
Inspector-->>User : Show fused metrics and directive
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:558-648](file://app.py#L558-L648)

## Detailed Component Analysis

### Streamlit-Based Dashboard Architecture
The dashboard uses a wide layout with a persistent sidebar and a two-column main area:

- Sidebar contains sector selection, layer filters, severity filters, and ROI simulation inputs
- Left column renders the geospatial telemetry viewport
- Right column renders the fused structural/geotechnical telemetry inspector
- Bottom expandable table provides browseable telemetry records

```mermaid
flowchart TD
Start(["Streamlit Rerun"]) --> Config["Set Page Config & Inject Dark CSS"]
Config --> Sidebar["Build Sidebar Controls"]
Sidebar --> Resolve["Resolve Dataset Paths"]
Resolve --> Load["Load GeoJSON with MTime Cache"]
Load --> Normalize["Normalize Features to DataFrame"]
Normalize --> Filter["Apply Layer & Severity Filters"]
Filter --> Map["Render PyDeck Layers"]
Map --> Inspector["Render Inspector Metrics"]
Inspector --> Export["CSV & PDF Export"]
Export --> End(["Interactive Session"])
```

**Diagram sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:255-300](file://app.py#L255-L300)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-788](file://app.py#L558-L788)

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:255-300](file://app.py#L255-L300)
- [app.py:558-788](file://app.py#L558-L788)

### Session State Management
Session state is used to persist the selected station per sector across reruns:

- A sector-scoped session key stores the selected station ID
- Default selection prioritizes CRITICAL stations when available
- Map selection updates the session state directly
- Inspector dropdown reads and writes the same session key

```mermaid
stateDiagram-v2
[*] --> Initialize
Initialize --> DefaultSelection : "First run or missing key"
DefaultSelection --> ActiveSession : "Store selected station"
ActiveSession --> MapClickUpdate : "Map selection event"
MapClickUpdate --> ActiveSession : "Write session state"
ActiveSession --> InspectorChange : "Dropdown change"
InspectorChange --> ActiveSession : "Write session state"
```

**Diagram sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-679](file://app.py#L667-L679)

**Section sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-679](file://app.py#L667-L679)

### Sector Catalog System
The sector catalog maps human-readable sector names to corridor and alert file paths plus a sector type:

- Utility sectors represent grid infrastructure corridors
- IPP sectors represent wind plant asset corridors
- The catalog drives sidebar defaults and dynamic KPI labels

```mermaid
classDiagram
class SectorCatalog {
+string name
+string corridor
+string alerts
+string type
}
class JamshoroSector {
+corridor = "data/corridor_jamshoro.geojson"
+alerts = "data/alerts_jamshoro.geojson"
+type = "utility"
}
class DhabejiSector {
+corridor = "data/corridor_dhabeji.geojson"
+alerts = "data/alerts_dhabeji.geojson"
+type = "utility"
}
class JhimpirSector {
+corridor = "data/jhimpir_ipp_asset.geojson"
+alerts = "data/alerts_jhimpir.geojson"
+type = "ipp"
}
SectorCatalog <|-- JamshoroSector
SectorCatalog <|-- DhabejiSector
SectorCatalog <|-- JhimpirSector
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)

### Dynamic UI Component Generation
Dynamic UI components include:

- Zero-truncation KPI cards rendered via HTML/CSS flex containers
- Inspector metric bar combining four fused telemetry units
- Right-of-way offset gauge with percentage fill
- Sparkline plot generated with Matplotlib
- Action buttons for CSV export and PDF advisory download

```mermaid
flowchart TD
KPI["Generate KPI Cards"] --> MetricsBar["Build Inspector Metric Bar"]
MetricsBar --> Gauge["Compute RoW Offset Gauge"]
Gauge --> Sparkline["Plot Time-Series Sparkline"]
Sparkline --> Actions["Render Export Buttons"]
```

**Diagram sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:720-732](file://app.py#L720-L732)
- [app.py:734-757](file://app.py#L734-L757)
- [app.py:767-788](file://app.py#L767-L788)

**Section sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)
- [app.py:693-788](file://app.py#L693-L788)

### Zero-Truncation Flexbox Design Pattern and Enterprise Dark Theme
The custom CSS enforces:

- Full-width content container with reduced padding
- Dark background and light text color scheme
- Transparent header preserving sidebar toggle visibility
- Hidden default Streamlit chrome elements
- Customized sidebar background and border
- Zero-truncation KPI cards using flexbox columns and nowrap constraints
- Inspector metric bar using flexbox distribution with borders between units
- Consistent badge styling for severity levels
- Directive box styling for maintenance action directives
- Styled form controls and action buttons

```mermaid
flowchart TD
Theme["Enterprise Dark Theme"] --> Layout["Wide Layout & Header Overrides"]
Layout --> Cards["Zero-Truncation Flexbox KPI Cards"]
Cards --> InspectorBar["Inspector 4-Metric Flex Bar"]
InspectorBar --> Controls["Styled Form Controls & Buttons"]
```

**Diagram sources**
- [app.py:26-232](file://app.py#L26-L232)

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)

### Dual-Sensor Fusion Coordination
Claro coordinates Sentinel-1 InSAR and Sentinel-2 optical processing through standardized alert schemas and merged outputs:

- Radar processing extracts displacement and coherence from raster inputs
- Optical processing contributes NDWI and NDMI indices
- Merge logic normalizes schema, assigns severity, and sorts by criticality
- The dashboard interprets sensor metadata to enable layer filtering and fused metrics

```mermaid
sequenceDiagram
participant Radar as "Radar Pipeline"
participant Optical as "Optical Pipeline"
participant Merger as "Merge Script"
participant App as "Dashboard"
Radar->>Merger : Radar alerts with displacement & coherence
Optical->>Merger : Optical alerts with NDWI/NDMI
Merger->>Merger : Normalize schema & assign severity
Merger-->>App : Fused alerts GeoJSON
App->>App : Parse sensor flags & build DataFrame
App-->>User : Layer-filtered fused visualization
```

**Diagram sources**
- [scripts/process_radar.py:29-31](file://scripts/process_radar.py#L29-L31)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:63-91](file://standardize_alerts.py#L63-L91)
- [app.py:353-385](file://app.py#L353-L385)

**Section sources**
- [scripts/process_radar.py:29-31](file://scripts/process_radar.py#L29-L31)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:63-91](file://standardize_alerts.py#L63-L91)
- [app.py:353-385](file://app.py#L353-L385)

### Practical Examples

#### Sector Switching
- Select a different sector from the sidebar
- The catalog resolves new corridor and alert paths
- The dashboard rebuilds the DataFrame and resets the selected station if needed

```mermaid
flowchart TD
Select["Select New Sector"] --> Resolve["Resolve New Paths"]
Resolve --> Reload["Reload Cached GeoJSON"]
Reload --> Rebuild["Rebuild DataFrame"]
Rebuild --> Reset["Reset Selected Station"]
Reset --> Render["Re-render Map & Inspector"]
```

**Diagram sources**
- [app.py:262-270](file://app.py#L262-L270)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:560-566](file://app.py#L560-L566)

#### Alert Filtering
- Toggle Sentinel-1 InSAR and Sentinel-2 Optical layers
- Apply severity multiselect filter
- Empty selection hides all rows unless fallback behavior is applied

```mermaid
flowchart TD
Start["Apply Filters"] --> LayerMask["Build Layer Mask"]
LayerMask --> SeverityFilter["Apply Severity Filter"]
SeverityFilter --> Result{"Any Rows?"}
Result --> |Yes| Display["Display Filtered DataFrame"]
Result --> |No| Hide["Hide Map Scatterplot"]
```

**Diagram sources**
- [app.py:465-476](file://app.py#L465-L476)

#### Interactive Map-Inspector Synchronization
- Click a scatterpoint on the map
- The selected object ID updates session state
- The inspector refreshes to show the corresponding station row

```mermaid
sequenceDiagram
participant Map as "PyDeck Map"
participant State as "Session State"
participant Inspector as "Inspector Panel"
Map->>State : Write selected station ID
State-->>Inspector : Read selected station ID
Inspector->>Inspector : Fetch station row & render metrics
```

**Diagram sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-681](file://app.py#L667-L681)

**Section sources**
- [app.py:262-270](file://app.py#L262-L270)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-681](file://app.py#L667-L681)

### File Resolution Mechanism and Modification Time-Based Caching
The file resolution strategy supports multiple fallback locations and validates non-empty files:

- Primary path
- Basename only
- Relative path under `data`
- Typo correction for `jhimpir_ipp_asset` to `jhimpir_iip_asset`

Caching uses Streamlit’s `st.cache_data` with modification time keys:

- GeoJSON loading is cached by file path and mtime
- DataFrame building is cached by alerts path, mtime, and sector type
- This prevents stale reads when datasets are updated without restarting the app

```mermaid
flowchart TD
Input["Input Filepath"] --> Candidates["Generate Candidate Paths"]
Candidates --> Validate{"Exists & Non-Empty?"}
Validate --> |Yes| ReturnPath["Return Resolved Path"]
Validate --> |No| NextCandidate["Try Next Candidate"]
NextCandidate --> Candidates
ReturnPath --> CacheKey["Create MTime Cache Key"]
CacheKey --> Load["Load GeoJSON"]
Load --> Normalize["Normalize to DataFrame"]
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:447-459](file://app.py#L447-L459)

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:447-459](file://app.py#L447-L459)

## Dependency Analysis
The application depends on Streamlit for UI orchestration, PyDeck for geospatial rendering, Matplotlib for sparklines, and Pandas/NumPy for data manipulation. Supporting scripts depend on rasterio, geopandas, and shapely for radar processing and schema merging.

```mermaid
graph LR
App["app.py"] --> Streamlit["streamlit"]
App --> PyDeck["pydeck"]
App --> Matplotlib["matplotlib"]
App --> Pandas["pandas"]
App --> NumPy["numpy"]
Radar["scripts/process_radar.py"] --> Rasterio["rasterio"]
Radar --> GeoPandas["geopandas"]
Radar --> Shapely["shapely"]
Merge["scripts/merge_alerts.py"] --> JSON["json"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/merge_alerts.py:1-3](file://scripts/merge_alerts.py#L1-L3)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/merge_alerts.py:1-3](file://scripts/merge_alerts.py#L1-L3)

## Performance Considerations
- Use mtime-keyed caching to avoid unnecessary recomputation when datasets change
- Keep filtered DataFrames small by applying layer and severity masks early
- Prefer vector PDF generation for executive advisories instead of heavy image exports
- Avoid excessive re-renders by relying on Streamlit’s selection callback and session state
- Limit chart sizes and close Matplotlib figures promptly to free memory

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:

| Issue | Symptom | Resolution |
|---|---|---|
| Missing dataset file | Error message indicating missing alerts file | Run processing pipelines to generate required GeoJSON files |
| Empty alert dataset | Error stating zero alert features | Verify input GeoJSON contains valid features |
| Stale cached data | Old alerts displayed after update | Ensure file modification time changes; clear Streamlit cache if necessary |
| Map selection not updating inspector | Inspector remains on previous station | Confirm selection mode is enabled and session state key matches sector |
| Basemap appears black | Raw Mapbox style URL passed to Carto provider | Use default Carto dark basemap without raw style URL |
| Sector path typo | Sector fails to resolve | Rely on fallback path correction from `jhimpir_ipp_asset` to `jhimpir_iip_asset` |

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:608-616](file://app.py#L608-L616)
- [app.py:304-315](file://app.py#L304-L315)

## Conclusion
`app.py` serves as the central orchestrator for the Claro platform, integrating data ingestion, dual-sensor fusion, visualization, and export capabilities within a Streamlit dashboard. Its architecture emphasizes robust file resolution, efficient caching, responsive session state management, and a zero-truncation flexbox design tailored for enterprise operations. The dual-sensor coordination between Sentinel-1 InSAR and Sentinel-2 optical pipelines ensures comprehensive infrastructure diagnostics, while practical UI patterns support sector switching, alert filtering, and interactive map-inspector synchronization.

[No sources needed since this section summarizes without analyzing specific files]