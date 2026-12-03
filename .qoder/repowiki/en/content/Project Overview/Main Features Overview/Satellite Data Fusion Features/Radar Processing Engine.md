# Radar Processing Engine

<cite>
**Referenced Files in This Document**
- [process_radar.py](file://scripts/process_radar.py)
- [app.py](file://app.py)
- [sindhorb_analyzer.py](file://scripts/sindhorb_analyzer.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [requirements.txt](file://requirements.txt)
- [alerts.geojson](file://data/alerts.geojson)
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
This document explains the radar processing engine that analyzes Sentinel-1 InSAR data for infrastructure monitoring. It focuses on:
- Atmospheric Phase Screen (APS) correction to remove regional tropospheric bias
- Persistent scatterer filtering using coherence thresholds
- Line-of-sight (LOS) to vertical displacement conversion with incidence angle corrections
- Displacement rate calculations, severity classification, and automated alert generation
- Performance strategies for large-scale datasets and troubleshooting guidance

The system is implemented as a Python-based pipeline with a Streamlit visualization interface and GeoJSON alert outputs.

## Project Structure
At a high level, the repository contains:
- A radar processing script that ingests InSAR rasters and corridor vectors, applies APS correction, computes LOS and vertical rates, filters persistent scatterers, and generates alerts
- A Streamlit application that visualizes alerts, provides inspector details, and exports advisory PDFs
- Supporting scripts for multi-spectral standardization and diagnostic plotting
- Data assets including corridor geometries and precomputed alerts
- Dependencies pinned for reproducibility

```mermaid
graph TB
subgraph "Processing"
PR["scripts/process_radar.py"]
SA["scripts/sindhorb_analyzer.py"]
ST["standardize_alerts.py"]
end
subgraph "Visualization"
APP["app.py"]
end
subgraph "Data"
CORR["data/corridor*.geojson"]
ALERTS["data/alerts*.geojson"]
RASTERS["data/radar/*.tif"]
end
PR --> ALERTS
SA --> ALERTS
ST --> ALERTS
APP --> ALERTS
APP --> CORR
```

**Diagram sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [app.py:237-253](file://app.py#L237-L253)
- [sindhorb_analyzer.py:1-148](file://scripts/sindhorb_analyzer.py#L1-L148)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [app.py:237-253](file://app.py#L237-L253)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- APS Correction: Fits a planar ramp across high-coherence pixels and subtracts it from the displacement field to mitigate regional tropospheric delay.
- LOS and Vertical Conversion: Converts meters to millimeters, then projects LOS to vertical using the cosine of the incidence angle; annualizes over the baseline period.
- Persistent Scatterer Filtering: Applies strict coherence thresholds and subsidence rate cutoffs to isolate stable ground targets.
- Alert Generation: Computes distances to the corridor centerline, assigns buffer zones, classifies severity, and writes GeoJSON alerts.
- Visualization and Advisory: Streamlit UI renders telemetry maps, inspector metrics, trend sparklines, and downloadable PDF advisories.

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)
- [process_radar.py:56-62](file://scripts/process_radar.py#L56-L62)
- [process_radar.py:64-118](file://scripts/process_radar.py#L64-L118)
- [app.py:411-444](file://app.py#L411-L444)

## Architecture Overview
The radar processing pipeline follows a clear sequence:
1. Load corridor vector and clip InSAR displacement and coherence rasters within a fixed buffer around the corridor.
2. Apply APS correction by fitting and removing a planar ramp across high-coherence reference scatterers.
3. Convert displacement to LOS (mm) and derive vertical displacement using the incidence angle; compute annualized rates.
4. Filter persistent scatterers using coherence thresholds and subsidence rate criteria.
5. Compute geometry-based attributes (distance to centerline, buffer zone), classify severity, and generate GeoJSON alerts.
6. Visualize alerts in Streamlit, provide inspector details, and export executive advisories.

```mermaid
sequenceDiagram
participant Proc as "Radar Processor"
participant Rast as "Raster I/O"
participant Corr as "Corridor Vector"
participant APS as "APS Corrector"
participant Conv as "LOS/Vertical Converter"
participant Filt as "Scatterer Filter"
participant Out as "Alert Writer"
participant UI as "Streamlit App"
Proc->>Corr : Load corridor
Proc->>Rast : Clip disp & corr rasters
Proc->>APS : Fit planar ramp on high-coherence pixels
APS-->>Proc : Detrended displacement + bias
Proc->>Conv : Convert m->mm, LOS->vertical, annualize
Conv-->>Proc : LOS mm, vertical mm, annual rates
Proc->>Filt : Apply coherence & rate thresholds
Filt-->>Proc : Candidate pixel indices
Proc->>Out : Compute distance, zone, severity, write GeoJSON
UI->>Out : Read alerts
UI-->>UI : Render map, inspector, PDF advisory
```

**Diagram sources**
- [process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [app.py:447-459](file://app.py#L447-L459)

## Detailed Component Analysis

### Atmospheric Phase Screen (APS) Correction
The APS correction removes a regional tropospheric water vapor ramp modeled as a 2D plane across image coordinates. The implementation:
- Selects valid pixels where coherence exceeds a threshold and displacement is not NaN
- Builds a design matrix with row index, column index, and intercept
- Solves a least-squares fit to estimate plane coefficients
- Subtracts the fitted plane from the full displacement grid
- Returns the detrended displacement and median APS bias in millimeters

Mathematical formulation:
- Model: z(r, c) = a·r + b·c + c0
- Coefficients {a, b, c0} are estimated via least squares on high-coherence pixels
- Detrended displacement: d'(r, c) = d(r, c) - (a·r + b·c + c0)

```mermaid
flowchart TD
Start(["Start"]) --> Mask["Mask valid pixels<br/>coherence >= threshold AND not NaN"]
Mask --> CheckCount{"Enough pixels?"}
CheckCount --> |No| ReturnOriginal["Return original displacement<br/>bias = 0"]
CheckCount --> |Yes| BuildMatrix["Build design matrix [r, c, 1]"]
BuildMatrix --> SolveLS["Least-squares solve for coeffs"]
SolveLS --> ComputePlane["Compute plane over full grid"]
ComputePlane --> Subtract["Subtract plane from displacement"]
Subtract --> BiasEst["Estimate median APS bias (mm)"]
BiasEst --> End(["End"])
ReturnOriginal --> End
```

**Diagram sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)

**Section sources**
- [process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)

### Persistent Scatterer Filtering
The filter isolates stable ground targets using:
- Primary coherence threshold: 0.65
- Secondary fallback threshold: 0.50 if no candidates at the primary threshold
- Subsidence rate cutoff: annual LOS ≤ -10 mm/yr (primary), or ≤ -5 mm/yr (fallback)
- Spatial proximity: only points within 60 m of the corridor centerline are considered

Implementation highlights:
- Boolean mask combining coherence and rate conditions
- Fallback logic when no candidates meet primary thresholds
- Sampling step to limit output features (up to 12 alerts)

```mermaid
flowchart TD
S(["Start"]) --> M1["Primary mask:<br/>coherence >= 0.65 AND annual_los <= -10 mm/yr"]
M1 --> C1{"Any candidates?"}
C1 --> |Yes| Keep1["Keep primary candidates"]
C1 --> |No| M2["Fallback mask:<br/>coherence >= 0.50 AND annual_los <= -5 mm/yr"]
M2 --> C2{"Any candidates?"}
C2 --> |Yes| Keep2["Use fallback candidates"]
C2 --> |No| None["No alerts generated"]
Keep1 --> Sample["Sample up to 12 points"]
Keep2 --> Sample
Sample --> Prox["Filter within 60m of centerline"]
Prox --> End(["End"])
None --> End
```

**Diagram sources**
- [process_radar.py:56-62](file://scripts/process_radar.py#L56-L62)
- [process_radar.py:64-72](file://scripts/process_radar.py#L64-L72)

**Section sources**
- [process_radar.py:56-72](file://scripts/process_radar.py#L56-L72)

### Line-of-Sight to Vertical Displacement Conversion
Conversion steps:
- Convert meters to millimeters: d_mm = d_m × 1000
- Compute vertical component using incidence angle θ: d_vert = d_LOS / cos(θ)
- Annualize over baseline period T days: rate_annual = d × (365 / T)

Key parameters:
- Incidence angle θ = 39.2° (Sentinel-1 IW mid-swath)
- Baseline period T typically set to 12 days for rapid assessment

```mermaid
flowchart TD
A(["Input: detrended_disp_m"]) --> ToMM["Convert to mm: d_mm = d_m * 1000"]
ToMM --> CosTheta["cos_theta = cos(39.2°)"]
CosTheta --> Vert["Vertical: d_vert = d_LOS / cos_theta"]
Vert --> Annualize["Annualize: rate = d * (365 / baseline_days)"]
Annualize --> B(["Output: annual_los_mm_yr, annual_vert_mm_yr"])
```

**Diagram sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

**Section sources**
- [process_radar.py:49-54](file://scripts/process_radar.py#L49-L54)

### Severity Classification and Buffer Zones
Severity rules:
- CRITICAL if:
  - LOS rate ≤ -15 mm/yr and distance to centerline ≤ 35 m, OR
  - LOS rate ≤ -25 mm/yr regardless of distance
- WARNING otherwise

Buffer zones:
- Inner Foundation Core: distance ≤ 30 m
- Outer Geotech Shear Zone: 30–60 m

These rules drive maintenance recommendations and visual indicators in the UI.

```mermaid
flowchart TD
Start(["Start"]) --> RateDist["Read los_rate and dist_to_centerline"]
RateDist --> CritCheck{"los_rate <= -15 AND dist <= 35?"}
CritCheck --> |Yes| SetCrit["severity = CRITICAL"]
CritCheck --> |No| AltCrit{"los_rate <= -25?"}
AltCrit --> |Yes| SetCrit
AltCrit --> |No| SetWarn["severity = WARNING"]
SetCrit --> ZoneInner{"dist <= 30?"}
SetWarn --> ZoneOuter{"dist <= 30?"}
ZoneInner --> |Yes| LabelInner["buffer_zone = Inner Foundation Core"]
ZoneInner --> |No| LabelOuter["buffer_zone = Outer Geotech Shear Zone"]
ZoneOuter --> |Yes| LabelInner
ZoneOuter --> |No| LabelOuter
LabelInner --> End(["End"])
LabelOuter --> End
```

**Diagram sources**
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

**Section sources**
- [process_radar.py:79-80](file://scripts/process_radar.py#L79-L80)

### Automated Alert Generation
Alert generation produces GeoJSON features with:
- Geometry: WGS84 point coordinates
- Properties:
  - id, hazard_type, severity, metric string
  - numeric_val (annual LOS rate), delta_12d_mm (displacement over baseline)
  - vertical_rate_mm_yr, coherence, dist_to_centerline_m
  - buffer_zone, asset_id, sensor, date_detected, baseline_days
  - recommendation text based on severity and distance
  - trend_dates and trend_values for linear projection

Sampling strategy limits output to a maximum number of alerts per run.

```mermaid
flowchart TD
S(["Start"]) --> Loop["Iterate candidate pixels"]
Loop --> Proj["Transform raster coords to UTM Point"]
Proj --> Dist["Compute distance to centerline"]
Dist --> Within{"Within 60m?"}
Within --> |No| Next["Next pixel"]
Within --> |Yes| Reproj["Reproject to WGS84"]
Reproj --> Props["Assemble properties and severity"]
Props --> Append["Append feature to list"]
Append --> Limit{"Reached max alerts?"}
Limit --> |Yes| Write["Write GeoJSON"]
Limit --> |No| Loop
Write --> E(["End"])
```

**Diagram sources**
- [process_radar.py:64-118](file://scripts/process_radar.py#L64-L118)

**Section sources**
- [process_radar.py:64-118](file://scripts/process_radar.py#L64-L118)

### Visualization and Executive Advisory
The Streamlit app:
- Loads sector catalogs mapping corridors and alerts
- Normalizes GeoJSON into a DataFrame with standardized fields
- Renders a geospatial map with layers for corridor paths and telemetry scatter points
- Provides an inspector panel showing fused metrics (InSAR shift, NDWI soil saturation, NDMI stress, coherence)
- Generates trend sparklines and actionable directives
- Exports CSV work orders and single-page PDF advisories per station

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit App"
participant Loader as "GeoJSON Loader"
participant Map as "PyDeck Map"
participant Insp as "Inspector Panel"
participant PDF as "PDF Generator"
User->>UI : Select sector and filters
UI->>Loader : Load alerts and corridor
Loader-->>UI : DataFrame of features
UI->>Map : Render layers
User->>Map : Click station
Map-->>UI : Selected station ID
UI->>Insp : Populate metrics and trends
User->>UI : Download PDF
UI->>PDF : Generate advisory bytes
PDF-->>User : Advisory PDF file
```

**Diagram sources**
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:572-638](file://app.py#L572-L638)

**Section sources**
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:572-638](file://app.py#L572-L638)

## Dependency Analysis
External libraries used:
- streamlit, pydeck, matplotlib, folium, streamlit-folium, plotly for visualization and interactivity
- geopandas, shapely for vector operations and geometry handling
- rasterio for raster I/O and masking
- numpy, pandas for numerical and tabular processing

```mermaid
graph TB
Libs["Python Libraries"]
NP["numpy"]
GD["geopandas"]
RS["rasterio"]
SH["shapely"]
PD["pandas"]
ST["streamlit"]
PY["pydeck"]
ML["matplotlib"]
FL["folium"]
SF["streamlit-folium"]
PL["plotly"]
Libs --> NP
Libs --> GD
Libs --> RS
Libs --> SH
Libs --> PD
Libs --> ST
Libs --> PY
Libs --> ML
Libs --> FL
Libs --> SF
Libs --> PL
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
Strategies applied and recommended:
- Spatial clipping and masking: Only process rasters within a corridor buffer to reduce memory footprint and computation time
- Coherence-based pixel selection: Reduces the number of pixels used for APS fitting and alert generation
- Sampling step for alerts: Limits the number of output features to a manageable size
- Vectorized NumPy operations: Efficient least-squares fitting and array arithmetic
- Streamlit caching: Memoized functions for GeoJSON loading and DataFrame building to avoid recomputation

Additional recommendations:
- Use chunked raster reading for very large scenes
- Precompute and cache corridor buffers and reprojections
- Downsample rasters for interactive exploration; use full resolution for final outputs
- Parallelize independent tasks (e.g., multiple sectors) using multiprocessing or joblib

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing input files: Ensure corridor and alert GeoJSON files exist and are non-empty; the app validates presence and stops with an error if missing
- No alerts generated:
  - Check coherence thresholds and subsidence rate cutoffs; consider relaxing thresholds if too strict
  - Verify baseline_days parameter affects annualization; incorrect values can suppress candidates
- Coordinate system mismatches:
  - Ensure corridor vector CRS matches raster CRS before buffering and masking
  - Reproject points to WGS84 for GeoJSON output
- APS correction fails:
  - If fewer than minimum valid pixels are available, the function returns original displacement with zero bias; verify coherence threshold and data quality
- Visualization errors:
  - Confirm PyDeck layers are correctly configured and data types match expected formats
  - Validate that selected station IDs exist in the DataFrame

Operational checks:
- Validate that raster metadata includes nodata values and correct CRS
- Confirm that alerts GeoJSON has required properties for the UI (severity, numeric_val, coherence, etc.)

**Section sources**
- [app.py:447-459](file://app.py#L447-L459)
- [process_radar.py:17-20](file://scripts/process_radar.py#L17-L20)
- [process_radar.py:33-43](file://scripts/process_radar.py#L33-L43)

## Conclusion
The radar processing engine delivers a robust, production-ready workflow for Sentinel-1 InSAR analysis:
- APS correction mitigates regional tropospheric effects using a planar model fitted on high-coherence pixels
- Persistent scatterer filtering ensures reliable detection of stable ground targets
- LOS-to-vertical conversion uses geometric corrections grounded in the satellite’s incidence angle
- Automated alert generation integrates spatial proximity, severity classification, and actionable recommendations
- The Streamlit interface provides intuitive visualization, inspector details, and executive advisory exports

For large-scale deployments, adopt the performance strategies outlined above and ensure rigorous validation of inputs and outputs.

[No sources needed since this section summarizes without analyzing specific files]