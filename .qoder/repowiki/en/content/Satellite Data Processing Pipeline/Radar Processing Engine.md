# Radar Processing Engine

<cite>
**Referenced Files in This Document**
- [process_radar.py](file://scripts/process_radar.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [corridor.geojson](file://data/corridor.geojson)
- [alerts.geojson](file://data/alerts.geojson)
- [app.py](file://app.py)
- [merge_alerts.py](file://scripts/merge_alerts.py)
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
This document explains the radar processing engine for Sentinel-1 InSAR data analysis focused on infrastructure corridor monitoring. The pipeline removes regional atmospheric phase screen bias, converts line-of-sight displacement to vertical displacement using a fixed incidence angle, filters persistent scatterers with coherence thresholds, and classifies alerts by severity. It then standardizes outputs into GeoJSON alert records suitable for visualization and operational decision-making.

The engine is designed for transmission corridor assets, using a centerline buffer approach to constrain spatial analysis and produce actionable subsidence alerts near infrastructure.

## Project Structure
The radar processing workflow is implemented primarily through a Python script that reads:
- A GeoJSON corridor defining the infrastructure centerline and metadata
- A Line-of-Sight displacement raster (meters)
- A correlation/coherence raster (unitless)

It produces a standardized GeoJSON FeatureCollection of point alerts with severity classifications and operational recommendations.

```mermaid
graph TB
Corridor["Corridor Geometry<br/>data/corridor.geojson"] --> Loader["Raster Loader & Buffering"]
Displacement["InSAR LOS Displacement Raster<br/>(meters)"] --> Loader
Coherence["InSAR Correlation Raster<br/>(coherence)"] --> Loader
Loader --> APS["APS Planar Ramp Removal"]
APS --> Vertical["LOS to Vertical Conversion<br/>Incidence Angle Correction"]
Vertical --> Filtering["Persistent Scatterer Filtering<br/>Coherence Thresholding"]
Filtering --> Classification["Severity Classification<br/>CRITICAL / WARNING"]
Classification --> Output["GeoJSON Alerts<br/>data/radar_alerts.geojson"]
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [corridor.geojson:1-232](file://data/corridor.geojson#L1-L232)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [corridor.geojson:1-232](file://data/corridor.geojson#L1-L232)

## Core Components
- Atmospheric Phase Screen (APS) correction: Removes a 2D planar ramp across high-coherence reference scatterers to mitigate regional tropospheric water vapor delay.
- Vertical decomposition: Converts LOS displacement to vertical displacement using cosine correction at a fixed incidence angle of 39.2 degrees.
- Persistent scatterer filtering: Applies primary coherence threshold 0.65 with fallback to 0.50 when no candidates are found.
- Severity classification: Uses subsidence rate thresholds and proximity to the corridor centerline to assign CRITICAL or WARNING.
- Alert standardization: Produces GeoJSON features with consistent properties including metric values, distances, buffer zones, and recommendations.

Key configuration parameters:
- Baseline days: Used to annualize displacement rates; default 12 days.
- Coherence thresholds: Primary 0.65, fallback 0.50.
- Buffer zones: Outer zone 60 meters from centerline; inner core label applied within 30 meters.
- Distance calculations: Euclidean distance in UTM coordinates between candidate points and the unioned corridor centerline.

**Section sources**
- [process_radar.py:10-27](file://scripts/process_radar.py#L10-L27)
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

## Architecture Overview
The processing flow integrates geospatial vector geometry with raster science operations:

```mermaid
sequenceDiagram
participant User as "Operator"
participant Script as "extract_radar_alerts()"
participant GeoPandas as "Geopandas"
participant Rasterio as "Rasterio"
participant NumPy as "NumPy"
participant Shapely as "Shapely"
User->>Script : Call with corridor_path, disp_tif, corr_tif, output_json, baseline_days
Script->>GeoPandas : Read corridor GeoJSON
Script->>Rasterio : Open displacement raster
Script->>GeoPandas : Reproject corridor to raster CRS
Script->>Shapely : Union all geometries to centerline
Script->>Rasterio : Mask and crop rasters to 60m buffer
Script->>NumPy : Remove APS planar ramp
Script->>NumPy : Convert LOS to vertical using incidence angle
Script->>NumPy : Annualize rates over baseline_days
Script->>NumPy : Filter persistent scatterers by coherence and subsidence
Script->>Shapely : Compute distance to centerline
Script->>GeoPandas : Transform points to WGS84
Script->>Script : Classify severity and build GeoJSON features
Script-->>User : Write alerts.geojson
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)

## Detailed Component Analysis

### Atmospheric Phase Screen Correction Algorithm
The APS correction fits a 2D plane across pixels that satisfy both coherence and non-NaN displacement criteria. The plane coefficients are estimated via least squares, and the fitted ramp is subtracted from the full displacement field. The median of the fitted ramp (converted to millimeters) is reported as the regional tropospheric bias removed.

```mermaid
flowchart TD
Start(["Input: disp_data, corr_data"]) --> ValidMask["Create valid mask:<br/>corr >= coh_threshold AND NOT NaN"]
ValidMask --> CountCheck{"Enough valid pixels?"}
CountCheck --> |No| ReturnOriginal["Return original disp_data,<br/>bias = 0.0"]
CountCheck --> |Yes| BuildMatrix["Build design matrix A from row,col indices"]
BuildMatrix --> LeastSquares["Least-squares fit coeffs to z values"]
LeastSquares --> GridRamp["Compute APS ramp over full grid"]
GridRamp --> Detrend["Subtract ramp from disp_data"]
Detrend --> BiasEstimate["Estimate median bias in mm"]
BiasEstimate --> End(["Return detrended_disp, aps_bias_mm"])
```

**Diagram sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)

### Line-of-Sight to Vertical Displacement Conversion
The conversion uses a fixed Sentinel-1 IW mid-swath incidence angle of 39.2 degrees. The pipeline:
- Converts meters to millimeters
- Divides LOS displacement by the cosine of the incidence angle to estimate vertical displacement
- Annualizes both LOS and vertical rates using the baseline period

```mermaid
flowchart TD
Start(["Detrended LOS (meters)"]) --> ToMM["Convert to mm"]
ToMM --> CosTheta["Compute cos(theta) for theta=39.2 deg"]
CosTheta --> VertMM["Vertical mm = LOS mm / cos(theta)"]
VertMM --> Annualize["Annualize LOS and Vertical rates<br/>using baseline_days"]
Annualize --> End(["Annual LOS mm/yr, Annual Vertical mm/yr"])
```

**Diagram sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

**Section sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

### Persistent Scatterer Filtering and Severity Classification
Filtering logic:
- Primary filter: coherence >= 0.65 and annual LOS subsidence <= -10.0 mm/yr
- Fallback filter: if no candidates, relax to coherence >= 0.50 and annual LOS subsidence <= -5.0 mm/yr
- Spatial constraint: only consider points within 60 meters of the corridor centerline
- Zone labeling: Inner Foundation Core (<=30m), Outer Geotech Shear Zone (30-60m)
- Severity rules:
  - CRITICAL if (annual LOS <= -15.0 mm/yr AND distance <= 35.0m) OR (annual LOS <= -25.0 mm/yr)
  - Otherwise WARNING

```mermaid
flowchart TD
Start(["Candidate Pixels"]) --> PrimaryFilter["Primary Filter:<br/>coh >= 0.65 AND annual_LOS <= -10.0"]
PrimaryFilter --> HasCandidates{"Any candidates?"}
HasCandidates --> |No| FallbackFilter["Fallback Filter:<br/>coh >= 0.50 AND annual_LOS <= -5.0"]
HasCandidates --> |Yes| SpatialFilter["Spatial Filter:<br/>distance_to_centerline <= 60m"]
FallbackFilter --> SpatialFilter
SpatialFilter --> ZoneLabel["Zone Label:<br/>Inner Core <=30m<br/>Outer Zone 30-60m"]
ZoneLabel --> SeverityRule{"Severity Rule"}
SeverityRule --> |CRITICAL| AddAlert["Add CRITICAL Alert"]
SeverityRule --> |WARNING| AddAlertWarn["Add WARNING Alert"]
AddAlert --> End(["GeoJSON Features"])
AddAlertWarn --> End
```

**Diagram sources**
- [process_radar.py:56-80](file://scripts/process_radar.py#L56-L80)

**Section sources**
- [process_radar.py:56-80](file://scripts/process_radar.py#L56-L80)

### Alert Standardization and Output Format
The engine writes GeoJSON FeatureCollections where each feature represents a point alert with standardized properties:
- id: unique identifier
- hazard_type: e.g., Subgrade Ground Subsidence
- severity: CRITICAL or WARNING
- metric: human-readable string combining annual LOS rate and 12-day delta
- numeric_val: annual LOS rate in mm/yr
- delta_12d_mm: LOS displacement over the baseline period in mm
- vertical_rate_mm_yr: vertical rate derived from LOS
- coherence: pixel coherence value
- dist_to_centerline_m: distance to corridor centerline
- buffer_zone: zone label based on distance
- asset_id: generated asset tag
- sensor: sensor description
- date_detected: detection date
- baseline_days: integer baseline period used
- recommendation: operational guidance text
- trend_type: modeled linear projection descriptor
- trend_dates: representative months
- trend_values: projected cumulative values scaled by factors

Example alert structure can be observed in the sample dataset.

**Section sources**
- [process_radar.py:82-117](file://scripts/process_radar.py#L82-L117)
- [alerts.geojson:1-627](file://data/alerts.geojson#L1-L627)

### Integration with Corridor Geometry and Coordinate Systems
- Corridor loading: The GeoJSON corridor is read and reprojected to match the raster coordinate reference system.
- Centerline extraction: All corridor geometries are unioned to form a single centerline geometry.
- Buffering: A 60-meter buffer around the centerline defines the analysis window.
- Raster masking: Both displacement and coherence rasters are cropped to the buffer region.
- Distance calculation: Candidate points are measured against the centerline in UTM coordinates.
- Coordinate transformation: Points are transformed from the raster CRS to WGS84 (EPSG:4326) for GeoJSON output.

The corridor metadata includes fields such as projected UTM EPSG, buffer widths, and geometric statistics, which inform processing expectations.

**Section sources**
- [process_radar.py:30-43](file://scripts/process_radar.py#L30-L43)
- [process_radar.py:68-74](file://scripts/process_radar.py#L68-L74)
- [corridor.geojson:1-232](file://data/corridor.geojson#L1-L232)

### Concrete Example: From Raw Rasters to Standardized Alerts
End-to-end example using the provided scripts and data:
- Inputs:
  - Corridor: data/corridor.geojson
  - Displacement raster: path expected by the script (e.g., data/radar/hyp3_los_disp.tif)
  - Coherence raster: path expected by the script (e.g., data/radar/hyp3_corr.tif)
  - Baseline days: 12
- Processing steps:
  - Load corridor and project to raster CRS
  - Create 60m buffer and mask rasters
  - Apply APS correction
  - Convert LOS to vertical and annualize
  - Filter persistent scatterers with coherence thresholds
  - Compute distances and classify severity
  - Generate GeoJSON alerts
- Outputs:
  - data/radar_alerts.geojson containing standardized alert features

The existing sample alerts demonstrate the final format and property conventions.

**Section sources**
- [process_radar.py:120-127](file://scripts/process_radar.py#L120-L127)
- [alerts.geojson:1-627](file://data/alerts.geojson#L1-L627)

## Dependency Analysis
The radar processing module depends on:
- NumPy for array operations and least-squares fitting
- Rasterio for raster I/O and masking
- GeoPandas for vector I/O and coordinate transformations
- Shapely for geometry operations

```mermaid
graph LR
ProcessRadar["scripts/process_radar.py"] --> NumPy["numpy"]
ProcessRadar --> Rasterio["rasterio"]
ProcessRadar --> GeoPandas["geopandas"]
ProcessRadar --> Shapely["shapely.geometry.Point"]
ProcessRadar --> Corridor["data/corridor.geojson"]
ProcessRadar --> Displacement["displacement.tif"]
ProcessRadar --> Coherence["coherence.tif"]
ProcessRadar --> Alerts["data/radar_alerts.geojson"]
```

**Diagram sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

## Performance Considerations
- Raster cropping and masking reduce computation by limiting analysis to the corridor buffer.
- Vector unioning of corridor geometries simplifies distance calculations.
- Sampling step selection limits the number of candidate points processed per run.
- Using least-squares fitting on a subset of high-coherence pixels reduces computational load.
- For large datasets, consider:
  - Pre-cropping rasters to approximate study areas
  - Tiling processing for very large regions
  - Caching intermediate results (e.g., centerline geometry)
  - Parallelizing independent segments along the corridor

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Atmospheric interference: If residual ramps remain after APS correction, verify coherence thresholding and ensure sufficient high-coherence reference scatterers exist. Check the reported APS bias value.
- Low coherence areas: If no candidates pass the primary filter, the fallback threshold is applied automatically. Validate input coherence rasters and adjust thresholds if necessary.
- No alerts generated: Ensure the corridor buffer intersects meaningful displacement signals and that baseline_days matches the actual temporal span of the dataset.
- Coordinate mismatches: Confirm that the corridor CRS matches the raster CRS before buffering and masking. Verify transformations to WGS84 for GeoJSON outputs.
- Performance bottlenecks: Reduce the number of sampled points or pre-mask rasters to smaller extents.

Operational validation:
- Severity handling in downstream applications expects CRITICAL, WARNING, or NOMINAL values.
- Merging utilities normalize severity labels and sort critical alerts first.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:56-80](file://scripts/process_radar.py#L56-L80)
- [app.py:280-343](file://app.py#L280-L343)
- [merge_alerts.py:11-13](file://scripts/merge_alerts.py#L11-L13)

## Conclusion
The radar processing engine delivers robust Sentinel-1 InSAR analysis tailored to infrastructure corridors. By removing atmospheric phase screen bias, converting LOS measurements to vertical displacements, filtering persistent scatterers with adaptive coherence thresholds, and classifying alerts by severity, it produces standardized GeoJSON outputs ready for visualization and operational workflows. Proper configuration of baseline days, coherence thresholds, and buffer zones ensures reliable detection of subsidence hazards near critical assets.

[No sources needed since this section summarizes without analyzing specific files]