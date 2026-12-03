# Reporting and Export Capabilities

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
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
This document explains the reporting and export capabilities that support executive advisory generation and work order integration. It focuses on:
- PDF generation using Matplotlib for professional, brand-consistent executive memoranda
- CSV export for work order management systems and field team distribution
- Integration patterns with external systems
- Template customization and organizational branding
- Batch processing considerations across multiple stations or sectors

The system is a Streamlit application that ingests geospatial telemetry, visualizes it interactively, and exports two primary deliverables:
- A single-page vector PDF executive advisory per station
- A CSV queue file containing filtered telemetry records suitable for work order workflows

## Project Structure
At a high level, the repository contains:
- An interactive Streamlit application (app.py) providing UI, data loading, visualization, and export controls
- Supporting scripts for advanced analytics and charting
- Data assets (GeoJSON alerts and corridor geometries) consumed by the app
- Requirements defining dependencies including Matplotlib, Pandas, and Streamlit

```mermaid
graph TB
subgraph "Application"
APP["Streamlit App<br/>app.py"]
end
subgraph "Analytics Scripts"
AUDIT["Multispectral Audit<br/>scripts/jhimpir_multispectral_audit.py"]
SINDHORB["Sindhorb Analyzer<br/>scripts/sindhorb_analyzer.py"]
end
subgraph "Data"
ALERTS["Alerts GeoJSON"]
CORRIDOR["Corridor GeoJSON"]
end
APP --> ALERTS
APP --> CORRIDOR
AUDIT --> ALERTS
SINDHORB --> ALERTS
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/jhimpir_multispectral_audit.py:130-200](file://scripts/jhimpir_multispectral_audit.py#L130-L200)
- [scripts/sindhorb_analyzer.py:13-38](file://scripts/sindhorb_analyzer.py#L13-L38)

**Section sources**
- [app.py:1-25](file://app.py#L1-L25)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Executive Advisory PDF Generator: Produces a branded, single-page PDF memorandum per selected station using Matplotlib.
- CSV Export Queue: Exports the currently filtered telemetry dataset as a CSV file for downstream work order systems.
- Sector Catalog and Data Loading: Maps sector selections to corridor/alert datasets and normalizes features into a DataFrame.
- Inspector and Visualization: Provides an interactive map and inspector panel; includes sparkline plots and KPI cards.

Key responsibilities:
- Brand consistency via dark theme design tokens and consistent typography
- Professional formatting of executive documents
- Seamless export of actionable work orders

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-787](file://app.py#L767-L787)
- [app.py:325-388](file://app.py#L325-L388)

## Architecture Overview
The reporting and export workflow integrates UI interactions with backend data processing and Matplotlib-based rendering.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit UI<br/>app.py"
participant Loader as "Data Loader<br/>build_sector_dataframe()"
participant Renderer as "PDF Renderer<br/>generate_executive_advisory_pdf()"
participant Exporter as "CSV Exporter<br/>to_csv()"
User->>UI : Select sector, filters, and station
UI->>Loader : Load and normalize alerts
Loader-->>UI : DataFrame of telemetry
User->>UI : Click DOWNLOAD PDF ADVISORY
UI->>Renderer : Render PDF for selected station
Renderer-->>UI : Bytes payload
UI-->>User : Downloadable PDF file
User->>UI : Click EXPORT CSV QUEUE
UI->>Exporter : Convert filtered DataFrame to CSV
Exporter-->>UI : CSV bytes
UI-->>User : Downloadable CSV file
```

