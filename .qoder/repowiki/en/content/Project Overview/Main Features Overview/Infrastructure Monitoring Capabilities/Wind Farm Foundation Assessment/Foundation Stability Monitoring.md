# Foundation Stability Monitoring

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [process_radar.py](file://scripts/process_radar.py)
- [process_optical.py](file://scripts/process_optical.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [requirements.txt](file://requirements.txt)
- [corridor.geojson](file://data/corridor.geojson)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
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
This document explains the wind turbine foundation stability monitoring capabilities implemented in the repository. It focuses on:
- The 150-meter structural envelope buffer zone used for wind farm infrastructure corridors.
- How critical foundation points are identified and monitored within corridor boundaries.
- InSAR-based subsidence detection using Sentinel-1, including atmospheric phase screen correction and line-of-sight to vertical displacement conversion.
- Severity classification for foundation movement alerts, threshold configurations, and automated risk assessment protocols.
- Practical workflows for identifying foundation breaches, soil moisture analysis using NDWI indices, and integration with geotechnical monitoring systems.
- Performance considerations for large-scale wind farm monitoring operations.

The system combines spaceborne radar (Sentinel-1 InSAR), optical multispectral data (Sentinel-2 via Google Earth Engine), and a Streamlit dashboard to provide operational insights for wind farm foundations and access tracks.

## Project Structure
The repository implements a dual-sensor pipeline with an interactive visualization layer:
- Data ingestion and processing scripts for radar and optical sensors.
- Standardization and merging of multi-sensor alert feeds into a unified schema.
- A Streamlit application that visualizes telemetry, supports severity filtering, and exports executive advisories.
- Sample GeoJSON datasets representing corridors and alerts for demonstration sectors.

```mermaid
graph TB
subgraph "Data Layer"
COR["Corridor GeoJSON"]
ALERTS_R["Radar Alerts GeoJSON"]
ALERTS_O["Optical Alerts GeoJSON"]
ALERTS_J["Jhimpir Wind Alerts GeoJSON"]
end
subgraph "Processing Scripts"
RADAR["process_radar.py<br/>InSAR APS Correction & Vertical Decomposition"]
OPTICAL["process_optical.py<br/>Dual-Season Sentinel-2 Canopy Filter"]
MULTI["jhimpir_multispectral_audit.py<br/>NDWI/NDMI/NDVI/NDBI + Risk Classification"]
STD["standardize_alerts.py<br/>Threat-Enriched Schema"]
MERGE["merge_alerts.py<br/>Dual-Sensor Consolidation"]
VERIFY["verify_app_sectors.py<br/>Sector Validation"]
ANALYZER["sindhorb_analyzer.py<br/>Phase-to-Displacement Audit"]
end
subgraph "Application Layer"
APP["app.py<br/>Streamlit Dashboard"]
end
COR --> RADAR
COR --> OPTICAL
COR --> MULTI
RADAR --> MERGE
OPTICAL --> MERGE
MULTI --> STD
STD --> ALERTS_J
MERGE --> APP
ALERTS_J --> APP
COR --> APP
VERIFY --> APP
```

**Diagram sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Radar InSAR Processing: Atmospheric Phase Screen removal, persistent scatterer filtering, LOS-to-vertical conversion, and severity assignment based on distance from centerline and annual LOS rate thresholds.
- Optical Multispectral Processing: Dual-season Sentinel-2 canopy persistence filter; NDWI/NDMI/NDVI/NDBI computation; risk classification rules for soil saturation and moisture stress.
- Alert Standardization and Merging: Normalized schema across sensor feeds, consistent severity labels, trend metadata, and prioritized sorting.
- Streamlit Dashboard: Sector selection, layer filters, severity filtering, KPI cards, inspector panel with fused metrics, time-series sparklines, CSV/PDF export.
- Validation Utilities: Sector catalog verification ensuring required files exist and contain valid features.

Key responsibilities:
- Define corridor buffers (60m for utility lines, 150m for wind IPP corridors).
- Identify critical foundation points within corridor envelopes.
- Convert InSAR measurements to vertical displacements.
- Classify hazards and generate actionable directives.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [app.py:488-551](file://app.py#L488-L551)

## Architecture Overview
The platform follows a modular architecture:
- Input: Corridor vector assets and satellite imagery/raster products.
- Processing: Independent pipelines for radar and optical data, producing standardized alert features.
- Fusion: Consolidation of multi-sensor alerts into a single dataset.
- Visualization: Interactive dashboard for inspection, filtering, and reporting.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App"
participant Radar as "InSAR Pipeline"
participant Optical as "Optical Pipeline"
participant Merge as "Alert Merger"
participant Data as "GeoJSON Datasets"
User->>App : Select sector and filters
App->>Data : Load corridor and alerts
App->>Radar : Process radar if enabled
Radar-->>Merge : Export radar alerts
App->>Optical : Process optical if enabled
Optical-->>Merge : Export optical alerts
Merge-->>App : Unified alerts
App-->>User : Render map, inspector, KPIs, PDF/CSV
```

**Diagram sources**
- [app.py:447-459](file://app.py#L447-L459)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Detailed Component Analysis

### 150-Meter Structural Envelope Buffer Zone Calculations
- Wind farm infrastructure corridors use a 150-meter buffer around the centerline to define the structural envelope where critical foundation points are monitored.
- The buffer is applied during multispectral sampling and index computation to ensure all relevant terrain and vegetation signals near turbine pads and access tracks are captured.
- Utility grid corridors typically use narrower envelopes (e.g., 60 meters) for transmission towers, while wind IPP corridors adopt the broader 150-meter envelope to account for larger foundation footprints and surrounding soil dynamics.

Implementation highlights:
- Geodesic stationing at 50-meter intervals along the corridor centerline.
- Server-side sampling of multispectral indices within the 150-meter buffer.
- UI displays “Foundation Breaches” and “150m Geotechnical Envelope” KPIs for wind sectors.

```mermaid
flowchart TD
Start(["Load Corridor LineString"]) --> Project["Project to UTM for Metric Accuracy"]
Project --> Buffer["Create 150m Buffer Around Centerline"]
Buffer --> Sample["Sample Indices at 50m Intervals Within Buffer"]
Sample --> Compute["Compute NDWI / NDMI / NDVI / NDBI"]
Compute --> Classify["Classify Soil Saturation & Moisture Stress"]
Classify --> Export["Export Alerts GeoJSON"]
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [app.py:501-526](file://app.py#L501-L526)

**Section sources**
- [jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [app.py:501-526](file://app.py#L501-L526)

### InSAR-Based Subsidence Detection Methodology
- Atmospheric Phase Screen (APS) Correction: A planar ramp fit over high-coherence reference scatterers removes regional tropospheric bias (water vapor delay).
- Persistent Scatterer Filtering: Coherence thresholds (default >= 0.65; fallback >= 0.50) isolate stable targets such as steel structures and firm soils.
- LOS-to-Vertical Conversion: Uses Sentinel-1 C-Band incidence angle (39.2 degrees) to convert line-of-sight displacement to vertical displacement.
- Annual Rate Estimation: Displacements are scaled by baseline days to estimate annual LOS and vertical rates.
- Severity Assignment: Critical or warning classifications depend on annual LOS rate thresholds and proximity to centerline.

```mermaid
flowchart TD
Start(["Load Dispersion & Coherence Rasters"]) --> APS["Remove Planar APS Ramp"]
APS --> Filter["Persistent Scatterer Filter (Coherence Thresholds)"]
Filter --> Convert["LOS to Vertical Conversion (Incidence Angle)"]
Convert --> Annualize["Annualize LOS & Vertical Rates"]
Annualize --> Classify["Assign Severity Based on Rate & Distance"]
Classify --> Export["Export Radar Alerts GeoJSON"]
```

**Diagram sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Severity Classification System and Threshold Configurations
- InSAR Severity Rules:
  - CRITICAL: Annual LOS rate <= -15 mm/yr within ~35m of centerline, or annual LOS rate <= -25 mm/yr regardless of distance.
  - WARNING: Other detected subsidence patterns not meeting CRITICAL criteria.
- Optical Severity Rules:
  - NDWI > 0.15 triggers CRITICAL soil saturation.
  - 0.0 <= NDWI <= 0.15 triggers WARNING moderate moisture.
  - NDWI < 0.0 indicates NOMINAL dry subgrade.
- Thresholds are configurable per hazard type and can be adapted for different soil types and foundation depths through rule updates in classification functions.

Practical implications:
- Wind IPP corridors emphasize 150m envelope and NDWI-driven saturation risks.
- Utility corridors emphasize InSAR subsidence and coherence quality.

```mermaid
flowchart TD
Start(["Input Metrics"]) --> CheckNDWI{"NDWI > 0.15?"}
CheckNDWI --> |Yes| CritSat["CRITICAL Soil Saturation"]
CheckNDWI --> |No| CheckRange{"0.0 <= NDWI <= 0.15?"}
CheckRange --> |Yes| WarnMoist["WARNING Moderate Moisture"]
CheckRange --> |No| NomDry["NOMINAL Dry Subgrade"]
CritSat --> DirectiveCrit["Emergency Dewatering & Pile Integrity Check"]
WarnMoist --> DirectiveWarn["Schedule Compaction & Drainage Clearance"]
NomDry --> DirectiveNom["Maintain Periodic Surveillance"]
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

**Section sources**
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

### Automated Risk Assessment Protocols
- Hazard Classification: Combines NDWI thresholds and optional NDVI/NDMI/NDBI context to assign hazard categories and action directives.
- Trend Metadata: Each alert includes modeled linear projections for visualization and trend analysis.
- Prioritization: Alerts are sorted by severity and absolute magnitude to prioritize field response.
- Executive Advisory: PDF generation provides concise maintenance directives and fused telemetry summaries.

```mermaid
sequenceDiagram
participant Proc as "Processing Script"
participant Std as "Standardizer"
participant Merge as "Merger"
participant App as "Dashboard"
participant PDF as "PDF Generator"
Proc->>Std : Normalize fields & severity
Std->>Merge : Append standardized feature
Merge->>App : Sorted alert collection
App->>PDF : Generate advisory for selected station
PDF-->>App : Binary payload
App-->>User : Download advisory
```

**Diagram sources**
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [merge_alerts.py:63-76](file://scripts/merge_alerts.py#L63-L76)
- [app.py:411-444](file://app.py#L411-L444)

### Foundation Breach Identification Workflows
- Radar Alerts: Detect subsidence hotspots within 60m buffer for utility corridors; classify severity based on LOS rate and distance.
- Optical Alerts: Identify vegetation intrusion within 30m statutory RoW using dual-season NDVI persistence.
- Jhimpir Wind Alerts: Threat-enriched records inject critical foundation breach scenarios (e.g., tie-beam shift, scour) with associated NDWI values and recommendations.

Operational steps:
- Run radar processing to extract InSAR alerts.
- Run optical processing to detect vegetation encroachment.
- Standardize and merge alerts into a unified dataset.
- Use dashboard to inspect and prioritize critical breaches.

```mermaid
flowchart TD
Start(["Run Radar & Optical Pipelines"]) --> Extract["Extract Alerts (Radar/Optical)"]
Extract --> Standardize["Standardize Schema"]
Standardize --> MergeFeeds["Merge Sensor Feeds"]
MergeFeeds --> Inspect["Inspect in Dashboard"]
Inspect --> Action["Generate Field Work Orders / Advisories"]
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:20-84](file://standardize_alerts.py#L20-L84)
- [merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Soil Moisture Analysis Using NDWI Indices
- NDWI Computation: Derived from Sentinel-2 bands (Green and NIR) to identify water content and saturated soils.
- Thresholds: NDWI > 0.15 indicates critical saturation requiring emergency dewatering; 0.0–0.15 indicates moderate moisture needing compaction and drainage clearance; below 0.0 indicates dry subgrade.
- Integration: NDWI values are included in standardized alerts and displayed in the dashboard’s inspector metrics bar.

```mermaid
flowchart TD
Start(["Sentinel-2 L2A Composite"]) --> NDWI["Compute NDWI Index"]
NDWI --> Threshold{"NDWI Value"}
Threshold --> |> 0.15| Critical["Critical Soil Saturation"]
Threshold --> |0.0 to 0.15| Warning["Moderate Moisture"]
Threshold --> |< 0.0| Nominal["Dry Subgrade"]
Critical --> DirectiveCrit["Emergency Dewatering & Inspection"]
Warning --> DirectiveWarn["Compaction & Drainage Clearance"]
Nominal --> DirectiveNom["Routine Monitoring"]
```

**Diagram sources**
- [jhimpir_multispectral_audit.py:315-325](file://scripts/jhimpir_multispectral_audit.py#L315-L325)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [app.py:693-718](file://app.py#L693-L718)

**Section sources**
- [jhimpir_multispectral_audit.py:315-325](file://scripts/jhimpir_multispectral_audit.py#L315-L325)
- [jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [app.py:693-718](file://app.py#L693-L718)

### Integration With Geotechnical Monitoring Systems
- Fused Telemetry: The dashboard presents InSAR shift, NDWI soil saturation, NDMI moisture stress, and coherence in a single inspector view.
- Time-Series Sparklines: Visualize modeled linear projections for each station to track trends over time.
- CSV/PDF Export: Facilitates integration with work order systems and executive reporting workflows.
- Sector Catalog: Supports multiple infrastructure types (utility vs. wind IPP) with tailored KPIs and envelope sizes.

```mermaid
classDiagram
class Inspector {
+numeric_val : float
+ndwi_soil_saturation : float
+ndmi_moisture_index : float
+coherence : float
+recommendation : string
+trend_dates : list
+trend_values : list
}
class Dashboard {
+select_sector()
+filter_layers()
+filter_severity()
+export_csv()
+export_pdf()
}
Inspector <.. Dashboard : "displays fused metrics"
```

**Diagram sources**
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:760-788](file://app.py#L760-L788)

**Section sources**
- [app.py:693-718](file://app.py#L693-L718)
- [app.py:760-788](file://app.py#L760-L788)

## Dependency Analysis
External dependencies include:
- Streamlit for the interactive dashboard.
- PyDeck for geospatial visualization layers.
- Matplotlib for chart generation.
- Folium and streamlit-folium for map overlays.
- Plotly for additional plotting capabilities.
- GeoPandas, rasterio, numpy, pandas, shapely for geospatial and numerical processing.

```mermaid
graph TB
REQ["requirements.txt"]
STREAM["streamlit"]
PYDECK["pydeck"]
MPL["matplotlib"]
FOLIUM["folium"]
SFOLIUM["streamlit-folium"]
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
REQ --> SFOLIUM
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
- Large-Scale Monitoring:
  - Use server-side processing in Google Earth Engine for Sentinel-2 compositing and index computation to reduce local compute load.
  - Apply strict coherence thresholds to limit false positives and reduce processing overhead.
  - Limit output features to top N alerts to manage dashboard rendering performance.
- Caching:
  - File mtime-keyed caching prevents stale reads and reduces repeated I/O operations.
- Vectorization:
  - Efficient raster clipping and masking using rasterio improves performance when processing large rasters against corridor buffers.
- Sampling Cadence:
  - 50-meter station spacing balances spatial resolution with computational efficiency for long corridors.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing Dataset Files:
  - Ensure required corridor and alerts GeoJSON files exist; the app validates presence and non-empty features.
- Earth Engine Authentication:
  - If earthengine-api is unavailable, the pipeline falls back to deterministic simulation; verify credentials and project configuration for production runs.
- Sector Validation Failures:
  - Use the sector verification script to assert file existence and feature counts before running the dashboard.

Actionable checks:
- Validate sector catalog entries and file paths.
- Confirm radar/optical outputs are generated and merged.
- Review severity filters and layer toggles in the dashboard.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [process_optical.py:17-30](file://scripts/process_optical.py#L17-L30)
- [verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)

## Conclusion
The repository provides a robust foundation stability monitoring system tailored for wind farm infrastructure. It integrates InSAR-based subsidence detection with atmospheric phase screen correction and optical multispectral analysis to deliver actionable insights. The 150-meter structural envelope ensures comprehensive coverage of critical foundation zones, while severity classification and automated risk assessment protocols guide field operations. The Streamlit dashboard offers intuitive inspection, filtering, and reporting capabilities, supporting efficient large-scale monitoring workflows.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Key Data Fields in Alerts
- id: Unique identifier for the alert feature.
- asset_id: Asset nomenclature (e.g., Turbine Pad #T-04).
- hazard_type: Classification of the hazard (e.g., Critical Foundation Scour & Tie-Beam Shift).
- severity: CRITICAL, WARNING, or NOMINAL.
- numeric_val: Primary metric value (e.g., InSAR annual LOS rate).
- ndwi_soil_saturation: NDWI index indicating soil saturation.
- ndmi_moisture_index: NDMI index indicating moisture stress.
- coherence: InSAR coherence quality measure.
- dist_to_centerline_m: Distance from corridor centerline.
- recommendation: Maintenance action directive.

**Section sources**
- [alerts_jhimpir.geojson:1-200](file://data/alerts_jhimpir.geojson#L1-L200)