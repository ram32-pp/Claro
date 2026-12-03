# Configuration and Customization

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [.streamlit/config.toml](file://.streamlit/config.toml)
- [requirements.txt](file://requirements.txt)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [verify_10_of_10.py](file://verify_10_of_10.py)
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
This document explains how to configure and customize the Claro platform for different operational requirements. It covers Streamlit application settings, enterprise theme customization, layout optimization, processing parameter tuning (thresholds, buffer zones, sensor-specific calibration), sector catalog configuration, monitoring envelope customization, data source integration, validation, environment-specific settings, and deployment customization strategies. The goal is to enable operators to adapt the platform to utility grids, independent power producers, and other infrastructure types while maintaining consistent alerting, visualization, and reporting behavior.

## Project Structure
The repository is a Streamlit-based analytics and visualization application with:
- A main interactive dashboard in the application entry point.
- A Streamlit theme configuration file for enterprise branding.
- Processing scripts for radar (InSAR) and optical (Sentinel-2) telemetry that produce standardized alert datasets.
- Data standardization utilities to normalize heterogeneous inputs into a common schema.
- Validation scripts to ensure sectors and datasets are correctly configured.

```mermaid
graph TB
App["app.py<br/>Streamlit Dashboard"] --> Theme[".streamlit/config.toml<br/>Theme Settings"]
App --> Radar["scripts/process_radar.py<br/>InSAR Alert Processing"]
App --> Optical["scripts/process_optical.py<br/>Optical Alert Processing"]
App --> Standardizer["standardize_alerts.py<br/>Alert Schema Normalization"]
App --> Validator["scripts/verify_app_sectors.py<br/>Sector Validation"]
App --> Runtime["requirements.txt<br/>Runtime Dependencies"]
```

**Diagram sources**
- [app.py:1-25](file://app.py#L1-L25)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Streamlit Application Settings: Page title, icon, layout mode, sidebar state, and CSS overrides for enterprise dark theme.
- Sector Catalog: A mapping of monitoring sectors to corridor and alerts files, plus sector type used to adjust UI and thresholds.
- Layer Filters and Severity Selection: Interactive controls to toggle InSAR and Optical layers and filter by severity.
- ROI Simulator: Adjustable slider for prevented outage cost to compute risk ROI multiples.
- Data Ingestion and Caching: File path resolution, mtime-keyed caching for GeoJSON, and DataFrame normalization for map and inspector views.
- Visualization Layout: Two-column split with geospatial viewport and inspector panel; KPI cards tailored to sector type.
- Export Tools: CSV export and PDF advisory generation per station.

Key configuration areas:
- Streamlit page config and theme.
- Sector catalog entries and sector types.
- Sensor layer toggles and severity filters.
- ROI simulation parameters.
- Default coherence and offset values based on sector type.
- Buffer zone logic and severity classification rules in processing scripts.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:273-284](file://app.py#L273-L284)
- [app.py:286-299](file://app.py#L286-L299)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:485-551](file://app.py#L485-L551)
- [app.py:555-638](file://app.py#L555-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The platform integrates satellite-derived telemetry from two sensors:
- Sentinel-1 InSAR for ground displacement and subsidence.
- Sentinel-2 Optical for vegetation encroachment within right-of-way buffers.

Processing pipelines generate standardized alert features consumed by the dashboard. The app normalizes these features, applies sector-specific defaults, and renders interactive maps and inspectors.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "app.py"
participant Radar as "process_radar.py"
participant Optical as "process_optical.py"
participant Std as "standardize_alerts.py"
participant Data as "data/*.geojson"
User->>Radar : Run radar pipeline
Radar-->>Data : Write radar_alerts.geojson
User->>Optical : Run optical pipeline
Optical-->>Data : Write optical_alerts.geojson
User->>Std : Normalize multi-spectral alerts
Std-->>Data : Write standardized alerts
User->>App : Launch Streamlit
App->>Data : Load sector corridor + alerts
App->>App : Normalize & cache data
App-->>User : Render map, inspector, KPIs, exports
```

**Diagram sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [app.py:304-388](file://app.py#L304-L388)

## Detailed Component Analysis

### Streamlit Application Settings and Enterprise Theme
- Page configuration sets title, icon, wide layout, and expanded sidebar.
- CSS overrides enforce a dark enterprise theme, hide default Streamlit chrome, and style custom components like KPI cards and inspector metrics.
- Theme configuration file defines base theme, primary color, background colors, text color, border color, padding, and fonts.

Customization steps:
- Adjust page_title, page_icon, layout, and initial_sidebar_state in the application entry point.
- Modify .streamlit/config.toml to align brand colors, fonts, and spacing.
- Extend or replace CSS blocks to match corporate design systems.

Impact assessment:
- Dark theme improves contrast for geospatial visualizations and reduces glare in control rooms.
- Consistent typography and spacing improve readability across large dashboards.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Sector Catalog System and Monitoring Envelopes
- The sector catalog maps human-readable sector names to corridor and alerts file paths, plus a sector type ("utility" or "ipp").
- The app uses the selected sector to load corresponding datasets and adjust UI labels, KPIs, and inspector titles.
- Sector validation script ensures corridor and alerts files exist, contain features, and have required fields.

Adding a new infrastructure type:
- Add a new entry to the sector catalog with corridor and alerts paths and a descriptive type.
- Ensure alerts dataset conforms to the normalized schema expected by the app.
- Optionally add sector-specific logic in the app for KPIs and inspector behavior.

Monitoring envelopes:
- Utility grid sectors use a 60-meter geotechnical envelope and default coherence around 0.72.
- IPP wind corridors use a 150-meter foundation breach envelope and default coherence around 0.78.
- Right-of-way offsets are displayed with gauges relative to sector-specific maximum envelopes.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:720-732](file://app.py#L720-L732)
- [scripts/verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [scripts/verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)

### Processing Parameter Tuning: Thresholds, Buffer Zones, Calibration
Radar (InSAR) processing:
- Atmospheric Phase Screen removal uses a coherence threshold to select reference scatterers.
- Persistent scatterer filtering uses coherence and annual LOS rate thresholds; a fallback mask relaxes thresholds if no candidates are found.
- Buffer zone around centerline is set to 60 meters; points beyond this are discarded.
- Severity classification combines LOS rate and distance to centerline to assign CRITICAL or WARNING.

Optical processing:
- Dual-season NDVI persistence thresholds separate woody canopy from seasonal crops within a 30-meter statutory RoW buffer.
- Severity assignment depends on mean NDVI exceeding a critical threshold.

Sensor-specific calibration:
- Incidence angle correction converts LOS displacement to vertical displacement.
- Baseline days parameter scales short-term deltas to annual rates.
- Coherence defaults vary by sector type to reflect typical signal quality.

Parameter adjustment procedures:
- Tune APS coherence threshold to balance noise reduction and sensitivity.
- Adjust persistent scatterer masks to capture more or fewer anomalies depending on terrain and season.
- Modify buffer widths to match local regulatory constraints or asset footprints.
- Calibrate incidence angle and baseline days for specific sensor configurations and revisit cycles.

Impact assessment:
- Lowering coherence thresholds increases false positives but may recover signals in low-coherence areas.
- Expanding buffer zones captures more peripheral impacts but can dilute focus on critical infrastructure cores.
- Tightening severity thresholds reduces false alarms but risks missing early warnings.

```mermaid
flowchart TD
Start(["Run Radar Pipeline"]) --> LoadCorridor["Load Corridor Geometry"]
LoadCorridor --> Buffer["Buffer Centerline by Zone Width"]
Buffer --> MaskRaster["Mask Raster to Buffer"]
MaskRaster --> APS["Remove APS Ramp<br/>Coherence Threshold"]
APS --> ComputeRates["Compute LOS & Vertical Rates"]
ComputeRates --> FilterPS["Filter Persistent Scatterers<br/>Coherence + Annual LOS"]
FilterPS --> Fallback{"Fallback Mask?"}
Fallback --> |Yes| RelaxThresholds["Relax Coherence & LOS Limits"]
Fallback --> |No| Classify["Classify Severity by Rate & Distance"]
RelaxThresholds --> Classify
Classify --> Output["Write Alerts GeoJSON"]
```

**Diagram sources**
- [scripts/process_radar.py:12-27](file://scripts/process_radar.py#L12-L27)
- [scripts/process_radar.py:29-57](file://scripts/process_radar.py#L29-L57)
- [scripts/process_radar.py:60-80](file://scripts/process_radar.py#L60-L80)
- [scripts/process_radar.py:82-118](file://scripts/process_radar.py#L82-L118)

**Section sources**
- [scripts/process_radar.py:10-27](file://scripts/process_radar.py#L10-L27)
- [scripts/process_radar.py:29-80](file://scripts/process_radar.py#L29-L80)
- [scripts/process_radar.py:82-118](file://scripts/process_radar.py#L82-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [app.py:359-364](file://app.py#L359-L364)

### Layout Optimization for Display Configurations
- Wide layout maximizes usable viewport area for geospatial maps and inspector panels.
- Zero-truncation flexbox KPI cards and metric bars ensure compact yet readable summaries.
- Two-column split allocates more width to the map and less to the inspector, suitable for command centers and laptops alike.
- Sidebar collapse/expand controls remain visible and styled consistently with the dark theme.

Customization steps:
- Adjust column ratios to emphasize either the map or inspector depending on operator preference.
- Modify KPI card dimensions and font sizes for high-resolution displays or projectors.
- Use Streamlit’s built-in responsive behaviors alongside custom CSS to optimize for various screen sizes.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)
- [app.py:555-558](file://app.py#L555-L558)

### Data Source Integration and Schema Normalization
- The app resolves primary or fallback file paths and caches GeoJSON keyed by modification time to avoid stale reads.
- Alerts are normalized into a DataFrame with standardized fields such as id, asset_id, hazard_type, severity, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, dist_to_centerline_m, corridor_km, has_insar, has_optical, metric, and recommendation.
- Standardization scripts inject or adjust fields to ensure consistent downstream processing and visualization.

Integration steps:
- Provide corridor and alerts GeoJSON files conforming to the expected schema.
- Use standardization utilities to harmonize heterogeneous inputs before loading into the app.
- Validate datasets using verification scripts to ensure completeness and correctness.

**Section sources**
- [app.py:304-388](file://app.py#L304-L388)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)

### Environment-Specific Settings and Deployment Customization
- Requirements specify minimum versions for Streamlit, PyDeck, Matplotlib, Folium, Plotly, GeoPandas, Rasterio, NumPy, Pandas, and Shapely.
- Runtime configuration file indicates Python version targets for deployment environments.
- Optional Earth Engine authentication uses environment variables for project identification when running optical pipelines.

Deployment customization:
- Pin dependency versions for reproducible builds.
- Configure environment variables for cloud services (e.g., Earth Engine project).
- Customize Streamlit theme and CSS for enterprise branding across deployments.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/process_optical.py:14-30](file://scripts/process_optical.py#L14-L30)

## Dependency Analysis
The application depends on:
- Streamlit for UI and interactivity.
- PyDeck for geospatial rendering.
- Matplotlib for static plots and PDF generation.
- GeoPandas and Rasterio for vector and raster processing.
- NumPy and Pandas for numerical and tabular operations.
- Shapely for geometric computations.

```mermaid
graph LR
App["app.py"] --> Streamlit["streamlit"]
App --> PyDeck["pydeck"]
App --> Matplotlib["matplotlib"]
Radar["process_radar.py"] --> GeoPandas["geopandas"]
Radar --> Rasterio["rasterio"]
Radar --> Shapely["shapely"]
Radar --> NumPy["numpy"]
Optical["process_optical.py"] --> EE["earthengine-api (optional)"]
Std["standardize_alerts.py"] --> JSON["json"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/process_optical.py:10-21](file://scripts/process_optical.py#L10-L21)
- [standardize_alerts.py:1-3](file://standardize_alerts.py#L1-L3)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)
- [scripts/process_optical.py:10-21](file://scripts/process_optical.py#L10-L21)
- [standardize_alerts.py:1-3](file://standardize_alerts.py#L1-L3)

## Performance Considerations
- Use mtime-keyed caching to prevent stale reads and reduce reprocessing overhead.
- Limit feature sampling in radar processing to maintain responsiveness.
- Prefer vectorized operations in NumPy/Pandas for faster normalization and filtering.
- Optimize map layers by disabling unnecessary pickable interactions when not needed.
- Keep GeoJSON files reasonably sized; consider tiling or aggregating alerts for very large corridors.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset files: The app checks for alerts and stops with an error if absent. Ensure processing scripts have run and outputs exist.
- Empty alerts dataset: If the alerts file contains zero features, the app halts. Verify processing thresholds and input data quality.
- Sector validation failures: Verification scripts assert corridor and alerts existence and non-empty features. Fix missing files or incorrect paths.
- Earth Engine authentication: Optical pipeline requires credentials; initialize or authenticate in the target environment.

Validation utilities:
- Sector verification ensures correct schema and presence of required fields.
- Additional checks validate corridor geometry and alert schema consistency.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/verify_app_sectors.py:23-60](file://scripts/verify_app_sectors.py#L23-L60)
- [verify_10_of_10.py:1-33](file://verify_10_of_10.py#L1-L33)

## Conclusion
Claro’s configuration and customization framework enables operators to tailor the platform to diverse operational contexts. By adjusting Streamlit settings, enterprise themes, sector catalogs, processing thresholds, buffer zones, and sensor calibrations, teams can align the system with their infrastructure types and regulatory requirements. Robust validation and environment-specific settings support reliable deployments, while flexible layouts and export tools enhance usability across display configurations and workflows.

[No sources needed since this section summarizes without analyzing specific files]