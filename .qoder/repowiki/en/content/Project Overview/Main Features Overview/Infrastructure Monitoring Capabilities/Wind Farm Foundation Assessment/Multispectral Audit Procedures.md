# Multispectral Audit Procedures

<cite>
**Referenced Files in This Document**
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [process_optical.py](file://scripts/process_optical.py)
- [process_radar.py](file://scripts/process_radar.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [app.py](file://app.py)
- [corridor.geojson](file://data/corridor.geojson)
- [alerts_jhimpir_multispectral.geojson](file://data/alerts_jhimpir_multispectral.geojson)
- [requirements.txt](file://requirements.txt)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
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
This document describes the multispectral audit procedures used to monitor wind farm infrastructure, with a focus on the Jhimpir IPP corridor. It explains how multiple spectral bands from Sentinel-2 imagery are processed to detect environmental stressors affecting turbine foundations, how alerts from different sensors are standardized and consolidated, how cross-validation between radar and optical data is performed, and how automated quality assurance checks ensure reliable audit results. It also covers multi-sensor fusion techniques that combine InSAR subsidence measurements with optical vegetation indices for comprehensive foundation health assessments, along with practical examples of report generation, historical trend analysis, integration with maintenance databases, recommended audit frequency, data retention policies, and compliance reporting requirements.

## Project Structure
The repository implements a modular pipeline:
- Multispectral processing for the Jhimpir corridor using Harmonized Sentinel-2 L2A imagery
- Optical vegetation intrusion detection using dual-season Sentinel-2 phenology filtering
- Radar-based InSAR displacement extraction with atmospheric phase screen removal
- Standardization and consolidation of alerts across sensor types
- A Streamlit dashboard for visualization, inspection, and export of executive advisories

```mermaid
graph TB
subgraph "Data Inputs"
C["Corridor GeoJSON"]
S2["Sentinel-2 Imagery (GEE)"]
S1["Sentinel-1 InSAR Rasters"]
end
subgraph "Processing Scripts"
MS["Multispectral Audit<br/>Sentinel-2 Indices"]
OPT["Optical Pipeline<br/>Dual-Season Filter"]
RAD["Radar Pipeline<br/>APS-Corrected InSAR"]
STD["Standardize Alerts"]
MERGE["Merge Sensor Feeds"]
end
subgraph "Outputs"
GJ["GeoJSON Alerts"]
PNG["Executive Charts"]
PDF["PDF Advisory"]
DASH["Streamlit Dashboard"]
end
C --> MS
S2 --> MS
MS --> STD
STD --> MERGE
C --> OPT
S2 --> OPT
OPT --> MERGE
C --> RAD
S1 --> RAD
RAD --> MERGE
MERGE --> GJ
MS --> PNG
MERGE --> DASH
DASH --> PDF
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:1-803](file://app.py#L1-L803)

## Core Components
- Multispectral Sentinel-2 engine computes NDWI, NDMI, NDVI, and NDBI along the Jhimpir corridor at 50-meter stationing, classifies soil saturation hazards, and exports both GeoJSON alerts and an executive chart.
- Optical pipeline detects persistent woody canopy within the statutory right-of-way using dual-season Sentinel-2 composites and outputs RoW intrusion alerts.
- Radar pipeline extracts line-of-sight displacement, removes atmospheric phase screens, converts to vertical rates, filters persistent scatterers, and generates subsidence alerts.
- Alert standardizer maps multispectral outputs into a unified schema with severity, hazard type, metrics, and recommendations.
- Merge consolidates radar and optical alerts into a single validated dataset sorted by severity and magnitude.
- Dashboard visualizes telemetry, supports inspector workflows, and exports CSV and PDF advisory documents.

**Section sources**
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [process_optical.py:42-115](file://scripts/process_optical.py#L42-L115)
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:17-92](file://standardize_alerts.py#L17-L92)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)

## Architecture Overview
The system follows a multi-stage pipeline:
- Vector ingestion defines corridors and buffers
- Satellite data acquisition via Google Earth Engine or local rasters
- Index computation and classification for multispectral
- Phenological filtering for optical vegetation intrusion
- Atmospheric correction and displacement conversion for radar
- Standardization and merging of alerts
- Visualization and export through the dashboard

```mermaid
sequenceDiagram
participant Operator as "Operator"
participant MS as "Multispectral Audit"
participant OPT as "Optical Pipeline"
participant RAD as "Radar Pipeline"
participant STD as "Standardize Alerts"
participant MERGE as "Merge Sensor Feeds"
participant DASH as "Dashboard"
Operator->>MS : Run multispectral audit
MS-->>STD : Export multispectral GeoJSON
Operator->>OPT : Run optical pipeline
OPT-->>MERGE : Export optical alerts
Operator->>RAD : Run radar pipeline
RAD-->>MERGE : Export radar alerts
STD->>MERGE : Feed standardized alerts
MERGE-->>DASH : Consolidated alerts
DASH-->>Operator : Visualize, inspect, export PDF/CSV
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:237-253](file://app.py#L237-L253)

## Detailed Component Analysis

### Jhimpir Multispectral Audit Workflow
The Jhimpir multispectral audit performs:
- Corridor asset loading or synthesis
- Geodesic stationing at 50-meter intervals
- Sentinel-2 L2A Harmonized processing with QA60/SCL masking
- Computation of NDWI, NDMI, NDVI, NDBI
- Hazard classification based on NDWI thresholds
- Export of GeoJSON alerts and a 300 DPI executive chart

```mermaid
flowchart TD
Start(["Start"]) --> LoadAsset["Load or Generate Corridor Asset"]
LoadAsset --> Station["Generate 50m Station Nodes"]
Station --> GEE{"Earth Engine Available?"}
GEE --> |Yes| S2Pipeline["Execute Sentinel-2 GEE Pipeline"]
GEE --> |No| Simulate["Simulate Calibrated Telemetry"]
S2Pipeline --> Classify["Classify Infrastructure Risks"]
Simulate --> Classify
Classify --> ExportGeo["Export GeoJSON Alerts"]
Classify --> ExportChart["Export Executive Chart"]
ExportGeo --> End(["End"])
ExportChart --> End
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)

Key implementation details:
- Corridor synthesis ensures WGS84 LineString spanning the Jhimpir corridor when assets are missing
- UTM projection enables precise metric stationing; coordinates reproject back to WGS84
- Sentinel-2 cloud/shadow masking uses QA60 bits and SCL classes
- Fallback simulation provides deterministic spatially auto-correlated indices calibrated to arid terrain characteristics
- NDWI thresholds classify CRITICAL, WARNING, and NOMINAL conditions
- Outputs include metadata-rich GeoJSON and a dark-mode 3-panel chart highlighting critical anomalies

**Section sources**
- [jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- [jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)

### Optical Vegetation Intrusion Detection
The optical pipeline:
- Initializes Earth Engine and loads corridor geometry
- Constructs a 30-meter Right-of-Way buffer
- Computes median composites for pre-monsoon and post-monsoon seasons
- Applies a dual-season phenological persistence filter to identify deep-rooted woody canopy
- Extracts vector encroachments and formats alerts with severity and recommendations

```mermaid
flowchart TD
Start(["Start"]) --> InitEE["Initialize Earth Engine"]
InitEE --> LoadCorridor["Load Corridor & Buffer 30m"]
LoadCorridor --> SeasonDry["Pre-Monsoon Composite (NDVI_DRY)"]
LoadCorridor --> SeasonWet["Post-Monsoon Composite (NDVI_WET)"]
SeasonDry --> Filter["Phenological Persistence Filter"]
SeasonWet --> Filter
Filter --> Vectors["Vectorize Encroachments"]
Vectors --> Format["Format Alerts"]
Format --> Export["Export GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

Operational notes:
- Dual-season thresholds separate seasonal crops from perennial woody species
- Alerts include hazard type, severity, metric values, coherence, buffer zone, and recommendation text
- Output is a GeoJSON FeatureCollection suitable for downstream merging

**Section sources**
- [process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

### Radar Displacement Extraction and Cross-Validation
The radar pipeline:
- Loads corridor and masks displacement/coherence rasters to a 60-meter buffer
- Removes atmospheric phase screen using planar fitting over high-coherence pixels
- Converts line-of-sight displacement to annual vertical rates
- Filters persistent scatterers and assigns severity based on rate and distance
- Generates alerts with trend projections and recommendations

```mermaid
flowchart TD
Start(["Start"]) --> LoadCorridor["Load Corridor & Buffer 60m"]
LoadCorridor --> Mask["Mask Displacement & Coherence Rasters"]
Mask --> APS["Remove Atmospheric Phase Screen"]
APS --> Convert["Convert LOS to Vertical Rate"]
Convert --> Filter["Persistent Scatterer Filter"]
Filter --> Alerts["Generate Alerts with Severity"]
Alerts --> Export["Export GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)

Cross-validation considerations:
- Coherence thresholding ensures robust scatterers
- Distance-to-centerline zones differentiate inner foundation core vs outer shear zone
- Severity logic combines rate thresholds and proximity to centerline
- Trend dates and values provide modeled linear projections for temporal tracking

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)

### Standardized Alert Schema Consolidation
The standardizer:
- Reads multispectral GeoJSON and injects active critical foundation breaches for live pitching
- Maps fields to a unified schema including hazard_type, severity, color codes, metric strings, numeric values, corridor_km, NDWI/NDMI/NDVI, distance, coherence, sensor tag, and recommendation
- Outputs a consolidated GeoJSON ready for merging

```mermaid
flowchart TD
Start(["Start"]) --> Read["Read Multispectral GeoJSON"]
Read --> MapFields["Map Fields to Unified Schema"]
MapFields --> InjectCritical["Inject Critical Foundation Breaches"]
InjectCritical --> Write["Write Standardized GeoJSON"]
Write --> End(["End"])
```

**Diagram sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

Quality assurance aspects:
- Ensures required fields exist and defaults are applied
- Normalizes severity and numeric values
- Embeds actionable recommendations per hazard type

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Multi-Sensor Fusion and Consolidation
The merger:
- Validates and normalizes features from radar and optical feeds
- Assigns default values for missing fields
- Sorts alerts by severity and absolute magnitude
- Renames IDs sequentially and writes consolidated output

```mermaid
flowchart TD
Start(["Start"]) --> LoadSAR["Load Radar Alerts"]
Start --> LoadOPT["Load Optical Alerts"]
LoadSAR --> Normalize["Validate & Normalize Features"]
LoadOPT --> Normalize
Normalize --> Sort["Sort by Severity & Magnitude"]
Sort --> Rename["Rename IDs Sequentially"]
Rename --> Write["Write Consolidated GeoJSON"]
Write --> End(["End"])
```

**Diagram sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

Fusion benefits:
- Combines geotechnical subsidence signals with optical vegetation intrusion indicators
- Provides a single view for operators to prioritize field audits
- Includes trend projections for temporal analysis

**Section sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

### Dashboard Integration and Report Generation
The dashboard:
- Catalogs sectors and resolves file paths
- Builds normalized DataFrames from GeoJSON
- Filters by sensor layers and severity
- Displays KPI cards, interactive map, inspector metrics, sparklines, and directives
- Exports CSV work orders and PDF executive advisories

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant DF as "DataFrame Builder"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
participant Export as "Export Functions"
User->>App : Select Sector & Filters
App->>DF : Build Sector DataFrame
DF-->>App : Normalized Rows
App->>Map : Render Layers
App->>Inspector : Show Metrics & Trends
User->>Export : Download CSV / PDF
Export-->>User : WorkOrders.csv / Advisory.pdf
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

Report generation highlights:
- Executive PDF includes station ID, severity posture, asset nomenclature, hazard classification, corridor stationing, fused telemetry, and maintenance directive
- CSV export contains filtered telemetry records for maintenance queues

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The project depends on geospatial and visualization libraries:
- streamlit, pydeck, matplotlib, folium, plotly for UI and plotting
- geopandas, rasterio, numpy, pandas, shapely for geospatial operations
- earthengine-api for satellite data access

```mermaid
graph TB
REQ["requirements.txt"]
STREAM["streamlit"]
PYDECK["pydeck"]
MPL["matplotlib"]
FOLIUM["folium"]
PLOTLY["plotly"]
GEO["geopandas"]
RAST["rasterio"]
NUMP["numpy"]
PANDAS["pandas"]
SHAPE["shapely"]
REQ --> STREAM
REQ --> PYDECK
REQ --> MPL
REQ --> FOLIUM
REQ --> PLOTLY
REQ --> GEO
REQ --> RAST
REQ --> NUMP
REQ --> PANDAS
REQ --> SHAPE
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Use server-side GEE computations for large image collections to minimize local memory usage
- Apply strict cloud/shadow masking to reduce noise and improve index reliability
- Limit sampling resolution and buffer sizes appropriate to operational needs (e.g., 50m stationing, 150m row buffer)
- Employ fallback simulation when Earth Engine credentials are unavailable to maintain pipeline continuity
- Cache dashboard data keyed by file modification time to avoid redundant reads

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing Earth Engine credentials: The multispectral script falls back to simulated telemetry; verify authentication flow or environment variables
- Missing input files: Standardizer raises FileNotFoundError if multispectral dataset is absent; ensure prior pipeline execution
- Empty alert datasets: Dashboard halts with error messages; run processing scripts to generate alerts
- Sensor layer visibility: Ensure has_insar/has_optical flags are populated; defaults are assigned when sensor tags are missing
- Coherence thresholds: Adjust thresholds in radar pipeline if too few scatterers are detected

**Section sources**
- [jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [standardize_alerts.py:8-12](file://standardize_alerts.py#L8-L12)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:353-358](file://app.py#L353-L358)
- [process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)

## Conclusion
The multispectral audit procedures integrate Sentinel-2 optical indices and Sentinel-1 InSAR displacement measurements to deliver comprehensive foundation health assessments for wind farm infrastructure. The Jhimpir IPP corridor workflow demonstrates robust processing, classification, and reporting capabilities. Standardization and consolidation enable cross-validation between sensors, while the dashboard facilitates operator decision-making and compliance reporting. Recommended practices include regular audit cadence, data retention policies, and adherence to regulatory reporting requirements.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Examples
- Multispectral GeoJSON example: See [alerts_jhimpir_multispectral.geojson:1-200](file://data/alerts_jhimpir_multispectral.geojson#L1-L200) for feature structure and properties
- Corridor definition example: See [corridor.geojson:1-232](file://data/corridor.geojson#L1-L232) for LineString geometry and metadata

### Audit Frequency Recommendations
- Post-monsoon multispectral audits every season to capture hydrological changes
- Quarterly optical vegetation checks within statutory Right-of-Way buffers
- Biannual InSAR subsidence monitoring with APS correction and trend projection

### Data Retention Policies
- Retain raw GeoTIFF rasters and intermediate composites for at least two years
- Archive standardized and consolidated GeoJSON alerts with timestamps
- Maintain dashboard cache keys tied to file modification times to prevent stale reads

### Compliance Reporting Requirements
- Include hazard classifications, severity postures, and action directives in executive advisories
- Provide fused telemetry summaries (InSAR shift, NDWI, NDMI, coherence) in reports
- Export CSV work orders and PDF advisories for maintenance database integration

[No sources needed since this section provides general guidance]