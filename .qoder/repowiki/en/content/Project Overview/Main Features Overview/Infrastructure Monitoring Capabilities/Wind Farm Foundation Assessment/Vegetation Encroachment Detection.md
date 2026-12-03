# Vegetation Encroachment Detection

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [data/corridor.geojson](file://data/corridor.geojson)
- [data/alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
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
This document explains the vegetation encroachment detection system for wind farm right-of-way (RoW) boundaries using Sentinel-2 MSI imagery and a dual-season phenological analysis methodology. The system distinguishes seasonal agricultural changes from persistent woody canopy growth that threatens turbine foundations by combining multi-temporal NDVI thresholds, buffer zone calculations around infrastructure centerlines, and automated intrusion identification within 30m proximity zones. It also integrates with optical processing pipelines, multi-temporal vegetation index analysis, and seasonal baseline establishment to generate actionable alerts and support maintenance scheduling and field operations coordination.

## Project Structure
The repository implements a dual-sensor fusion platform:
- Optical pipeline: Dual-season Sentinel-2 L2A MSI processing for NDVI-based vegetation persistence detection within RoW buffers.
- Radar pipeline: InSAR displacement and coherence filtering for geotechnical risk assessment.
- Alert standardization and merging: Normalizes sensor outputs into a unified schema and sorts by severity and magnitude.
- Interactive dashboard: Streamlit UI for visualization, inspection, and export of executive advisories.

```mermaid
graph TB
subgraph "Data Inputs"
COR["Corridor GeoJSON<br/>data/corridor.geojson"]
OPT_ALERTS["Optical Alerts<br/>data/optical_alerts.geojson"]
RADAR_ALERTS["Radar Alerts<br/>data/radar_alerts.geojson"]
end
subgraph "Processing Pipelines"
OPT["Optical Pipeline<br/>scripts/process_optical.py"]
RAD["Radar Pipeline<br/>scripts/process_radar.py"]
MERGE["Alert Merger<br/>scripts/merge_alerts.py"]
STD["Standardizer<br/>standardize_alerts.py"]
end
subgraph "Dashboard & Outputs"
APP["Streamlit App<br/>app.py"]
ALERTS_STD["Standardized Alerts<br/>data/alerts_jhimpir.geojson"]
end
COR --> OPT
COR --> RAD
OPT --> MERGE
RAD --> MERGE
MERGE --> APP
STD --> ALERTS_STD
ALERTS_STD --> APP
```

**Diagram sources**
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)
- [data/corridor.geojson:1-200](file://data/corridor.geojson#L1-L200)
- [data/alerts_jhimpir.geojson:1-200](file://data/alerts_jhimpir.geojson#L1-L200)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)
- [data/corridor.geojson:1-200](file://data/corridor.geojson#L1-L200)
- [data/alerts_jhimpir.geojson:1-200](file://data/alerts_jhimpir.geojson#L1-L200)

## Core Components
- Dual-season optical engine: Computes NDVI composites for pre-monsoon and post-monsoon seasons, applies persistence thresholds to identify perennial woody canopy within 30m RoW buffers, and generates alerts with severity classification.
- Radar engine: Performs atmospheric phase screen removal, LOS-to-vertical decomposition, and strict persistent scatterer filtering to detect subsidence near infrastructure.
- Alert merger and standardizer: Normalizes heterogeneous sensor outputs into a unified schema, assigns IDs, fills missing fields, and sorts features by severity and metric magnitude.
- Dashboard: Loads standardized alerts, filters by sensor layers and severity, visualizes telemetry on a map, and exports CSV/PDF advisories.

Key responsibilities:
- Optical pipeline: Multi-temporal NDVI thresholding, buffer zone calculation, vectorization, alert formatting.
- Radar pipeline: APS detrending, vertical rate computation, distance-to-centerline filtering, severity assignment.
- Merge/standardize: Schema normalization, trend injection, sorting, and output generation.
- App: Data ingestion, caching, KPI display, interactive inspector, PDF advisory generation.

**Section sources**
- [scripts/process_optical.py:14-121](file://scripts/process_optical.py#L14-L121)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/merge_alerts.py:5-83](file://scripts/merge_alerts.py#L5-L83)
- [standardize_alerts.py:17-92](file://standardize_alerts.py#L17-L92)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:488-551](file://app.py#L488-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The system fuses optical and radar data streams into a unified alert dataset consumed by the dashboard. Optical processing uses Google Earth Engine to compute NDVI composites across two seasons and apply persistence conditions; radar processing performs local raster operations for displacement and coherence filtering. Merging consolidates both feeds into a single FeatureCollection with normalized properties.

```mermaid
sequenceDiagram
participant User as "Operator"
participant Opt as "Optical Pipeline"
participant GEE as "Google Earth Engine"
participant Rad as "Radar Pipeline"
participant Merge as "Alert Merger"
participant App as "Streamlit App"
User->>Opt : Run optical pipeline
Opt->>GEE : Initialize EE, query S2 L2A, filter clouds
GEE-->>Opt : Seasonal NDVI composites
Opt->>Opt : Compute NDVI_DRY/NDVI_WET, apply thresholds
Opt->>Opt : Buffer corridor 30m, vectorize clusters
Opt->>Merge : Export optical alerts (GeoJSON)
User->>Rad : Run radar pipeline
Rad->>Rad : Load corridor, mask rasters, remove APS ramp
Rad->>Rad : Convert LOS to vertical rates, filter scatterers
Rad->>Merge : Export radar alerts (GeoJSON)
Merge->>Merge : Normalize schema, inject trends, sort
Merge-->>App : Unified alerts (GeoJSON)
App->>App : Cache data, build DataFrame, filter layers/severity
App-->>User : Map + Inspector + Export PDF/CSV
```

**Diagram sources**
- [scripts/process_optical.py:23-121](file://scripts/process_optical.py#L23-L121)
- [scripts/process_radar.py:29-127](file://scripts/process_radar.py#L29-L127)
- [scripts/merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:488-551](file://app.py#L488-L551)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Dual-Season Phenological Analysis (Optical Pipeline)
The optical pipeline implements a dual-season phenological persistence filter using Sentinel-2 L2A MSI imagery:
- Seasonal windows: Pre-monsoon peak arid summer (April–June) and post-monsoon maximum biomass surge (August–October).
- NDVI composites: Median composites per season are computed over the buffered corridor area.
- Persistence condition: Requires NDVI_dry >= 0.35 (persistent green foliage during drought) AND NDVI_wet >= 0.45 to classify areas as perennial woody canopy.
- Buffer zone: A 30-meter statutory RoW buffer is created around the corridor LineString.
- Vectorization: Persistent clusters are reduced to vectors at 10m scale, centroids extracted, and limited to top results.
- Severity: Mean NDVI > 0.60 yields CRITICAL; otherwise WARNING.
- Recommendations: Urgent clearance dispatch for CRITICAL; routine trimming for WARNING.

```mermaid
flowchart TD
Start(["Start Optical Pipeline"]) --> InitEE["Initialize Google Earth Engine"]
InitEE --> LoadCorridor["Load Corridor GeoJSON"]
LoadCorridor --> Buffer["Create 30m RoW Buffer"]
Buffer --> SeasonDry["Query S2 L2A Pre-Monsoon (Apr-Jun)<br/>Filter Cloud < 15%"]
SeasonDry --> SeasonWet["Query S2 L2A Post-Monsoon (Aug-Oct)<br/>Filter Cloud < 15%"]
SeasonWet --> NDVI["Compute NDVI_DRY and NDVI_WET"]
NDVI --> Threshold{"NDVI_DRY >= 0.35 AND NDVI_WET >= 0.45?"}
Threshold --> |Yes| Mask["Self-mask persistent woody canopy"]
Threshold --> |No| Skip["Skip pixel"]
Mask --> Vectorize["Reduce to Vectors (scale=10, centroid)"]
Vectorize --> Format["Format Alerts (severity, metric, recommendation)"]
Format --> Export["Export GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:23-121](file://scripts/process_optical.py#L23-L121)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Buffer Zone Calculations and Proximity Filtering
- Optical: 30m buffer around the corridor LineString defines the statutory RoW where vegetation intrusion is assessed.
- Radar: 60m buffer around the centerline is used to extract displacement and coherence rasters; alerts are filtered to points within 60m, with inner core (<=30m) labeled distinctly.
- Distance metrics: Distances to centerline are computed in UTM and converted back to WGS84 for output.

```mermaid
flowchart TD
Start(["Buffer Zone Setup"]) --> LoadCorr["Load Corridor Geometry"]
LoadCorr --> Buffer30["Buffer 30m for Optical RoW"]
LoadCorr --> Buffer60["Buffer 60m for Radar Extraction"]
Buffer30 --> OptMask["Clip S2 Imagery to 30m Buffer"]
Buffer60 --> RasterMask["Mask Displacement/Coherence Rasters"]
RasterMask --> DistCalc["Compute Distance to Centerline"]
DistCalc --> FilterDist{"Distance <= 60m?"}
FilterDist --> |Yes| Keep["Keep Point"]
FilterDist --> |No| Drop["Drop Point"]
Keep --> Label["Label Inner Core (<=30m) vs Outer Zone (30-60m)"]
Label --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:32-41](file://scripts/process_optical.py#L32-L41)
- [scripts/process_radar.py:31-43](file://scripts/process_radar.py#L31-L43)
- [scripts/process_radar.py:66-80](file://scripts/process_radar.py#L66-L80)

**Section sources**
- [scripts/process_optical.py:32-41](file://scripts/process_optical.py#L32-L41)
- [scripts/process_radar.py:31-43](file://scripts/process_radar.py#L31-L43)
- [scripts/process_radar.py:66-80](file://scripts/process_radar.py#L66-L80)

### NDVI Thresholding Algorithms for Vegetation Density Assessment
- Seasonal NDVI composites are computed using Sentinel-2 bands B8 (NIR) and B4 (Red).
- Persistence thresholds:
  - NDVI_dry >= 0.35 indicates foliage retained during arid conditions.
  - NDVI_wet >= 0.45 indicates robust biomass during peak growth.
- Combined condition isolates perennial woody canopy while excluding seasonal crops that drop below bare soil NDVI (< 0.20) after harvest.
- Severity mapping: Mean NDVI > 0.60 triggers CRITICAL alerts; otherwise WARNING.

```mermaid
flowchart TD
Start(["NDVI Thresholding"]) --> CalcDry["Compute NDVI_DRY"]
CalcDry --> CalcWet["Compute NDVI_WET"]
CalcWet --> ApplyThresh{"NDVI_DRY >= 0.35 AND NDVI_WET >= 0.45?"}
ApplyThresh --> |Yes| Classify["Classify as Woody Canopy"]
ApplyThresh --> |No| Exclude["Exclude Seasonal Crops"]
Classify --> MeanNDVI["Compute Mean NDVI per Cluster"]
MeanNDVI --> Severity{"Mean NDVI > 0.60?"}
Severity --> |Yes| Critical["Set Severity = CRITICAL"]
Severity --> |No| Warning["Set Severity = WARNING"]
Critical --> Output["Output Alert"]
Warning --> Output
Output --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:67-75](file://scripts/process_optical.py#L67-L75)
- [scripts/process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)

**Section sources**
- [scripts/process_optical.py:67-75](file://scripts/process_optical.py#L67-L75)
- [scripts/process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)

### Automated Vegetation Intrusion Identification Within 30m Proximity Zones
- The system identifies persistent woody canopy clusters within the 30m RoW buffer and converts them to vector centroids.
- Each alert includes hazard type, severity, metric (mean NDVI), numeric value, coherence placeholder, buffer zone label, sensor metadata, date detected, trend type, and recommendation.
- Top results are limited to prevent excessive feature counts.

```mermaid
flowchart TD
Start(["Intrusion Identification"]) --> Vectorize["Vectorize Persistent Clusters"]
Vectorize --> Centroids["Extract Centroids"]
Centroids --> Limit["Limit Features (Top N)"]
Limit --> Format["Attach Properties (hazard_type, severity, metric, etc.)"]
Format --> Export["Write GeoJSON"]
Export --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

**Section sources**
- [scripts/process_optical.py:76-115](file://scripts/process_optical.py#L76-L115)

### Integration with Optical Processing Pipelines and Multi-Temporal Analysis
- The optical pipeline integrates with Google Earth Engine for server-side processing of Sentinel-2 L2A Harmonized imagery.
- Multi-temporal analysis leverages two seasonal windows to establish baselines and detect persistent growth patterns.
- Cloud filtering ensures high-quality composites by restricting cloudy pixel percentages.

```mermaid
sequenceDiagram
participant Pipeline as "Optical Pipeline"
participant GEE as "Google Earth Engine"
participant S2 as "Sentinel-2 L2A"
Pipeline->>GEE : Initialize project credentials
GEE-->>Pipeline : Session ready
Pipeline->>S2 : Query pre-monsoon collection (Apr-Jun)
S2-->>Pipeline : ImageCollection
Pipeline->>S2 : Query post-monsoon collection (Aug-Oct)
S2-->>Pipeline : ImageCollection
Pipeline->>GEE : Compute median composites and NDVI
GEE-->>Pipeline : NDVI images
Pipeline->>Pipeline : Apply thresholds and vectorize
```

**Diagram sources**
- [scripts/process_optical.py:23-75](file://scripts/process_optical.py#L23-L75)

**Section sources**
- [scripts/process_optical.py:23-75](file://scripts/process_optical.py#L23-L75)

### Seasonal Baseline Establishment
- Baselines are established by computing median NDVI composites for each season within the buffered corridor area.
- These baselines enable comparison against current observations to distinguish seasonal fluctuations from persistent growth.

```mermaid
flowchart TD
Start(["Baseline Establishment"]) --> CollectDry["Collect Pre-Monsoon Images"]
CollectDry --> CompositeDry["Compute Median NDVI_DRY"]
CompositeDry --> CollectWet["Collect Post-Monsoon Images"]
CollectWet --> CompositeWet["Compute Median NDVI_WET"]
CompositeWet --> Store["Store Seasonal Baselines"]
Store --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:45-69](file://scripts/process_optical.py#L45-L69)

**Section sources**
- [scripts/process_optical.py:45-69](file://scripts/process_optical.py#L45-L69)

### Practical Examples: Alert Generation, Maintenance Scheduling, and Field Coordination
- Alert generation: Optical alerts include hazard type “Right-of-Way Vegetation Intrusion,” severity based on mean NDVI, and recommendations for urgent or routine vegetation management.
- Maintenance scheduling: WARNING alerts suggest quarterly trimming; CRITICAL alerts trigger immediate dispatch for pruning near conductors.
- Field coordination: The dashboard supports exporting CSV work orders and PDF executive advisories, enabling teams to plan site visits and coordinate vegetation clearance crews.

```mermaid
sequenceDiagram
participant Ops as "Field Operations"
participant App as "Streamlit App"
participant Export as "Export Functions"
Ops->>App : Select sector and severity filters
App->>App : Build DataFrame, filter layers
App->>Export : Generate CSV queue
Export-->>Ops : WorkOrders file
App->>Export : Generate PDF advisory
Export-->>Ops : Advisory PDF
Ops->>Ops : Schedule crew dispatch / routine trimming
```

**Diagram sources**
- [app.py:768-788](file://app.py#L768-L788)
- [scripts/process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)

**Section sources**
- [app.py:768-788](file://app.py#L768-L788)
- [scripts/process_optical.py:86-104](file://scripts/process_optical.py#L86-L104)

### False Positive Reduction Techniques and Seasonal Variation Handling
- Cloud filtering: Restricting cloudy pixel percentage reduces false detections due to cloud shadows.
- Persistence thresholds: Requiring both dry and wet season NDVI thresholds avoids misclassifying seasonal crops as woody canopy.
- Coherence filtering (radar): Strict persistent scatterer thresholds reduce noise from low-coherence pixels.
- Distance filtering: Only points within defined buffers are considered, minimizing off-corridor detections.

```mermaid
flowchart TD
Start(["False Positive Reduction"]) --> CloudFilter["Cloud Percentage Filter"]
CloudFilter --> PersistThresh["Dual-Season NDVI Persistence"]
PersistThresh --> CohFilter["Coherence Threshold (Radar)"]
CohFilter --> DistFilter["Distance-to-Centerline Filter"]
DistFilter --> Validate["Validate Alerts"]
Validate --> End(["End"])
```

**Diagram sources**
- [scripts/process_optical.py:47-65](file://scripts/process_optical.py#L47-L65)
- [scripts/process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)

**Section sources**
- [scripts/process_optical.py:47-65](file://scripts/process_optical.py#L47-L65)
- [scripts/process_radar.py:56-63](file://scripts/process_radar.py#L56-L63)

## Dependency Analysis
The system depends on:
- Geospatial libraries: geopandas, shapely, rasterio for vector and raster operations.
- Visualization: streamlit, pydeck, matplotlib for interactive dashboards and plots.
- Earth Engine integration: earthengine-api for server-side Sentinel-2 processing.
- Data formats: GeoJSON for alerts and corridors.

```mermaid
graph TB
REQ["requirements.txt"]
STREAM["streamlit"]
PYDECK["pydeck"]
MPL["matplotlib"]
FOLIUM["folium"]
PLOTLY["plotly"]
GEOPANDAS["geopandas"]
RASTERIO["rasterio"]
NUMPY["numpy"]
PANDAS["pandas"]
SHAPELY["shapely"]
REQ --> STREAM
REQ --> PYDECK
REQ --> MPL
REQ --> FOLIUM
REQ --> PLOTLY
REQ --> GEOPANDAS
REQ --> RASTERIO
REQ --> NUMPY
REQ --> PANDAS
REQ --> SHAPELY
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Server-side processing: Using Google Earth Engine for image compositing and NDVI computation reduces local computational load.
- Scale and sampling: Vectorization at 10m scale balances detail and performance; limiting features prevents large datasets.
- Caching: Streamlit cache_data keys by file mtime to avoid stale reads and improve responsiveness.
- Filtering: Early filtering by sensor layers and severity reduces rendering overhead in the dashboard.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing datasets: The app checks for required files and stops with an error if absent; ensure processing scripts have run successfully.
- Empty datasets: If the alerts dataset contains zero features, the app halts; verify pipeline outputs and thresholds.
- Earth Engine authentication: The optical pipeline attempts initialization and interactive auth; ensure credentials are configured.
- Sensor layer toggles: Ensure at least one sensor layer is selected; otherwise, no alerts will be displayed.

**Section sources**
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:465-476](file://app.py#L465-L476)
- [scripts/process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)

## Conclusion
The vegetation encroachment detection system combines dual-season Sentinel-2 NDVI analysis with rigorous thresholding and buffer zone calculations to identify persistent woody canopy growth threatening wind farm infrastructure. Integrated with radar-based geotechnical assessments and a unified alert schema, the platform enables proactive maintenance scheduling, efficient field coordination, and robust false positive reduction through seasonal baselines and multi-temporal validation.

[No sources needed since this section summarizes without analyzing specific files]