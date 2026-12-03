# Enterprise Reporting & Export Tools

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [standardize_alerts.py](file://standardize_alerts.py)
- [jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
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

## Introduction
This document explains the enterprise reporting and export capabilities of the Claro platform, focusing on:
- Executive advisory PDF generation for field operations with consistent branding and formatting
- CSV export functionality for work order management system integration
- Report structure including station identification, severity posture classification, fused telemetry metrics, and maintenance action directives
- Practical examples for generating field advisories, exporting work orders, and integrating with GIS platforms through standardized data formats
- Professional document formatting standards, brand consistency requirements, and automated distribution workflows for field team coordination

The implementation is built around a Streamlit application that ingests GeoJSON telemetry, normalizes alert records, visualizes geospatial data, and provides one-click exports for both CSV work-order queues and single-page vector PDF executive advisories.

## Project Structure
Claro’s reporting and export features are primarily implemented in the main application module, with supporting scripts providing dataset standardization and additional audit outputs.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["GeoJSON Alerts<br/>data/alerts_*.geojson"]
A --> C["Corridor Geometry<br/>data/corridor_*.geojson"]
A --> D["PDF Advisory Generator<br/>generate_executive_advisory_pdf()"]
A --> E["CSV Work Order Export<br/>EXPORT CSV QUEUE"]
F["Dataset Standardizer<br/>standardize_alerts.py"] --> B
G["Multispectral Audit Script<br/>scripts/jhimpir_multispectral_audit.py"] --> B
H["Sector Catalog Validator<br/>scripts/verify_app_sectors.py"] --> A
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:470-534](file://scripts/jhimpir_multispectral_audit.py#L470-L534)
- [verify_app_sectors.py:1-21](file://scripts/verify_app_sectors.py#L1-L21)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [jhimpir_multispectral_audit.py:470-534](file://scripts/jhimpir_multispectral_audit.py#L470-L534)
- [verify_app_sectors.py:1-21](file://scripts/verify_app_sectors.py#L1-L21)

## Core Components
- Sector catalog and configuration: Defines monitoring sectors, corridor files, alerts datasets, and sector type (utility or IPP).
- Data ingestion and normalization: Loads GeoJSON, resolves fallback paths, and builds a DataFrame with normalized fields for mapping and inspection.
- Executive advisory PDF generator: Produces a branded, single-page vector PDF memorandum per selected station.
- CSV export engine: Exports filtered telemetry as a CSV queue suitable for work order management systems.
- Inspector UI and KPI cards: Presents fused telemetry metrics, severity posture, right-of-way offset gauges, and maintenance directives.

Key responsibilities:
- Consistent branding via dark theme tokens and typography
- Standardized report sections: station ID, asset nomenclature, hazard classification, corridor stationing, fused telemetry, and maintenance directive
- Automated distribution hooks via download buttons for immediate field team handoff

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)

## Architecture Overview
The reporting pipeline integrates data loading, filtering, visualization, and export into a cohesive workflow.

```mermaid
sequenceDiagram
participant User as "Field Operator"
participant App as "Streamlit App<br/>app.py"
participant Loader as "GeoJSON Loader<br/>load_geojson_with_mtime()"
participant Builder as "DataFrame Builder<br/>build_sector_dataframe()"
participant PDF as "PDF Generator<br/>generate_executive_advisory_pdf()"
participant Export as "CSV Export<br/>st.download_button()"
User->>App : Select sector and filters
App->>Loader : Load corridor and alerts GeoJSON
Loader-->>App : Raw GeoJSON payloads
App->>Builder : Normalize features to DataFrame
Builder-->>App : Normalized telemetry DataFrame
User->>App : Click station scatterer
App->>App : Update inspector selection
User->>App : Click EXPORT CSV QUEUE
App->>Export : Encode filtered DataFrame to CSV
Export-->>User : Downloadable CSV file
User->>App : Click DOWNLOAD PDF ADVISORY
App->>PDF : Generate vector PDF for selected station
PDF-->>User : Downloadable PDF advisory
```

**Diagram sources**
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)

## Detailed Component Analysis

### Executive Advisory PDF Generation
The PDF generator creates a professional, single-page memorandum aligned with Claro’s brand tokens. It includes:
- Header branding and sector context
- Station identification and severity posture
- Asset nomenclature and hazard classification
- Corridor stationing and right-of-way offset
- Fused telemetry metrics: InSAR shift, NDWI soil saturation, NDMI stress index, coherence percentage
- Maintenance action directive text
- Footer attribution referencing the dual-sensor engine

```mermaid
flowchart TD
Start(["Generate Advisory Entry"]) --> Setup["Create Figure and Axes<br/>Set Brand Colors"]
Setup --> Severity["Resolve Severity Posture<br/>Map Color Tokens"]
Severity --> Header["Render Header and Sector Context"]
Header --> StationInfo["Write Station ID, Asset, Hazard, Stationing"]
StationInfo --> Telemetry["Compose Fused Telemetry Line"]
Telemetry --> Directive["Append Maintenance Action Directive"]
Directive --> Save["Save Vector PDF Bytes"]
Save --> End(["Return PDF Payload"])
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)

Practical example:
- For a critical infrastructure alert at a transmission line tower, select the corresponding station in the inspector, then click “DOWNLOAD PDF ADVISORY” to receive a branded memo containing station ID, severity posture, fused telemetry, and actionable maintenance guidance.

Professional document formatting standards:
- Dark background matching app theme
- Consistent typography and spacing
- Severity color coding aligned with UI badges
- Clear section hierarchy and concise directive language

Brand consistency requirements:
- Use Claro header branding and sector naming
- Apply severity colors consistently across UI and PDF
- Include footer attribution referencing the dual-sensor engine

Automated distribution workflows:
- Immediate download from the UI enables direct email or ticket attachment
- File naming convention embeds advisory identifier for traceability

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)

### CSV Export for Work Order Management Integration
The CSV export converts the currently filtered telemetry DataFrame into a UTF-8 encoded CSV payload for immediate download. The filename encodes the sector type to distinguish utility versus IPP contexts.

```mermaid
flowchart TD
Start(["Export Queue Entry"]) --> Filter["Apply Layer and Severity Filters"]
Filter --> DataFrame["Filtered DataFrame Ready"]
DataFrame --> Encode["Encode DataFrame to CSV Bytes"]
Encode --> Filename["Construct Filename with Sector Type"]
Filename --> Download["Serve Download Button Response"]
Download --> End(["Work Orders CSV Delivered"])
```

**Diagram sources**
- [app.py:768-787](file://app.py#L768-L787)

Queue generation and maintenance scheduling support:
- Columns include station identifiers, asset IDs, corridor stationing, hazard types, severity posture, fused metric summaries, and recommendations
- Operators can filter by sensor layers and severity before export to target only actionable work orders
- The resulting CSV can be imported into work order management systems to auto-generate maintenance queues and schedule field audits

Practical example:
- After applying layer and severity filters, click “EXPORT CSV QUEUE” to obtain a CSV file named with the active sector type. Import this file into your work order system to create maintenance tickets for critical and warning stations along the corridor.

Integration with existing GIS platforms:
- The same GeoJSON inputs used by the app can be exported by auxiliary scripts, enabling interoperability with GIS tools
- Standardized fields such as id, asset_id, corridor_km, severity, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, dist_to_centerline_m, coherence, and recommendation ensure consistent schema across platforms

**Section sources**
- [app.py:768-787](file://app.py#L768-L787)
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)
- [jhimpir_multispectral_audit.py:470-534](file://scripts/jhimpir_multispectral_audit.py#L470-L534)

### Report Structure and Fields
The generated reports and exports follow a structured format designed for clarity and operational actionability.

Report sections:
- Station identification: Unique station ID and asset nomenclature
- Severity posture classification: CRITICAL, WARNING, NOMINAL with color-coded emphasis
- Fused telemetry metrics: InSAR displacement, NDWI soil saturation, NDMI moisture/stress index, coherence percentage
- Maintenance action directive: Concise, actionable guidance derived from telemetry analysis

Data fields included in exports:
- id, asset_id, hazard_type, severity, corridor_km, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, dist_to_centerline_m, coherence, recommendation

These fields enable downstream systems to:
- Classify risk posture automatically
- Compute maintenance priority based on severity and telemetry thresholds
- Route work orders to appropriate field teams with precise stationing and offset information

**Section sources**
- [app.py:326-388](file://app.py#L326-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:768-787](file://app.py#L768-L787)
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)

### Practical Examples

#### Generating Field Advisories for Critical Infrastructure Alerts
- Select the relevant sector and apply severity filters to isolate critical stations
- Choose the station from the inspector dropdown or click its scatterer on the map
- Click “DOWNLOAD PDF ADVISORY” to receive a branded memo containing station details, severity posture, fused telemetry, and maintenance directive
- Attach the PDF to an incident ticket or distribute directly to field supervisors

#### Exporting Work Orders for Utility Operations Teams
- Apply layer filters (InSAR and/or Optical) and severity filters to narrow the dataset to actionable items
- Click “EXPORT CSV QUEUE” to download a CSV file named with the sector type
- Import the CSV into your work order management system to generate maintenance queues and schedule inspections
- Use corridor stationing and right-of-way offset fields to guide field crews to precise locations

#### Integrating with Existing GIS Platforms Through Standardized Data Formats
- Use the standardized GeoJSON outputs produced by preprocessing scripts to feed GIS platforms
- Ensure field names match the expected schema (id, asset_id, corridor_km, severity, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, dist_to_centerline_m, coherence, recommendation)
- Map severity posture and hazard classification to GIS symbology for consistent visualization across dashboards

[No sources needed since this section synthesizes previously analyzed components]

## Dependency Analysis
The reporting and export features depend on core libraries for data manipulation, visualization, and PDF rendering.

```mermaid
graph LR
Streamlit["streamlit>=1.35.0"] --> App["app.py"]
PyDeck["pydeck>=0.9.0"] --> App
Matplotlib["matplotlib>=3.8.0"] --> App
Pandas["pandas>=2.2.0"] --> App
NumPy["numpy>=1.26.0"] --> App
GeoPandas["geopandas>=0.14.0"] --> Scripts["Processing Scripts"]
Rasterio["rasterio>=1.3.9"] --> Scripts
Shapely["shapely>=2.0.0"] --> Scripts
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)

## Performance Considerations
- Caching: GeoJSON loads are keyed by file modification time to avoid stale reads during repeated runs.
- Filtering: Layer and severity masks reduce dataset size before visualization and export, improving responsiveness.
- Vector PDF: Single-page vector graphics minimize file size while preserving crisp typography and layout.
- Memory usage: DataFrame construction is linear in the number of features; large corridors should be pre-filtered upstream if necessary.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file: If the alerts GeoJSON path cannot be resolved, the app stops with an error indicating the missing file. Ensure preprocessing scripts have run and the expected files exist under data/.
- Empty dataset: If the alerts file contains zero features, the app halts with an error. Validate the input GeoJSON and rerun standardization or processing scripts.
- Sensor layer mismatch: If no features match the selected sensor layers, the filtered DataFrame becomes empty. Adjust layer checkboxes to include InSAR and/or Optical layers.
- Severity filter empty: If no severities are selected, the filtered set is intentionally empty. Select at least one severity level to populate the inspector and exports.

Operational tips:
- Verify sector catalog entries point to valid corridor and alerts files
- Confirm that standardized alerts include required fields like severity, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, and recommendation
- Use the expandable telemetry table to inspect rows before exporting

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:465-476](file://app.py#L465-L476)
- [standardize_alerts.py:63-89](file://standardize_alerts.py#L63-L89)

## Conclusion
Claro’s enterprise reporting and export tools provide a cohesive workflow for producing professional field advisories and actionable work order queues. The executive advisory PDF enforces brand consistency and presents a clear, structured view of station identification, severity posture, fused telemetry, and maintenance directives. The CSV export supports seamless integration with work order management systems and GIS platforms through standardized data schemas. Together, these capabilities enable rapid, reliable coordination between control centers and field teams for critical infrastructure resilience.

[No sources needed since this section summarizes without analyzing specific files]