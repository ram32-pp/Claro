# Infrastructure Monitoring Capabilities

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [jhimpir_ipp_asset.geojson](file://data/jhimpir_ipp_asset.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
- [.streamlit/config.toml](file://.streamlit/config.toml)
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
This document explains the infrastructure monitoring capabilities of the Claro platform, focusing on its multi-sector monitoring system for:
- Utility grid corridors with a 60-meter geotechnical envelope
- Wind farm foundations with a 150-meter structural envelope
- Substation assessment with dynamic sector switching

It documents the sector catalog configuration, corridor geometry processing, buffer zone calculations, asset-specific monitoring parameters, automated hazard classification, and zero-truncation UI design principles that optimize viewport utilization for large-scale infrastructure monitoring scenarios.

## Project Structure
The repository implements a Streamlit-based interactive dashboard plus offline processing scripts for radar and optical satellite data. The main application loads GeoJSON corridor geometries and alert features, normalizes them into a DataFrame, renders an interactive map, and provides a telemetry inspector with exportable outputs.

```mermaid
graph TB
User["Operator"] --> App["Claro Streamlit Application<br/>app.py"]
App --> SectorCatalog["Sector Catalog<br/>SECTOR_CATALOG"]
SectorCatalog --> CorridorJamshoro["Corridor: Jamshoro-Karachi 500kV<br/>data/corridor_jamshoro.geojson"]
SectorCatalog --> CorridorDhabeji["Corridor: Dhabeji-Bin Qasim 132kV Grid<br/>data/corridor_dhabeji.geojson"]
SectorCatalog --> CorridorJhimpir["Corridor: Jhimpir 50MW Wind IPP<br/>data/jhimpir_ipp_asset.geojson"]
App --> AlertsJamshoro["Alerts: Jamshoro<br/>data/alerts_jamshoro.geojson"]
App --> AlertsJhimpir["Alerts: Jhimpir Wind<br/>data/alerts_jhimpir.geojson"]
App --> MapLayer["PyDeck Map Layer<br/>Path + Scatterplot"]
App --> Inspector["Inspector Panel<br/>Metrics + Trend + Directive"]
App --> ExportCSV["Export CSV Queue"]
App --> ExportPDF["Executive Advisory PDF"]
RadarScript["Radar Processing<br/>scripts/process_radar.py"] --> AlertsJamshoro
OpticalScript["Optical Processing<br/>scripts/process_optical.py"] --> AlertsJamshoro
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Multi-sector monitoring catalog: Defines three sectors with corridor and alerts file mappings, plus sector type (utility or IPP).
- Data ingestion and normalization: Loads GeoJSON files, resolves fallback paths, and builds a normalized DataFrame with standardized fields such as severity, coordinates, coherence, offset distance, and recommendation text.
- Geospatial visualization: Renders corridor paths and scatterplot points using PyDeck, with automatic zoom and centering based on alert bounds.
- Inspector panel: Displays fused metrics (InSAR shift, NDWI soil saturation, NDMI stress, coherence), right-of-way offset gauge, time-series sparkline, maintenance directive, and export actions.
- Offline processing pipelines:
  - Radar pipeline: APS-corrected InSAR displacement extraction within a 60m buffer, LOS-to-vertical conversion, persistent scatterer filtering, and automated severity assignment.
  - Optical pipeline: Dual-season Sentinel-2 phenological woody canopy detection within a 30m Right-of-Way buffer to identify vegetation intrusion.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

## Architecture Overview
The Claro platform integrates satellite-derived telemetry with a zero-truncation UI to support large-scale infrastructure monitoring across multiple sectors.

```mermaid
sequenceDiagram
participant Operator as "Operator"
participant App as "Claro app.py"
participant Catalog as "Sector Catalog"
participant Loader as "GeoJSON Loader"
participant Mapper as "PyDeck Renderer"
participant Inspector as "Inspector Panel"
participant Radar as "Radar Pipeline"
participant Optical as "Optical Pipeline"
Operator->>App : Select monitoring sector
App->>Catalog : Resolve corridor + alerts paths
Catalog-->>App : Sector info (type, files)
App->>Loader : Load corridor + alerts GeoJSON
Loader-->>App : Normalized DataFrame
App->>Mapper : Render PathLayer + ScatterplotLayer
Mapper-->>Operator : Interactive map viewport
Operator->>Mapper : Click station scatterer
Mapper-->>App : Selected station ID
App->>Inspector : Populate metrics + trend + directive
Radar-->>App : Alerts with severity + offsets
Optical-->>App : Alerts with NDVI/NDWI indices
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)

## Detailed Component Analysis

### Sector Catalog Configuration
The sector catalog defines three monitoring sectors:
- Jamshoro-Karachi 500kV Line (utility)
- Dhabeji-Bin Qasim 132kV Grid (utility)
- Jhimpir 50MW Wind Corridor (IPP)

Each entry maps to a corridor GeoJSON and an alerts GeoJSON, and sets the sector type used to adjust KPI labels, default coherence, and envelope sizing.

```mermaid
classDiagram
class SectorCatalog {
+string name
+string corridor
+string alerts
+string type
}
class JamshoroSector {
+name = "Sector 1 : Jamshoro-Karachi 500kV Line"
+corridor = "data/corridor_jamshoro.geojson"
+alerts = "data/alerts_jamshoro.geojson"
+type = "utility"
}
class DhabejiSector {
+name = "Sector 2 : Dhabeji-Bin Qasim 132kV Grid"
+corridor = "data/corridor_dhabeji.geojson"
+alerts = "data/alerts_dhabeji.geojson"
+type = "utility"
}
class JhimpirSector {
+name = "Sector 3 : Jhimpir 50MW Wind Corridor (IPP)"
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

### Corridor Geometry Processing and Buffer Zone Calculations
- Utility grid corridors use a 60-meter geotechnical envelope around the centerline. The radar pipeline buffers the corridor by 60 meters, masks raster data, applies atmospheric phase screen removal, converts line-of-sight displacement to vertical rates, filters persistent scatterers, and assigns severity based on subsidence rate and proximity to the centerline.
- Wind farm foundations use a 150-meter structural envelope. The application adjusts the right-of-way offset gauge maximum to 150 meters for IPP sectors and uses higher default coherence values for wind assets.
- Optical processing constructs a 30-meter statutory Right-of-Way buffer around the corridor and performs dual-season Sentinel-2 analysis to detect persistent woody canopy encroachment.

```mermaid
flowchart TD
Start(["Load Corridor GeoJSON"]) --> Buffer60["Buffer Centerline by 60m<br/>(Utility Geotech Envelope)"]
Buffer60 --> MaskRaster["Mask Raster Datasets<br/>(Displacement + Coherence)"]
MaskRaster --> APSRemoval["Remove Planar Atmospheric Phase Screen"]
APSRemoval --> LOSConv["Convert LOS to Vertical Rate"]
LOSConv --> FilterPS["Filter Persistent Scatterers<br/>(Coherence Thresholds)"]
FilterPS --> Proximity["Compute Distance to Centerline"]
Proximity --> Severity{"Severity Rules"}
Severity --> |Critical| AssignCrit["Assign CRITICAL"]
Severity --> |Warning| AssignWarn["Assign WARNING"]
AssignCrit --> Output["Generate Alert Feature"]
AssignWarn --> Output
Output --> End(["Export Alerts GeoJSON"])
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:720-732](file://app.py#L720-L732)
- [process_optical.py:32-40](file://scripts/process_optical.py#L32-L40)

### Asset-Specific Monitoring Parameters
- Utility grid corridors:
  - Default coherence is tuned for utility assets.
  - Hazard types include subgrade ground subsidence.
  - Recommendations emphasize pile-cap tilt and soil grouting audits near transmission towers.
- Wind farm foundations (IPP):
  - Default coherence is higher to reflect different surface conditions.
  - Hazard types include subgrade moisture accumulation and foundation scour/tie-beam shifts.
  - Recommendations focus on pad dewatering and structural audits at turbine pads.

```mermaid
flowchart TD
SectorType{"Sector Type?"}
SectorType --> |Utility| UtilityParams["Default coherence ~0.72<br/>Hazard: Subsidence<br/>Recommendation: Pile-cap audit"]
SectorType --> |IPP| IPPParams["Default coherence ~0.78<br/>Hazard: Moisture / Scour<br/>Recommendation: Pad dewatering & audit"]
UtilityParams --> Display["Display KPIs & Inspector Metrics"]
IPPParams --> Display
```

**Diagram sources**
- [app.py:362-386](file://app.py#L362-L386)
- [app.py:501-551](file://app.py#L501-L551)

**Section sources**
- [app.py:362-386](file://app.py#L362-L386)
- [app.py:501-551](file://app.py#L501-L551)

### Automated Hazard Classification Based on Proximity
The radar pipeline assigns severity based on both annual LOS subsidence rate and distance to the corridor centerline:
- Critical if severe subsidence occurs close to the centerline or exceeds a high threshold.
- Warning otherwise.

```mermaid
flowchart TD
Input["LOS Rate + Distance to Centerline"] --> RuleCheck{"Severe Rate AND Close Offset?"}
RuleCheck --> |Yes| Critical["CRITICAL"]
RuleCheck --> |No| Warning["WARNING"]
Critical --> Label["Zone Label: Inner Foundation Core or Outer Shear Zone"]
Warning --> Label
Label --> Alert["Alert Feature with Recommendation"]
```

**Diagram sources**
- [process_radar.py:79-81](file://scripts/process_radar.py#L79-L81)

**Section sources**
- [process_radar.py:79-81](file://scripts/process_radar.py#L79-L81)

### Zero-Truncation UI Design Principles
The application maximizes usable viewport area through:
- Wide layout and reduced header/sidebar chrome
- Custom CSS to hide default Streamlit controls and expand sidebar toggle visibility
- Flexbox-based KPI cards and inspector metric bars with clamp-based font scaling
- Stretch-rendered PyDeck map and inspector panels
- Minimal padding and compact typography to avoid truncating long labels and values

```mermaid
graph TB
Theme[".streamlit/config.toml<br/>Dark theme + custom colors"]
CSS["Custom CSS Overrides<br/>Zero-truncation flexbox"]
Layout["Wide Layout + Compact Controls"]
Map["PyDeck Map Stretch Rendering"]
Inspector["Inspector Metrics Bar + Gauge"]
Theme --> CSS
CSS --> Layout
Layout --> Map
Layout --> Inspector
```

**Diagram sources**
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:693-732](file://app.py#L693-L732)

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:693-732](file://app.py#L693-L732)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Practical Workflows

#### Transmission Line Corridor Monitoring Workflow
1. Select Jamshoro-Karachi 500kV Line from the sector dropdown.
2. Enable Sentinel-1 InSAR and/or Sentinel-2 Optical layers.
3. Apply severity filters (CRITICAL, WARNING, NOMINAL).
4. Inspect the map viewport showing corridor path and scatterplot points.
5. Click a station to view fused metrics, right-of-way offset gauge, trend sparkline, and maintenance directive.
6. Export CSV work orders or download a single-page executive advisory PDF.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "app.py"
participant Map as "PyDeck Map"
participant Inspector as "Inspector"
User->>App : Select Jamshoro sector
App->>Map : Render corridor + alerts
User->>Map : Click station
Map-->>App : Station ID
App->>Inspector : Show metrics + directive
User->>App : Download PDF advisory
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

#### Wind Turbine Foundation Assessment Protocol
1. Select Jhimpir 50MW Wind Corridor (IPP).
2. Review KPIs for turbine track span, foundation breaches within the 150m envelope, peak NDWI moisture, and plant risk posture.
3. Inspect stations for subgrade moisture accumulation or critical foundation scour indicators.
4. Follow recommendations for pad dewatering and structural audits.
5. Export CSV queue and download advisory PDFs per station.

```mermaid
flowchart TD
Select["Select Jhimpir IPP Sector"] --> KPIs["Review KPIs<br/>Track Span / Breaches / Moisture / Risk"]
KPIs --> Inspect["Inspect Stations<br/>Moisture / Scour Indicators"]
Inspect --> Actions["Actions: Dewatering / Structural Audit"]
Actions --> Export["Export CSV + PDF Advisory"]
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The application depends on Streamlit, PyDeck, Matplotlib, Folium, Plotly, GeoPandas, Rasterio, NumPy, Pandas, and Shapely. The radar pipeline uses Rasterio and GeoPandas to mask and process satellite rasters; the optical pipeline uses Google Earth Engine via the earthengine-api.

```mermaid
graph TB
App["app.py"] --> Streamlit["streamlit"]
App --> PyDeck["pydeck"]
App --> Matplotlib["matplotlib"]
Scripts["Processing Scripts"] --> GeoPandas["geopandas"]
Scripts --> Rasterio["rasterio"]
Scripts --> NumPy["numpy"]
Scripts --> Pandas["pandas"]
Scripts --> Shapely["shapely"]
Optical["process_optical.py"] --> EE["earthengine-api"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [process_optical.py:1-21](file://scripts/process_optical.py#L1-L21)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [process_optical.py:1-21](file://scripts/process_optical.py#L1-L21)

## Performance Considerations
- Caching: GeoJSON loading and DataFrame building are cached by mtime to prevent stale reads and reduce recomputation.
- Filtering: Sensor layer and severity filters reduce dataset size before rendering, improving interactivity.
- Zoom logic: Automatic zoom level selection based on coordinate span avoids over-zooming or under-zooming large corridors.
- Visualization: PyDeck layers are configured with pickable scatterplots and auto-highlighting for responsive inspection.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing datasets: If the selected sector’s alerts file is missing, the app displays an error and stops execution. Ensure processing scripts have generated the required GeoJSON files.
- Empty datasets: If the alerts GeoJSON contains zero features, the app reports an empty dataset and stops. Re-run the relevant processing pipeline.
- File resolution: The app attempts multiple candidate paths and a fallback filename variant for the Jhimpir IPP asset. Verify file names and directory structure.
- Earth Engine authentication: The optical pipeline requires authenticated Earth Engine credentials; run in a cloud environment or authenticate locally.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [process_optical.py:14-30](file://scripts/process_optical.py#L14-L30)

## Conclusion
Claro’s infrastructure monitoring system provides a robust, multi-sector workflow for utility grid corridors and wind farm foundations, with clear separation between geotechnical and structural envelopes, automated hazard classification, and a zero-truncation UI optimized for large-scale operations. Operators can navigate sectors, inspect fused telemetry, and export actionable advisories efficiently.

[No sources needed since this section summarizes without analyzing specific files]