# Main Features Overview

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [.streamlit/config.toml](file://.streamlit/config.toml)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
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
Claro is a spaceborne infrastructure diagnostic platform that provides enterprise-grade monitoring for utility grid corridors, wind farm foundations, and substation assessment. It combines InSAR subsidence detection with vegetation encroachment monitoring to deliver actionable insights through an interactive geospatial dashboard. The system supports dynamic sector switching, dual-sensor fusion, real-time map selection, telemetry inspector panels, and executive report generation. It also includes zero-truncation UI design principles and responsive layout optimization for clarity across devices.

## Project Structure
The repository centers on a Streamlit application that orchestrates data ingestion, filtering, visualization, and export. Supporting scripts implement radar (InSAR) processing, optical (Sentinel-2) processing, alert standardization, and audit reporting. Data assets include corridor vectors and GeoJSON alerts for multiple sectors.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Sector Catalog & Sidebar Controls"]
A --> C["Data Ingestion & Mtime-Cached Loaders"]
A --> D["Geospatial Telemetry Viewport<br/>PyDeck Map"]
A --> E["Telemetry Inspector Panel"]
A --> F["Executive PDF Advisory Export"]
A --> G["CSV Work Order Export"]
H["Radar Processing<br/>scripts/process_radar.py"] --> I["InSAR Alerts GeoJSON"]
J["Optical Processing<br/>scripts/process_optical.py"] --> K["Vegetation Alerts GeoJSON"]
L["Alert Standardizer<br/>standardize_alerts.py"] --> M["Wind Sector Alerts GeoJSON"]
N["Merge Alerts<br/>scripts/merge_alerts.py"] --> O["Consolidated Alerts GeoJSON"]
P["Multispectral Audit<br/>scripts/jhimpir_multispectral_audit.py"] --> Q["Wind Corridor Assets & Reports"]
R["Sindhorb Analyzer<br/>scripts/sindhorb_analyzer.py"] --> S["Diagnostic Summary Plots"]
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:318-459](file://app.py#L318-L459)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [scripts/jhimpir_multispectral_audit.py:430-455](file://scripts/jhimpir_multispectral_audit.py#L430-L455)
- [scripts/sindhorb_analyzer.py:43-148](file://scripts/sindhorb_analyzer.py#L43-L148)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Core Components
- Multi-sector monitoring system supporting utility grid corridors, wind farm foundations, and substation assessment with dynamic sector switching via a sidebar catalog.
- Dual-sensor fusion combining Sentinel-1 InSAR subsidence detection and Sentinel-2 vegetation encroachment monitoring into a unified telemetry dataset.
- Interactive geospatial dashboard featuring real-time map selection, telemetry inspector panels, sparkline trend visualization, and severity-based prioritization.
- Enterprise export capabilities including CSV work order queues and single-page vector PDF executive advisories.
- Zero-truncation UI design using flexbox cards, clamp typography, and dark theme customization for maximum readability and responsive layout.

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:318-459](file://app.py#L318-L459)
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
Claro’s architecture integrates a Streamlit frontend with modular processing scripts. The app loads sector-specific corridor and alert datasets, normalizes them into a DataFrame, filters by sensor layers and severity, and renders a PyDeck map with selectable scatter points. The inspector panel shows fused metrics, right-of-way offset gauges, time-series sparklines, and action directives. Exports provide CSV and PDF outputs for operational workflows.

```mermaid
sequenceDiagram
participant User as "Operator"
participant App as "Streamlit App"
participant Loader as "GeoJSON Loader"
participant Mapper as "PyDeck Map"
participant Inspector as "Inspector Panel"
participant Exporter as "PDF/CSV Exporter"
User->>App : Select Monitoring Sector
App->>Loader : Resolve & Load Corridor + Alerts
Loader-->>App : Normalized DataFrame
App->>Mapper : Render PathLayer + ScatterplotLayer
User->>Mapper : Click Scatter Point
Mapper-->>App : Selected Station ID
App->>Inspector : Update Metrics, Gauges, Sparkline
User->>Exporter : Download CSV / PDF Advisory
Exporter-->>User : Work Orders CSV / Executive PDF
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:318-459](file://app.py#L318-L459)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Multi-Sector Monitoring System
- Dynamic sector switching is implemented via a catalog mapping sector names to corridor and alerts file paths, plus a sector type indicator (utility vs IPP).
- The sidebar allows toggling InSAR and Optical layers, selecting severity filters, and accessing ROI simulation controls.
- Sector-specific KPIs adapt to the selected type, showing turbine track span and foundation breaches for IPP or monitored corridor and subsidence metrics for utility grids.

```mermaid
flowchart TD
Start(["Select Sector"]) --> Catalog["Load Sector Catalog"]
Catalog --> Paths["Resolve Corridor & Alerts Paths"]
Paths --> Normalize["Normalize Alerts to DataFrame"]
Normalize --> Filter["Apply Sensor Layer & Severity Filters"]
Filter --> KPIs["Render Sector-Specific KPI Cards"]
KPIs --> End(["Ready for Map & Inspector"])
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:466-483](file://app.py#L466-L483)
- [app.py:495-553](file://app.py#L495-L553)

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:495-553](file://app.py#L495-L553)

### Dual-Sensor Fusion Capabilities
- Radar pipeline performs APS detrending, LOS-to-vertical conversion, persistent scatterer filtering, and severity classification based on distance from centerline and displacement rates.
- Optical pipeline uses dual-season Sentinel-2 composites to detect persistent woody canopy within a statutory Right-of-Way buffer, classifying hazards and generating recommendations.
- Merge script consolidates both feeds into a unified schema with normalized fields, sorting critical alerts first by magnitude.

```mermaid
flowchart TD
SAR["Sentinel-1 InSAR"] --> APS["APS Detrending"]
APS --> LOS["LOS Displacement"]
LOS --> Vertical["Vertical Conversion"]
Vertical --> Filter["Persistent Scatterer Filter"]
Filter --> Classify["Severity Classification"]
Opt["Sentinel-2 Optical"] --> Seasons["Dual-Season Composites"]
Seasons --> Canopy["Woody Canopy Detection"]
Canopy --> RoW["Right-of-Way Buffering"]
RoW --> OptClass["Hazard Classification"]
Classify --> Merge["Schema Consolidation"]
OptClass --> Merge
Merge --> Unified["Unified Alerts GeoJSON"]
```

**Diagram sources**
- [scripts/process_radar.py:12-118](file://scripts/process_radar.py#L12-L118)
- [scripts/process_optical.py:42-115](file://scripts/process_optical.py#L42-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

**Section sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:14-115](file://scripts/process_optical.py#L14-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Interactive Geospatial Dashboard
- The main viewport renders a PyDeck map with corridor paths and telemetry scatter points, enabling single-object selection.
- Map clicks sync directly to the inspector panel, updating station details, fused metrics, right-of-way offset gauge, and sparkline trends.
- The inspector prioritizes critical/warning alerts and displays maintenance directives per station.

```mermaid
sequenceDiagram
participant Map as "PyDeck Map"
participant State as "Session State"
participant Inspector as "Inspector Panel"
Map->>Map : Render PathLayer + ScatterplotLayer
User->>Map : Click Scatter Point
Map-->>State : Store Selected Station ID
State-->>Inspector : Provide Selected Station
Inspector->>Inspector : Compute Metrics, Gauge, Sparkline
Inspector-->>User : Display Directive & Actions
```

**Diagram sources**
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

### Executive Report Generation
- Single-page vector PDF advisories are generated per station, including hazard classification, severity posture, fused telemetry values, and maintenance directives.
- CSV exports provide filtered telemetry records suitable for integration with work order systems.

```mermaid
flowchart TD
Station["Selected Station Row"] --> PDFGen["Generate Executive PDF"]
Station --> CSVGen["Export CSV Queue"]
PDFGen --> PDFOut["Advisory PDF File"]
CSVGen --> CSVOut["Work Orders CSV File"]
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

### Practical Workflows

#### Transmission Line Corridor Monitoring
- Select a utility sector (e.g., Jamshoro-Karachi 500kV line).
- Enable InSAR layer to visualize subsidence scatterers along the corridor path.
- Use severity filters to focus on CRITICAL/WARNING alerts.
- Inspect station metrics, view right-of-way offset gauge, and download CSV for work orders.

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:466-483](file://app.py#L466-L483)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

#### Wind Turbine Foundation Assessment
- Select the IPP sector (Jhimpir 50MW Wind Corridor).
- Toggle Optical layer to monitor vegetation encroachment and soil saturation indicators.
- Review foundation breach alerts and peak NDWI moisture metrics.
- Generate advisory PDF for critical stations and export CSV for maintenance scheduling.

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:495-553](file://app.py#L495-L553)
- [standardize_alerts.py:17-89](file://standardize_alerts.py#L17-L89)
- [scripts/jhimpir_multispectral_audit.py:430-455](file://scripts/jhimpir_multispectral_audit.py#L430-L455)

#### Automated Alert Classification
- Radar pipeline applies APS detrending, LOS-to-vertical conversion, and persistent scatterer filtering to classify subsidence hazards.
- Optical pipeline uses dual-season phenological persistence to identify woody canopy intrusions within the Right-of-Way.
- Merge script consolidates alerts, sorts by severity and magnitude, and ensures consistent schema.

**Section sources**
- [scripts/process_radar.py:29-118](file://scripts/process_radar.py#L29-L118)
- [scripts/process_optical.py:42-115](file://scripts/process_optical.py#L42-L115)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

### Zero-Truncation UI Design Principles
- Flexbox-based KPI cards ensure labels and values remain fully visible without truncation.
- Clamp typography scales text responsively while preserving readability.
- Dark theme customization enhances contrast and reduces visual fatigue during extended analysis sessions.

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [.streamlit/config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Responsive Layout Optimization
- Wide layout mode maximizes usable viewport area.
- Two-column split layout balances map and inspector content.
- Sidebar controls are collapsible and styled for clear hierarchy.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:558-648](file://app.py#L558-L648)

### Enterprise Features
- CSV export for work order systems enables seamless integration with maintenance workflows.
- PDF advisory generation produces institutional-grade reports with hazard classification and directives.
- While direct GIS platform integration is not explicitly implemented in the app, standardized GeoJSON outputs facilitate interoperability with external GIS tools.

**Section sources**
- [app.py:767-788](file://app.py#L767-L788)
- [scripts/merge_alerts.py:40-76](file://scripts/merge_alerts.py#L40-L76)

## Dependency Analysis
Claro relies on Streamlit for the interactive interface, PyDeck for geospatial rendering, and matplotlib for chart generation. Additional libraries support geospatial operations, raster processing, and data manipulation.

```mermaid
graph TB
Streamlit["streamlit>=1.35.0"] --> App["app.py"]
PyDeck["pydeck>=0.9.0"] --> App
Matplotlib["matplotlib>=3.8.0"] --> App
Folium["folium>=0.16.0"] --> App
Plotly["plotly>=5.20.0"] --> App
GeoPandas["geopandas>=0.14.0"] --> Radar["process_radar.py"]
Rasterio["rasterio>=1.3.9"] --> Radar
NumPy["numpy>=1.26.0"] --> Radar
Pandas["pandas>=2.2.0"] --> App
Shapely["shapely>=2.0.0"] --> Radar
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)
- [scripts/process_radar.py:1-8](file://scripts/process_radar.py#L1-L8)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)

## Performance Considerations
- Mtime-keyed caching prevents stale reads and improves responsiveness when datasets change.
- Persistent scatterer filtering and APS detrending reduce noise and improve accuracy in InSAR analysis.
- Dual-season optical processing leverages cloud filtering and median compositing to isolate persistent vegetation features.
- Sorting alerts by severity and magnitude optimizes inspector prioritization and user workflow efficiency.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing dataset files trigger explicit error messages; ensure processing scripts have been run to generate required GeoJSON outputs.
- Earth Engine authentication may be required for optical processing; follow prompts to authenticate and initialize the session.
- If the map canvas appears blank, verify that the Carto provider is available and that no raw Mapbox style URLs are being passed without tokens.
- Validate alert schemas using provided verification utilities to ensure consistency across radar and optical feeds.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/process_optical.py:18-30](file://scripts/process_optical.py#L18-L30)
- [app.py:608-612](file://app.py#L608-L612)

## Conclusion
Claro delivers a comprehensive infrastructure monitoring solution that combines InSAR subsidence detection with vegetation encroachment analysis. Its multi-sector support, dual-sensor fusion, interactive dashboard, and enterprise exports make it suitable for utility grid corridors, wind farm foundations, and substation assessments. The zero-truncation UI and responsive layout ensure clarity and usability, while standardized outputs facilitate integration with operational workflows and GIS platforms.

[No sources needed since this section summarizes without analyzing specific files]