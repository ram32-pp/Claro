# Technology Stack

<cite>
**Referenced Files in This Document**
- [requirements.txt](file://requirements.txt)
- [runtime.txt](file://runtime.txt)
- [app.py](file://app.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [scripts/sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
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
This document describes the complete technology stack powering the Claro platform, a satellite-enabled infrastructure diagnostic and visualization system. It explains the primary programming languages, key Python dependencies, deployment runtime, third-party services, and the rationale for each choice. The focus is on how the ecosystem enables cloud-based satellite data processing and interactive geospatial visualization for utility and renewable energy corridors.

## Project Structure
Claro uses a small, focused repository layout:
- Application entry point and UI logic live in the root-level Streamlit app.
- Data science scripts under scripts/ implement satellite telemetry pipelines and analytics.
- Static configuration files define runtime and dependency versions.
- Data assets are stored as GeoJSON and raster files consumed by the application and scripts.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["PyDeck Map Layers"]
A --> C["Matplotlib Charts"]
A --> D["Pandas DataFrames"]
E["Multispectral Audit Script<br/>scripts/jhimpir_multispectral_audit.py"] --> F["Google Earth Engine API"]
E --> G["GeoPandas / Shapely"]
E --> H["Rasterio"]
I["InSAR Analyzer Script<br/>scripts/sindhorb_analyzer.py"] --> J["GeoPandas"]
I --> K["Rasterio"]
L["Runtime & Dependencies<br/>runtime.txt, requirements.txt"] --> A
L --> E
L --> I
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)

## Core Components
- Programming language: Python 3.11+ (primary backend), JavaScript/CSS (Streamlit custom styling).
- Web framework: Streamlit >= 1.35.0 for rapid interactive dashboards.
- Geospatial visualization: PyDeck >= 0.9.0 for GPU-accelerated map layers; Matplotlib for static charts and PDFs.
- Vector processing: GeoPandas >= 0.14.0 with Shapely geometry operations.
- Raster processing: Rasterio >= 1.3.9 for clipping and masking rasters.
- Charting: Plotly >= 5.20.0 for interactive plots; Matplotlib for publication-quality outputs.
- Cloud satellite processing: Google Earth Engine API for Sentinel-2 L2A harmonized analytics.

Rationale:
- Streamlit provides a fast path from Python data workflows to interactive web apps without full-stack engineering overhead.
- PyDeck renders large geospatial datasets efficiently via WebGL, enabling smooth interaction over thousands of points.
- GeoPandas and Shapely provide robust vector geometry handling for corridor buffering, sampling, and spatial joins.
- Rasterio offers efficient GDAL-backed raster I/O for InSAR phase/coherence maps and water masks.
- Plotly complements Matplotlib by adding interactivity where needed, while Matplotlib remains ideal for fixed layouts and PDF generation.
- Google Earth Engine centralizes massive satellite archives and server-side compositing, avoiding local download bottlenecks.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

## Architecture Overview
The platform integrates three main layers:
- Presentation layer: Streamlit app with custom CSS for dark theme, KPI cards, and responsive layout.
- Analytics layer: Python scripts that process vector and raster inputs, optionally leveraging Google Earth Engine for multispectral indices.
- Data layer: Local GeoJSON assets and raster tiles consumed by both the app and scripts.

```mermaid
graph TB
subgraph "Presentation"
S["Streamlit App<br/>app.py"]
CSS["Custom CSS<br/>Inter + JetBrains Mono"]
end
subgraph "Analytics"
PDECK["PyDeck Layers"]
MPL["Matplotlib Charts/PDF"]
GEO["GeoPandas/Shapely"]
RAS["Rasterio"]
EE["Google Earth Engine API"]
end
subgraph "Data"
V["Vector GeoJSON"]
R["Raster GeoTIFF"]
end
S --> PDECK
S --> MPL
S --> GEO
S --> RAS
EE --> GEO
EE --> RAS
V --> S
V --> GEO
R --> RAS
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

## Detailed Component Analysis

### Streamlit Web Framework and Custom Styling
- Role: Provides the interactive dashboard, sidebar controls, caching, and embedding of PyDeck and Matplotlib outputs.
- Styling: Uses embedded CSS to apply Inter and JetBrains Mono fonts, dark background tokens, compact headers, and zero-truncation KPI cards.
- Layout: Wide layout with two-column split for map and inspector panels; session state synchronizes map selection with inspector details.

```mermaid
sequenceDiagram
participant U as "User"
participant ST as "Streamlit App"
participant PD as "PyDeck"
participant MP as "Matplotlib"
participant FS as "File System"
U->>ST : Select sector, filters
ST->>FS : Load GeoJSON alerts/corridor
ST->>ST : Build DataFrame, cache by mtime
ST->>PD : Render PathLayer + ScatterplotLayer
ST->>MP : Generate sparkline chart
PD-->>ST : Selection event
ST-->>U : Updated inspector panel
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)

### PyDeck Geospatial Visualization
- Role: Renders corridor paths and telemetry scatter points with GPU acceleration and interactive tooltips.
- Integration: Built inside Streamlit using pdk.Deck, pdk.ViewState, and pdk.Layer types; selection events update inspector state.

```mermaid
flowchart TD
Start(["Build Deck"]) --> Paths["Extract Corridor Paths"]
Paths --> Layers["Append PathLayer"]
Layers --> Points{"Filtered Alerts?"}
Points --> |Yes| AddScatter["Append ScatterplotLayer"]
Points --> |No| SkipScatter["Skip ScatterplotLayer"]
AddScatter --> View["Configure ViewState"]
SkipScatter --> View
View --> Render["Render st.pydeck_chart"]
Render --> End(["Interactive Map"])
```

**Diagram sources**
- [app.py:572-638](file://app.py#L572-L638)

**Section sources**
- [app.py:572-638](file://app.py#L572-L638)

### GeoPandas and Shapely Vector Processing
- Role: Reads GeoJSON assets, buffers corridors, projects CRS, and prepares geometries for analysis and visualization.
- Usage: Corridor buffering for right-of-way envelopes; coordinate transformations between WGS84 and projected meters; geometry validation and mapping.

```mermaid
flowchart TD
Read["Read GeoJSON"] --> CRS{"CRS == EPSG:4326?"}
CRS --> |No| Project["Project to EPSG:3857"]
CRS --> |Yes| Buffer["Buffer 50m"]
Project --> Buffer
Buffer --> Clip["Clip Rasters by Polygons"]
Clip --> Export["Prepare for Viz/Analysis"]
```

**Diagram sources**
- [scripts/sindhorb_analyzer.py:43-62](file://scripts/sindhorb_analyzer.py#L43-L62)

**Section sources**
- [scripts/sindhorb_analyzer.py:43-62](file://scripts/sindhorb_analyzer.py#L43-L62)

### Rasterio Raster Manipulation
- Role: Opens GeoTIFFs, clips to vector polygons, and extracts arrays for InSAR phase and coherence analysis.
- Workflow: Auto-detects input rasters, validates presence, performs mask operations, and returns clipped arrays with metadata.

```mermaid
flowchart TD
Detect["Auto-detect *_unw_phase.tif and *_corr.tif"] --> Open["Open Raster with Rasterio"]
Open --> Align{"CRS Match?"}
Align --> |No| Reproject["Reproject Polygon to Raster CRS"]
Align --> |Yes| Mask["mask(src, polygon, crop=True)"]
Reproject --> Mask
Mask --> Return["Return Array, Transform, Meta"]
```

**Diagram sources**
- [scripts/sindhorb_analyzer.py:24-62](file://scripts/sindhorb_analyzer.py#L24-L62)

**Section sources**
- [scripts/sindhorb_analyzer.py:24-62](file://scripts/sindhorb_analyzer.py#L24-L62)

### Google Earth Engine API Integration
- Role: Executes server-side Sentinel-2 L2A harmonized pipeline including cloud/shadow masking, multiband index compositing (NDWI, NDMI, NDVI, NDBI), and region sampling along corridors.
- Authentication: Supports existing credentials, Colab native auth, or interactive prompts; falls back to deterministic simulation when unavailable.

```mermaid
sequenceDiagram
participant Script as "Audit Script"
participant EE as "Earth Engine API"
participant Store as "Local Assets"
Script->>Script : Initialize EE (env/project/colab/auth)
Script->>Store : Load or synthesize corridor LineString
Script->>EE : Buffer corridor, mask images, compute indices
EE-->>Script : Sampled features per station
Script->>Script : Merge indices into nodes, export results
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [scripts/jhimpir_multispectral_audit.py:256-379](file://scripts/jhimpir_multispectral_audit.py#L256-L379)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [scripts/jhimpir_multispectral_audit.py:256-379](file://scripts/jhimpir_multispectral_audit.py#L256-L379)

### Matplotlib for Static Charts and PDF Generation
- Role: Produces sparklines, executive reports, and multi-panel audit charts with consistent dark-mode design tokens.
- Use cases: Per-station time-series sparklines; single-page advisory PDFs; multi-panel spectral profiles.

```mermaid
flowchart TD
Start(["Generate Report"]) --> Figure["Create Figure with Dark Theme"]
Figure --> Axes["Add Text, Lines, Plots"]
Axes --> Save["Save BytesIO as PDF or PNG"]
Save --> End(["Deliverable"])
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)
- [scripts/jhimpir_multispectral_audit.py:537-554](file://scripts/jhimpir_multispectral_audit.py#L537-L554)

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [scripts/jhimpir_multispectral_audit.py:537-554](file://scripts/jhimpir_multispectral_audit.py#L537-L554)

### Version Compatibility Matrix
- Python: 3.11 (specified runtime); requirements target 3.11/3.12/3.14 LTS.
- Streamlit: >= 1.35.0
- PyDeck: >= 0.9.0
- Matplotlib: >= 3.8.0
- Folium: >= 0.16.0
- streamlit-folium: >= 0.20.0
- Plotly: >= 5.20.0
- GeoPandas: >= 0.14.0
- Rasterio: >= 1.3.9
- NumPy: >= 1.26.0
- Pandas: >= 2.2.0
- Shapely: >= 2.0.0
- Google Earth Engine API: Optional; installed dynamically by audit script when available.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)

### Deployment Runtime Specifications
- Runtime: python-3.11 specified in runtime file.
- Dependencies: Declared in requirements.txt; audit script can install missing packages at runtime for environments like Colab.
- Third-party services:
  - Google Earth Engine API for cloud-based satellite imagery processing.
  - Carto basemap provider through Streamlit’s default map integration (no external token required in current configuration).

**Section sources**
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)
- [app.py:608-615](file://app.py#L608-L615)

### Third-Party Service Dependencies
- Google Earth Engine API:
  - Used for Sentinel-2 L2A harmonized processing, cloud/shadow masking, and index computation.
  - Supports multiple initialization strategies: project-scoped, Colab-native, or interactive authentication.
- Basemap Provider:
  - Streamlit’s default Carto provider is used; no explicit Mapbox token required in current setup.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [scripts/jhimpir_multispectral_audit.py:256-379](file://scripts/jhimpir_multispectral_audit.py#L256-L379)
- [app.py:608-615](file://app.py#L608-L615)

## Dependency Analysis
The following diagram shows core import relationships across the application and scripts.

```mermaid
graph LR
APP["app.py"] --> STREAMLIT["streamlit"]
APP --> PYDECK["pydeck"]
APP --> MPL["matplotlib"]
APP --> PANDAS["pandas"]
AUDIT["scripts/jhimpir_multispectral_audit.py"] --> EE["earthengine-api"]
AUDIT --> GEOPANDAS["geopandas"]
AUDIT --> SHAPELY["shapely"]
AUDIT --> RASTERIO["rasterio"]
AUDIT --> MPL2["matplotlib"]
AUDIT --> NUMPY["numpy"]
ANALYZER["scripts/sindhorb_analyzer.py"] --> GEOPANDAS
ANALYZER --> RASTERIO
ANALYZER --> MPL3["matplotlib"]
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

## Performance Considerations
- Caching: Streamlit’s cache_data decorators prevent redundant GeoJSON reads and DataFrame builds by keying on file modification times.
- Rendering: PyDeck leverages WebGL for scalable map rendering; avoid heavy client-side computations in tooltips.
- Raster I/O: Rasterio’s mask operation is efficient for clipping; ensure CRS alignment before masking to avoid reprojection overhead.
- Charting: Reuse Matplotlib figures and close them after use to free memory; prefer vector PDFs for crisp output.
- GEE: Prefer server-side reductions and sampling to minimize payload sizes; handle null values gracefully.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing datasets:
  - The app checks for alert files and stops with an error if absent; ensure processing steps have generated required GeoJSON assets.
- Empty datasets:
  - If alerts contain zero features, the app halts; verify upstream processing and data integrity.
- Earth Engine availability:
  - If earthengine-api is not present, the audit script proceeds in synthetic mode; install the package or configure credentials for real GEE execution.
- Basemap rendering:
  - Using Streamlit’s default Carto provider avoids Mapbox token issues; do not inject raw style URLs without proper tokens.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/jhimpir_multispectral_audit.py:60-66](file://scripts/jhimpir_multispectral_audit.py#L60-L66)
- [app.py:608-615](file://app.py#L608-L615)

## Conclusion
Claro’s technology stack centers on Python 3.11+, Streamlit for rapid UI development, PyDeck for high-performance geospatial visualization, and robust geospatial libraries (GeoPandas, Shapely, Rasterio) for vector and raster processing. Plotly and Matplotlib complement each other for interactive and static outputs. Google Earth Engine integration enables scalable, cloud-based satellite analytics, while the runtime and dependency specifications ensure reproducibility across environments. Together, these components deliver a cohesive platform for satellite-driven infrastructure diagnostics and actionable insights.

[No sources needed since this section summarizes without analyzing specific files]