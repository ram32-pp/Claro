# Development Guide

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [pipeline_runner.ipynb](file://pipeline_runner.ipynb)
- [test_app.py](file://test_app.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [scripts/sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [scripts/verify_app_sectors.py](file://scripts/verify_app_sectors.py)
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
This development guide explains how to contribute to the Claro platform and extend its capabilities for satellite-based infrastructure diagnostics. It covers code style standards, development workflow procedures, testing requirements, notebook-based pipeline execution, debugging techniques for geospatial data, and performance optimization strategies. Concrete examples show how to add new sectors, implement custom alert classifications, and integrate additional satellite sensors. The guide also documents modular architecture patterns, API design principles, and extension mechanisms for third-party integrations.

## Project Structure
Claro is a Streamlit-based interactive dashboard with a modular processing pipeline that ingests vector corridors and raster alerts from Sentinel-1 InSAR and Sentinel-2 optical imagery. The repository includes:
- A Streamlit application for visualization and inspection
- Notebook-based orchestration for experimental workflows
- Standalone scripts for radar and optical processing, merging, auditing, and verification
- Data assets under data/ (GeoJSON corridors and alerts)
- Requirements pinned for production Python environments

```mermaid
graph TB
subgraph "Data Layer"
D1["data/corridor*.geojson"]
D2["data/alerts*.geojson"]
D3["data/radar/*.tif"]
end
subgraph "Processing Scripts"
P1["scripts/process_radar.py"]
P2["scripts/process_optical.py"]
P3["scripts/merge_alerts.py"]
P4["scripts/jhimpir_multispectral_audit.py"]
P5["scripts/sindhorb_analyzer.py"]
P6["scripts/verify_app_sectors.py"]
S1["standardize_alerts.py"]
end
subgraph "Notebook Runner"
N1["pipeline_runner.ipynb"]
end
subgraph "Application"
A1["app.py"]
end
D1 --> P1
D1 --> P2
D3 --> P1
P1 --> P3
P2 --> P3
P3 --> A1
D2 --> A1
P4 --> S1
P4 --> A1
P5 --> A1
P6 --> A1
N1 --> P1
N1 --> P2
N1 --> P3
N1 --> A1
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [scripts/jhimpir_multispectral_audit.py:671-726](file://scripts/jhimpir_multispectral_audit.py#L671-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [pipeline_runner.ipynb:1-295](file://pipeline_runner.ipynb#L1-L295)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Streamlit Dashboard: Provides sector selection, layer filters, severity filtering, KPI cards, map viewport, inspector panel, CSV/PDF export, and telemetry table browsing.
- Radar Processing: APS detrending, LOS-to-vertical conversion, annualization, coherence thresholds, distance-to-centerline checks, and alert generation.
- Optical Processing: Dual-season NDVI persistence filter for woody canopy intrusion within 30m RoW buffer; GEE server-side compositing and vector extraction.
- Alert Merging: Fault-tolerant consolidation of SAR and optical alerts into a unified schema with normalized fields and trend arrays.
- Jhimpir Multispectral Audit: End-to-end pipeline including Earth Engine authentication, corridor sampling, index computation, classification, GeoJSON export, and executive chart generation.
- Dhabeji Analyzer: Automatic file discovery, spatial buffering, raster clipping, phase-to-displacement conversion, stationing, and diagnostic plotting.
- Sector Verification: Validates sector metadata, feature presence, coordinate normalization, and color/severity defaults.

Key responsibilities:
- app.py orchestrates UI, caching, filtering, and exports.
- scripts/* implement sensor-specific analytics and deliverables.
- standardize_alerts.py enriches multispectral outputs with actionable fields.
- pipeline_runner.ipynb provides an experimental, step-by-step workflow.

**Section sources**
- [app.py:237-803](file://app.py#L237-L803)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Architecture Overview
The system follows a modular pipeline architecture:
- Data ingestion: Vector corridors and raster alerts are loaded and validated.
- Sensor processing: Radar and optical pipelines produce standardized alerts.
- Fusion: Alerts are merged and sorted by severity and magnitude.
- Visualization: Streamlit app renders maps, KPIs, inspector details, and exports.

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant NB as "Notebook Runner"
participant Radar as "Radar Pipeline"
participant Optical as "Optical Pipeline"
participant Merge as "Alert Merger"
participant App as "Streamlit App"
Dev->>NB : Execute pipeline_runner.ipynb
NB->>Radar : Run process_radar.py
Radar-->>NB : data/radar_alerts.geojson
NB->>Optical : Run process_optical.py
Optical-->>NB : data/optical_alerts.geojson
NB->>Merge : Run merge_alerts.py
Merge-->>NB : data/alerts.geojson
NB->>App : streamlit run app.py
App->>App : Load sectors, cache, filter, render
```

**Diagram sources**
- [pipeline_runner.ipynb:236-253](file://pipeline_runner.ipynb#L236-L253)
- [scripts/process_radar.py:120-127](file://scripts/process_radar.py#L120-L127)
- [scripts/process_optical.py:117-122](file://scripts/process_optical.py#L117-L122)
- [scripts/merge_alerts.py:78-83](file://scripts/merge_alerts.py#L78-L83)
- [app.py:447-463](file://app.py#L447-L463)

## Detailed Component Analysis

### Streamlit Application (app.py)
Responsibilities:
- Sector catalog configuration and sidebar controls
- File path resolution and mtime-keyed caching
- GeoJSON normalization into DataFrame with derived metrics
- PyDeck map rendering with PathLayer and ScatterplotLayer
- Inspector panel with fused metrics, sparklines, and directives
- CSV and PDF export utilities

Code style and patterns:
- Clear section comments and consistent indentation
- Type hints on utility functions
- Defensive parsing of properties and geometry
- Centralized color mapping based on severity

Extension points:
- Add new sectors via SECTOR_CATALOG entries
- Extend severity logic and default colors
- Introduce new layers or metrics in build_sector_dataframe

```mermaid
flowchart TD
Start(["App Entry"]) --> Resolve["Resolve Corridor & Alerts Paths"]
Resolve --> Load["Load GeoJSON with mtime cache"]
Load --> Normalize["Build Sector DataFrame<br/>Normalize Fields"]
Normalize --> Filter["Apply Layer & Severity Filters"]
Filter --> Map["Render PyDeck Layers"]
Map --> Inspector["Inspector Panel<br/>Metrics + Sparkline"]
Inspector --> Export["CSV / PDF Export"]
Export --> End(["End"])
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-803](file://app.py#L237-L803)

### Radar Processing (scripts/process_radar.py)
Responsibilities:
- Atmospheric Phase Screen removal using planar fit over high-coherence scatterers
- Line-of-Sight to vertical displacement conversion using incidence angle
- Annualization of displacement rates based on baseline days
- Strict persistent scatterer filtering and fallback thresholds
- Distance-to-centerline checks and zone labeling
- Alert generation with trend arrays and recommendations

Algorithm flow:
```mermaid
flowchart TD
RStart(["Radar Entry"]) --> LoadCorridor["Load Corridor GeoJSON"]
LoadCorridor --> ClipDisp["Clip Displacement Raster"]
ClipDisp --> ClipCoh["Clip Coherence Raster"]
ClipCoh --> APS["Remove APS Planar Ramp"]
APS --> Convert["Convert LOS to Vertical<br/>Annualize Rates"]
Convert --> Filter["Filter Persistent Scatterers"]
Filter --> Fallback{"No hits?"}
Fallback --> |Yes| Relaxed["Relax Thresholds"]
Fallback --> |No| Sample["Sample Points"]
Relaxed --> Sample
Sample --> Project["Reproject to WGS84"]
Project --> Classify["Classify Severity<br/>Compute Distances"]
Classify --> Export["Write Alerts GeoJSON"]
Export --> REnd(["Radar Exit"])
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Optical Processing (scripts/process_optical.py)
Responsibilities:
- Earth Engine initialization and authentication
- Corridor ingestion and 30m RoW buffer creation
- Dual-season Sentinel-2 L2A compositing (pre-monsoon and post-monsoon)
- NDVI persistence mask for woody canopy detection
- Vector extraction and alert formatting
- Output to data/optical_alerts.geojson

Workflow:
```mermaid
flowchart TD
OStart(["Optical Entry"]) --> EEInit["Initialize Earth Engine"]
EEInit --> Buffer["Create 30m RoW Buffer"]
Buffer --> Season1["Season 1: Pre-Monsoon Median"]
Season1 --> Season2["Season 2: Post-Monsoon Median"]
Season2 --> NDVIMask["NDVI Persistence Mask"]
NDVIMask --> Vectors["Reduce to Vectors"]
Vectors --> Format["Format Alerts"]
Format --> OEnd(["Export GeoJSON"])
```

**Diagram sources**
- [scripts/process_optical.py:23-31](file://scripts/process_optical.py#L23-L31)
- [scripts/process_optical.py:32-84](file://scripts/process_optical.py#L32-L84)
- [scripts/process_optical.py:86-122](file://scripts/process_optical.py#L86-L122)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Alert Merging (scripts/merge_alerts.py)
Responsibilities:
- Validate and normalize features from SAR and optical feeds
- Default missing fields and generate trend arrays
- Sort alerts by severity and absolute magnitude
- Reassign sequential IDs and write consolidated output

Normalization rules:
- Severity defaults to WARNING if invalid
- Defaults for hazard_type, asset_id, sensor, metric, numeric_val, coherence, dist_to_centerline_m, recommendation
- Trend dates/values generated when absent

```mermaid
flowchart TD
MStart(["Merge Entry"]) --> LoadSAR["Load SAR Alerts"]
LoadSAR --> NormalizeSAR["Validate & Normalize SAR"]
NormalizeSAR --> LoadOPT["Load Optical Alerts"]
LoadOPT --> NormalizeOPT["Validate & Normalize OPT"]
NormalizeOPT --> Sort["Sort by Severity & Magnitude"]
Sort --> ReID["Reassign Sequential IDs"]
ReID --> MEnd(["Write Consolidated GeoJSON"])
```

**Diagram sources**
- [scripts/merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

### Jhimpir Multispectral Audit (scripts/jhimpir_multispectral_audit.py)
Responsibilities:
- Dependency management and Earth Engine authentication
- Corridor asset loading or synthetic generation
- Geodesic stationing at 50m intervals
- Sentinel-2 L2A GEE pipeline with QA60/SCL masking and index computation
- Empirical terrain simulation fallback
- Hazard classification and risk scoring
- GeoJSON export and executive multi-panel chart generation

Pipeline orchestration:
```mermaid
sequenceDiagram
participant Main as "run_jhimpir_multispectral_audit"
participant EE as "Earth Engine"
participant Corridor as "Corridor Asset"
participant Sampling as "50m Stationing"
participant GEE as "Sentinel-2 Pipeline"
participant Sim as "Simulation Fallback"
participant Class as "Classification"
participant Export as "Export GeoJSON & Chart"
Main->>EE : Initialize
Main->>Corridor : Load or Create
Main->>Sampling : Generate Nodes
alt EE Available
Main->>GEE : Execute Multi-Spectral Pipeline
else EE Unavailable
Main->>Sim : Simulate Telemetry
end
Main->>Class : Classify Risks
Main->>Export : Export Deliverables
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:71-126](file://scripts/jhimpir_multispectral_audit.py#L71-L126)
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [scripts/jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)
- [scripts/jhimpir_multispectral_audit.py:671-726](file://scripts/jhimpir_multispectral_audit.py#L671-L726)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)

### Dhabeji Analyzer (scripts/sindhorb_analyzer.py)
Responsibilities:
- Auto-detect GeoJSON and InSAR rasters
- Spatial buffering and raster clipping
- Phase-to-displacement conversion using C-band wavelength
- Route stationing and sorting
- Executive summary and diagnostic plot export

```mermaid
flowchart TD
SStart(["Analyzer Entry"]) --> Discover["Auto-Discover Files"]
Discover --> Buffer["Buffer Corridor 50m"]
Buffer --> Clip["Clip Rasters"]
Clip --> Filter["Filter Noise & Water"]
Filter --> Convert["Phase to Displacement"]
Convert --> Station["Route Stationing"]
Station --> Plot["Generate Diagnostic Plot"]
Plot --> SEnd(["Export Chart"])
```

**Diagram sources**
- [scripts/sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)
- [scripts/sindhorb_analyzer.py:43-62](file://scripts/sindhorb_analyzer.py#L43-L62)
- [scripts/sindhorb_analyzer.py:64-87](file://scripts/sindhorb_analyzer.py#L64-L87)
- [scripts/sindhorb_analyzer.py:92-107](file://scripts/sindhorb_analyzer.py#L92-L107)
- [scripts/sindhorb_analyzer.py:111-148](file://scripts/sindhorb_analyzer.py#L111-L148)

**Section sources**
- [scripts/sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)

### Sector Verification (scripts/verify_app_sectors.py)
Responsibilities:
- Validate sector metadata and file existence
- Ensure non-empty features and correct coordinates
- Normalize severity and color defaults
- Print ranges and mode per sector

Use this script to ensure all sectors are ready before running the app.

**Section sources**
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

### Standardization (standardize_alerts.py)
Responsibilities:
- Enrich multispectral alerts with active critical foundation breaches
- Assign asset IDs, hazard types, severity, colors, and recommendations
- Write standardized GeoJSON for downstream use

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

## Dependency Analysis
External dependencies are defined in requirements.txt and include Streamlit, PyDeck, Matplotlib, Folium, GeoPandas, Rasterio, NumPy, Pandas, Shapely, and Plotly. The notebook runner installs additional packages like earthengine-api for GEE operations.

```mermaid
graph TB
R["requirements.txt"] --> S["streamlit"]
R --> P["pydeck"]
R --> M["matplotlib"]
R --> F["folium"]
R --> GF["geopandas"]
R --> RT["rasterio"]
R --> N["numpy"]
R --> PD["pandas"]
R --> SH["shapely"]
R --> PL["plotly"]
NB["pipeline_runner.ipynb"] --> EE["earthengine-api"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [pipeline_runner.ipynb:10-18](file://pipeline_runner.ipynb#L10-L18)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [pipeline_runner.ipynb:1-295](file://pipeline_runner.ipynb#L1-L295)

## Performance Considerations
- Use mtime-keyed caching for GeoJSON reads to avoid stale data in Streamlit sessions.
- Prefer server-side reductions in GEE (reduceToVectors, reduceRegions) to minimize client-side load.
- Apply strict coherence thresholds and fallbacks to limit false positives and reduce processing time.
- Limit sampled points and use step sampling to control output size.
- Avoid heavy re-renders by minimizing layout changes and using selection callbacks efficiently.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset files: Ensure alerts and corridor GeoJSON exist and are non-empty. The app stops early with clear errors if files are missing.
- Earth Engine authentication failures: The optical and audit pipelines attempt multiple auth flows and fall back to deterministic simulation when unavailable.
- No alerts detected: Relax thresholds in radar and optical pipelines; verify coherence and dispersion thresholds.
- Coordinate mismatches: Ensure vectors are WGS84 and rasters are properly projected before clipping.
- Sector validation failures: Run verify_app_sectors.py to assert paths, features, and defaults.

Debugging techniques:
- Inspect intermediate GeoJSON outputs from radar and optical pipelines.
- Use the Dhabeji analyzer’s diagnostic plot to validate phase-to-displacement conversions.
- Check trend_dates and trend_values presence; merge_alerts generates defaults when absent.
- Validate severity normalization and color defaults in standardize_alerts.py.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:17-31](file://scripts/process_optical.py#L17-L31)
- [scripts/jhimpir_multispectral_audit.py:71-126](file://scripts/jhimpir_multispectral_audit.py#L71-L126)
- [scripts/merge_alerts.py:25-38](file://scripts/merge_alerts.py#L25-L38)
- [scripts/sindhorb_analyzer.py:111-148](file://scripts/sindhorb_analyzer.py#L111-L148)
- [scripts/verify_app_sectors.py:23-63](file://scripts/verify_app_sectors.py#L23-L63)

## Conclusion
Claro’s modular architecture enables scalable satellite-based infrastructure diagnostics. By following the development workflow, adhering to code style standards, and leveraging the provided scripts and notebooks, contributors can add new sectors, implement custom alert classifications, and integrate additional sensors while maintaining robustness and performance.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Code Style Standards
- Use clear section comments and consistent indentation.
- Provide type hints for function parameters and return values where applicable.
- Keep functions focused and small; extract reusable logic into utilities.
- Centralize constants (e.g., thresholds, colors) and document them.
- Validate inputs defensively and provide meaningful error messages.

### Development Workflow Procedures
- Prepare data: Ensure corridor and alerts GeoJSON exist; run verification scripts.
- Process sensors: Execute radar and optical pipelines; merge outputs.
- Validate: Run sector verification to confirm readiness.
- Visualize: Launch Streamlit app and inspect inspector panels and exports.
- Iterate: Adjust thresholds and classifications; regenerate outputs.

### Testing Requirements
- Unit tests for normalization and classification logic in merge_alerts.py and standardize_alerts.py.
- Integration tests for pipeline_runner.ipynb steps to ensure end-to-end data flow.
- UI smoke tests for app.py using minimal datasets and expected KPI outputs.
- Validation tests for sector metadata and coordinate ranges using verify_app_sectors.py.

### Adding New Sectors
- Add a new entry to SECTOR_CATALOG in app.py with corridor and alerts paths and sector type.
- Ensure alerts contain required fields (id, asset_id, severity, lon, lat, corridor_km).
- Run verify_app_sectors.py to validate the new sector.

### Implementing Custom Alert Classifications
- Extend classify_infrastructure_risks in jhimpir_multispectral_audit.py with new rules.
- Update severity mapping and default colors in app.py and standardize_alerts.py.
- Reflect new classifications in merge_alerts.py normalization and sorting.

### Integrating Additional Satellite Sensors
- Create a new processing script following the pattern in process_radar.py or process_optical.py.
- Normalize outputs to the shared alert schema used by merge_alerts.py.
- Update app.py to recognize new sensor tags and layer filters.

### Modular Architecture Patterns
- Separate concerns: ingestion, processing, fusion, visualization.
- Use functional pipelines with explicit inputs/outputs.
- Employ fallback mechanisms for external services (e.g., GEE).

### API Design Principles
- Consistent field names across all alert schemas.
- Defensive parsing and defaulting for missing properties.
- Clear error reporting and logging throughout pipelines.

### Extension Mechanisms for Third-Party Integrations
- Plugin-style processing scripts that conform to the shared alert schema.
- Configuration-driven sector catalogs and layer filters.
- Environment-aware initialization for cloud services (e.g., Earth Engine).

[No sources needed since this section provides general guidance]