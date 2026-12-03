# Utility Grid Corridor Monitoring

<cite>
**Referenced Files in This Document**   
- [app.py](file://app.py)
- [process_radar.py](file://scripts/process_radar.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [corridor_dhabeji.geojson](file://data/corridor_dhabeji.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
- [alerts_dhabeji.geojson](file://data/alerts_dhabeji.geojson)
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
This document explains the utility grid corridor monitoring system focused on two critical transmission assets:
- Jamshoro-Karachi 500kV Line
- Dhabeji-Bin Qasim 132kV Grid

The system monitors ground displacement and infrastructure risk along long linear corridors using a dual-sensor approach:
- Sentinel-1 InSAR for line-of-sight subsidence/heave detection
- Sentinel-2 optical data for right-of-way vegetation intrusion and canopy stress

Key capabilities include:
- Geotechnical envelope processing with a 60m buffer around each corridor centerline
- Tower station identification and corridor stationing
- Automated hazard classification based on proximity to infrastructure assets
- Severity assessment protocols for critical power infrastructure
- Atmospheric phase screen correction for regional tropospheric bias removal
- Persistent scatterer filtering with coherence thresholding
- A zero-truncation UI design that maximizes viewport utilization for large-scale corridor monitoring

## Project Structure
The repository is organized into:
- Application layer: Streamlit-based interactive dashboard
- Processing scripts: InSAR radar alert extraction, atmospheric correction, and alert merging
- Data layer: GeoJSON corridor geometries and per-sector alert datasets

```mermaid
graph TB
App["Streamlit Dashboard<br/>app.py"] --> SectorCatalog["Sector Catalog<br/>Jamshoro / Dhabeji"]
App --> AlertsDF["Alert DataFrame<br/>Normalized Features"]
App --> MapLayer["PyDeck Map Layer<br/>Corridor + Scatterers"]
App --> Inspector["Inspector Panel<br/>Metrics + Advisory"]
RadarScript["Radar Alert Extraction<br/>scripts/process_radar.py"] --> AlertsData["InSAR Alerts<br/>GeoJSON"]
MergeScript["Alert Merger<br/>scripts/merge_alerts.py"] --> UnifiedAlerts["Unified Alerts<br/>GeoJSON"]
CorridorJ["Corridor: Jamshoro<br/>data/corridor_jamshoro.geojson"] --> RadarScript
CorridorD["Corridor: Dhabeji<br/>data/corridor_dhabeji.geojson"] --> RadarScript
AlertsJ["Alerts: Jamshoro<br/>data/alerts_jamshoro.geojson"] --> App
AlertsD["Alerts: Dhabeji<br/>data/alerts_dhabeji.geojson"] --> App
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [corridor_dhabeji.geojson:481-500](file://data/corridor_dhabeji.geojson#L481-L500)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

## Core Components
The system comprises three primary components:
1. Interactive dashboard application
2. InSAR radar alert extraction pipeline
3. Alert normalization and merging utilities

### Interactive Dashboard Application
The dashboard provides:
- Sector selection between Jamshoro-Karachi 500kV and Dhabeji-Bin Qasim 132kV
- Sensor layer toggles (Sentinel-1 InSAR and Sentinel-2 Optical)
- Severity filtering (CRITICAL, WARNING, NOMINAL)
- KPI cards showing monitored corridor length, scatterer count, mean coherence, and risk posture
- PyDeck map visualization with corridor paths and telemetry scatterers
- Inspector panel with fused metrics, right-of-way offset gauge, time-series sparkline, and maintenance directives
- Export options for CSV work orders and PDF executive advisories

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:273-284](file://app.py#L273-L284)
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

### InSAR Radar Alert Extraction Pipeline
The radar script performs:
- Loading corridor geometry and projecting to raster CRS
- Buffering the centerline by 60 meters to define the geotechnical envelope
- Masking displacement and coherence rasters within the buffer
- Removing atmospheric phase screen (APS) planar ramp across high-coherence reference scatterers
- Converting raw displacement to annualized LOS and vertical rates
- Filtering persistent scatterers with coherence thresholds and subsidence criteria
- Computing distance to centerline and assigning buffer zone labels
- Classifying severity based on rate and proximity
- Generating standardized alert features with trend projections

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

### Alert Normalization and Merging Utilities
The merger consolidates multiple sensor feeds:
- Validates and normalizes feature properties
- Assigns default values for missing fields
- Generates trend dates and values when absent
- Sorts alerts by severity and magnitude
- Renames IDs for unified output

**Section sources**
- [merge_alerts.py:5-38](file://scripts/merge_alerts.py#L5-L38)
- [merge_alerts.py:40-83](file://scripts/merge_alerts.py#L40-L83)

## Architecture Overview
The end-to-end architecture integrates satellite data processing with an interactive monitoring interface.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit Dashboard"
participant Radar as "Radar Extraction Script"
participant Data as "GeoJSON Datasets"
participant Map as "PyDeck Visualization"
participant Inspector as "Inspector Panel"
User->>App : Select Monitoring Sector
App->>Data : Load Corridor & Alerts GeoJSON
App->>App : Normalize Alert DataFrame
App->>Map : Render Corridor Paths + Scatterers
App->>Inspector : Display Fused Metrics + Advisory
Note over Radar : APS Correction + Coherence Filtering
Radar-->>Data : Generate InSAR Alerts
Data-->>App : Provide Sector-Specific Alerts
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

## Detailed Component Analysis

### Transmission Line Corridor Geometry Processing
The corridor geometry defines the spatial extent of monitoring:
- Jamshoro-Karachi 500kV Line: ~19.92 km with 46 vertices and 45 spans
- Dhabeji-Bin Qasim 132kV Grid: ~25.24 km with dense vertex sampling

Processing steps:
- Extract LineString or MultiLineString coordinates from GeoJSON
- Convert to UTM projection for accurate distance calculations
- Apply 60m buffer to create geotechnical envelope
- Clip satellite rasters to buffer region for efficient processing

```mermaid
flowchart TD
Start(["Load Corridor GeoJSON"]) --> ReadGeom["Read LineString/MultiLineString"]
ReadGeom --> Project["Project to UTM CRS"]
Project --> Buffer["Buffer Centerline by 60m"]
Buffer --> MaskRaster["Mask Displacement & Coherence Rasters"]
MaskRaster --> ProcessAlerts["Extract & Filter Alerts"]
```

**Diagram sources**
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [corridor_dhabeji.geojson:481-500](file://data/corridor_dhabeji.geojson#L481-L500)
- [process_radar.py:33-43](file://scripts/process_radar.py#L33-L43)

**Section sources**
- [corridor_jamshoro.geojson:208-229](file://data/corridor_jamshoro.geojson#L208-L229)
- [corridor_dhabeji.geojson:481-500](file://data/corridor_dhabeji.geojson#L481-L500)
- [process_radar.py:33-43](file://scripts/process_radar.py#L33-L43)

### Tower Station Identification
Tower stations are identified through:
- Proximity analysis between alert points and corridor centerline
- Distance calculation in projected coordinate system
- Assignment of corridor stationing (km markers)
- Asset naming conventions (e.g., Pylon Tower #X, Pylon Cluster #Y)

The dashboard displays:
- Station ID and asset nomenclature
- Corridor stationing in kilometers
- Right-of-way offset profile relative to centerline

**Section sources**
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:686-691](file://app.py#L686-L691)
- [process_radar.py:66-80](file://scripts/process_radar.py#L66-L80)

### Subsidence Detection Workflow
The subsidence detection workflow follows these stages:

```mermaid
flowchart TD
Input(["Displacement & Coherence Rasters"]) --> APS["Remove Atmospheric Phase Screen"]
APS --> Rates["Compute Annualized LOS & Vertical Rates"]
Rates --> Filter["Persistent Scatterer Filtering"]
Filter --> Distance["Calculate Distance to Centerline"]
Distance --> Zone["Assign Buffer Zone Label"]
Zone --> Severity["Classify Severity"]
Severity --> Output(["Generate Alert Features"])
```

**Diagram sources**
- [process_radar.py:45-80](file://scripts/process_radar.py#L45-L80)

**Section sources**
- [process_radar.py:45-80](file://scripts/process_radar.py#L45-L80)

### InSAR-Based Ground Displacement Monitoring
The system monitors ground displacement using Sentinel-1 C-Band InSAR:
- Line-of-sight displacement measurements converted to millimeters
- Annualized rates calculated based on baseline acquisition intervals
- Vertical decomposition using incidence angle correction
- Trend projections for temporal analysis

Key metrics displayed:
- InSAR shift in millimeters
- Annual LOS rate in mm/year
- Delta displacement over 12-day baseline
- Coherence percentage indicating signal quality

**Section sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)
- [app.py:693-718](file://app.py#L693-L718)

### Atmospheric Phase Screen Correction
Atmospheric phase screen correction removes regional tropospheric bias:
- Fits 2D planar ramp (a*x + b*y + c) across high-coherence reference scatterers
- Uses coherence threshold of 0.65 for stable reflector selection
- Subtracts fitted ramp from displacement field
- Reports median APS bias in millimeters

This correction is critical for accurate subsidence detection in regions with significant water vapor variability, such as the Indus Basin.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:45-47](file://scripts/process_radar.py#L45-L47)

### Persistent Scatterer Filtering with Coherence Thresholding
Persistent scatterer filtering ensures reliable displacement measurements:
- Primary filter: coherence >= 0.65 and annual LOS <= -10.0 mm/year
- Secondary relaxed filter: coherence >= 0.50 and annual LOS <= -5.0 mm/year
- Maximum 12 alerts generated per processing run
- Scattered point sampling to avoid clustering

The dashboard displays mean coherence percentage and individual scatterer coherence values.

**Section sources**
- [process_radar.py:56-62](file://scripts/process_radar.py#L56-L62)
- [process_radar.py:64-65](file://scripts/process_radar.py#L64-L65)
- [app.py:540-544](file://app.py#L540-L544)

### Geotechnical Envelope Parameters
The system uses specific geotechnical envelope parameters:
- 60m outer buffer for geotechnical shear zone monitoring
- 30m inner buffer for foundation core protection
- Buffer zones classified as:
  - Inner Foundation Core (<=30m)
  - Outer Geotech Shear Zone (30-60m)

These parameters guide hazard classification and maintenance prioritization.

**Section sources**
- [process_radar.py:36](file://scripts/process_radar.py#L36)
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)
- [corridor_jamshoro.geojson:223-224](file://data/corridor_jamshoro.geojson#L223-L224)

### Automated Hazard Classification
Hazard classification is automated based on:
- Displacement rate thresholds
- Proximity to infrastructure assets
- Buffer zone classification

Classification rules:
- CRITICAL: severe subsidence near critical infrastructure
- WARNING: moderate subsidence requiring monitoring
- NOMINAL: stable conditions within acceptable limits

The Jamshoro dataset includes both subsidence and vegetation intrusion hazards, while the Dhabeji dataset focuses on subsidence and heave patterns.

**Section sources**
- [process_radar.py:80-112](file://scripts/process_radar.py#L80-L112)
- [alerts_jamshoro.geojson:14-50](file://data/alerts_jamshoro.geojson#L14-L50)
- [alerts_dhabeji.geojson:14-43](file://data/alerts_dhabeji.geojson#L14-L43)

### Severity Assessment Protocols
Severity assessment protocols prioritize critical infrastructure protection:
- Critical alerts trigger urgent pile-cap tilt and soil grouting audits
- Warning alerts recommend embankment shear zone monitoring during next orbital pass
- Nominal alerts suggest routine monitoring pin checks

The dashboard visualizes severity through color-coded badges and risk posture indicators.

**Section sources**
- [process_radar.py:103-107](file://scripts/process_radar.py#L103-L107)
- [app.py:686-691](file://app.py#L686-L691)
- [app.py:759-765](file://app.py#L759-L765)

### Zero-Truncation UI Design Principles
The zero-truncation UI design optimizes viewport utilization for large-scale transmission line monitoring:

Key design principles:
- Maximize usable viewport area with 98% max-width containers
- Flexible flexbox layout for KPI cards and inspector panels
- Responsive typography using clamp() functions for optimal scaling
- Dark theme with subdued header bars to reduce visual clutter
- Custom CSS overrides for Streamlit components
- Stretchable map and chart dimensions

UI components:
- Top header bar with sector identification
- Four-column KPI card layout
- Two-column main layout (map left, inspector right)
- Custom metric bars and gauge visualizations
- Action buttons for CSV export and PDF advisory generation

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:486-551](file://app.py#L486-L551)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Dependency Analysis
The system exhibits clear dependency relationships between components:

```mermaid
graph LR
CorridorData["Corridor GeoJSON"] --> RadarScript["Radar Processing"]
RadarScript --> AlertsData["Alert GeoJSON"]
AlertsData --> Dashboard["Streamlit Dashboard"]
CorridorData --> Dashboard
Dashboard --> Visualization["PyDeck Map"]
Dashboard --> Inspector["Inspector Panel"]
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:326-388](file://app.py#L326-L388)

Component coupling analysis:
- Low coupling between radar processing and dashboard (via standardized GeoJSON schema)
- High cohesion within radar processing module
- Dashboard depends on consistent alert data structure
- Corridor data serves as spatial reference for both processing and visualization

Potential circular dependencies:
- None detected; processing scripts are independent of dashboard logic

External dependencies:
- Sentinel-1 InSAR data for displacement measurements
- Sentinel-2 optical data for vegetation analysis
- PyDeck for geospatial visualization
- Streamlit for web interface

**Section sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:237-253](file://app.py#L237-L253)

## Performance Considerations
Performance optimization strategies include:
- File mtime-keyed caching to prevent stale data reads
- Efficient GeoJSON parsing with fallback path resolution
- Vectorized NumPy operations for atmospheric phase screen correction
- Rasterio masking for efficient spatial subsetting
- Strategic alert sampling to limit output size
- Responsive UI with stretchable components

Memory management:
- Temporary raster data processed in memory
- Alert datasets loaded on-demand per sector
- Matplotlib figures closed after rendering

Scalability considerations:
- Current implementation optimized for single-corridor monitoring
- Alert generation limited to 12 samples per processing run
- Dashboard handles up to hundreds of alert features efficiently

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:

### Missing Dataset Files
Symptoms: Error messages about missing alert or corridor files
Resolution: Ensure processing scripts have been executed to generate required GeoJSON files

### Empty Alert Datasets
Symptoms: Dashboard shows zero active alerts
Resolution: Verify coherence thresholds and subsidence criteria in radar processing script

### Incorrect Coordinate Systems
Symptoms: Misaligned corridor paths or incorrect distance calculations
Resolution: Ensure proper CRS transformation between WGS84 and UTM projections

### Poor Signal Quality
Symptoms: Low coherence values affecting displacement accuracy
Resolution: Adjust coherence thresholds or verify input data quality

### UI Rendering Issues
Symptoms: Truncated content or misaligned components
Resolution: Check browser window size and ensure responsive design elements are functioning

**Section sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:447-463](file://app.py#L447-L463)
- [process_radar.py:17-20](file://scripts/process_radar.py#L17-L20)

## Conclusion
The utility grid corridor monitoring system provides comprehensive surveillance of critical transmission infrastructure through advanced InSAR techniques and intuitive visualization. The system successfully addresses the challenges of monitoring long linear assets like the Jamshoro-Karachi 500kV Line and Dhabeji-Bin Qasim 132kV Grid by combining:

- Robust geotechnical envelope processing with 60m buffer zones
- Accurate tower station identification and corridor stationing
- Advanced InSAR-based subsidence detection with atmospheric correction
- Persistent scatterer filtering ensuring measurement reliability
- Automated hazard classification and severity assessment
- Zero-truncation UI design optimizing operational efficiency

The modular architecture enables easy extension to additional corridors and sensors while maintaining data consistency and operational reliability. This system represents a significant advancement in proactive infrastructure monitoring for critical power transmission networks.

[No sources needed since this section summarizes without analyzing specific files]