**Diagram sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-787](file://app.py#L767-L787)

## Detailed Component Analysis

### Executive Advisory PDF Generation
The PDF generator creates a compact, professional memorandum tailored to the selected station and sector. It uses Matplotlib to render text elements, severity badges, telemetry metrics, and maintenance directives onto a dark-themed page. The output is saved to an in-memory buffer and returned as bytes for download.

Key aspects:
- Page layout and branding: Dark background, header, section separators, and footer attribution
- Severity posture: Color-coded severity badge and status text
- Telemetry summary: InSAR shift, NDWI soil saturation, NDMI stress, and coherence percentage
- Maintenance directive: Actionable recommendation text included in the memo
- Vector PDF output: Ensures crisp text and scalable graphics

```mermaid
flowchart TD
Start(["Function Entry"]) --> InitFig["Initialize Figure and Axes<br/>Set Dark Theme"]
InitFig --> ReadStation["Read Station Row<br/>Severity, Metrics, Recommendation"]
ReadStation --> BuildHeader["Build Header and Title<br/>Sector Name and Branding"]
BuildHeader --> AddFields["Add Fields:<br/>ID, Asset, Hazard, Stationing"]
AddFields --> AddTelemetry["Add Fused Telemetry Summary"]
AddTelemetry --> AddDirective["Add Maintenance Directive"]
AddDirective --> SavePDF["Save to Bytes Buffer<br/>Format=PDF"]
SavePDF --> End(["Return Bytes"])
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)

### CSV Export for Work Order Management
The CSV export provides a flat, tabular representation of the filtered telemetry dataset. It is intended for integration with work order management systems, field team distribution workflows, and maintenance scheduling tools.

Key aspects:
- Filtered dataset: Only rows matching current layer and severity filters are exported
- File naming convention: Includes sector type for easy identification
- UTF-8 encoding: Ensures compatibility with various systems
- Direct Streamlit download: No intermediate storage required

```mermaid
flowchart TD
Start(["Export Trigger"]) --> FilterCheck["Use Current Filters<br/>Layer + Severity"]
FilterCheck --> ToCSV["Convert DataFrame to CSV<br/>UTF-8 Encoding"]
ToCSV --> FileName["Generate Filename<br/>Claro_WorkOrders_{sector_type}.csv"]
FileName --> Deliver["Deliver via Streamlit Download Button"]
Deliver --> End(["File Ready"])
```

**Diagram sources**
- [app.py:767-787](file://app.py#L767-L787)

**Section sources**
- [app.py:767-787](file://app.py#L767-L787)

### Data Normalization and Sector Catalog
The application maps user-selected sectors to specific corridor and alert datasets. It then normalizes GeoJSON features into a standardized DataFrame with fields such as ID, asset nomenclature, hazard classification, severity, coordinates, corridor stationing, fused telemetry metrics, and recommendations.

Key aspects:
- Sector catalog: Defines corridor/alert paths and sector types (utility vs IPP)
- Robust path resolution: Supports multiple candidate paths and fallbacks
- Feature normalization: Ensures consistent fields and defaults for missing values
- Sensor detection: Flags whether InSAR and/or optical data are present

```mermaid
classDiagram
class SectorCatalog {
+dict mapping
+resolve(filepath) str
}
class DataLoader {
+load_geojson_with_mtime(filepath, mtime) dict
+build_sector_dataframe(alerts_filepath, mtime, default_type) DataFrame
}
class DataFrameRow {
+id
+asset_id
+hazard_type
+severity
+lon
+lat
+corridor_km
+numeric_val
+ndwi_soil_saturation
+ndmi_moisture_index
+coherence
+dist_to_centerline_m
+has_insar
+has_optical
+recommendation
}
SectorCatalog --> DataLoader : "provides paths"
DataLoader --> DataFrameRow : "produces rows"
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:325-388](file://app.py#L325-L388)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:325-388](file://app.py#L325-L388)

### Inspector Panel and Sparkline Plot
The inspector panel displays key metrics for the selected station, including a right-of-way offset gauge and a time-series sparkline plot rendered with Matplotlib. While not part of the export pipeline directly, these visuals inform the maintenance directive and severity posture shown in the PDF advisory.

Key aspects:
- Metric bar: InSAR shift, NDWI soil, NDMI stress, coherence
- Right-of-way gauge: Visualizes offset relative to sector-specific envelope
- Sparkline plot: Time-series trend with optional real dates/values or synthetic months

**Section sources**
- [app.py:693-757](file://app.py#L693-L757)

### Additional Analytics and Charting
Supporting scripts provide additional analytical outputs and charts:
- Multispectral audit script generates multi-panel executive charts and exports GeoJSON callsets
- Sindhorb analyzer processes raster data and produces diagnostic plots

These scripts complement the main application’s reporting capabilities but are separate from the interactive PDF/CSV export flow.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:470-495](file://scripts/jhimpir_multispectral_audit.py#L470-L495)
- [scripts/jhimpir_multispectral_audit.py:534-666](file://scripts/jhimpir_multispectral_audit.py#L534-L666)
- [scripts/sindhorb_analyzer.py:125-148](file://scripts/sindhorb_analyzer.py#L125-L148)

## Dependency Analysis
The application relies on several core libraries:
- Streamlit for UI and download buttons
- Matplotlib for PDF and chart rendering
- Pandas for data manipulation and CSV export
- PyDeck for interactive geospatial visualization
- Geopandas, Rasterio, Shapely for geospatial operations in supporting scripts

```mermaid
graph LR
STREAMLIT["streamlit"] --> APP["app.py"]
MATPLOTLIB["matplotlib"] --> APP
PANDAS["pandas"] --> APP
PYDECK["pydeck"] --> APP
GEOPANDAS["geopandas"] --> SCRIPTS["analytics scripts"]
RASTERIO["rasterio"] --> SCRIPTS
SHAPELY["shapely"] --> SCRIPTS
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Caching: The application uses Streamlit’s caching decorators to avoid reloading GeoJSON files on every rerun. Mtime keys ensure cache invalidation when underlying files change.
- Memory usage: PDF generation writes to an in-memory buffer; large datasets should be filtered before export to minimize memory footprint.
- Rendering efficiency: Sparkline plots are lightweight; avoid unnecessary re-renders by relying on Streamlit’s state management.
- I/O optimization: Prefer filtering at the DataFrame level before CSV export to reduce file size and improve downstream processing.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset files: If the expected alerts file is absent, the app stops with an error indicating which dataset is missing. Ensure preprocessing steps have generated the required GeoJSON files.
- Empty datasets: If the alerts file contains zero features, the app stops with an error. Validate the input data and processing pipeline.
- Sector selection mismatches: Verify that the sector catalog entries point to valid corridor and alerts files. Use the verification script to validate sector mappings.
- CSV export format: Ensure downstream systems accept UTF-8 encoded CSVs and handle the column set produced by the app.
- PDF readability: Confirm that the client environment supports vector PDFs and that any custom fonts or color schemes are acceptable for your organization’s standards.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/verify_app_sectors.py:1-21](file://scripts/verify_app_sectors.py#L1-L21)

## Conclusion
The reporting and export capabilities in this project provide a streamlined path from geospatial telemetry to actionable deliverables:
- Executive advisories in professionally formatted PDFs, driven by Matplotlib and aligned with brand guidelines
- CSV queues ready for integration with work order management systems and field team workflows
- Clear separation between interactive analysis and automated export, enabling both ad-hoc exploration and batch-oriented processing

For organizations needing further customization:
- Extend the sector catalog to include additional corridors and alert datasets
- Customize the PDF template to reflect different branding elements and report structures
- Implement batch processing loops over sectors or stations to generate multiple PDFs and consolidated CSVs programmatically

[No sources needed since this section summarizes without analyzing specific files]