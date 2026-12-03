# Reporting and Export Engine

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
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
This document explains the reporting and export capabilities of the platform, focusing on:
- Executive advisory PDF generation using Matplotlib with brand-consistent dark-mode styling, vector graphics preservation, and automated station detail inclusion.
- CSV export for work order management systems, field team distribution formats, and maintenance scheduling support.
- The generate_executive_advisory_pdf function that produces single-page PDFs containing station metadata, fused telemetry metrics, severity postures, and maintenance action directives.
- Practical guidance for template customization, file naming conventions, integration patterns with external work order systems, and common issues such as font rendering and file size optimization.

## Project Structure
The reporting and export features are implemented within the main Streamlit application. Key responsibilities:
- Data ingestion and sector filtering prepare a normalized DataFrame of station alerts.
- The inspector UI selects a station row to drive both visualizations and exports.
- Two export actions are exposed:
  - CSV queue export for work orders and field teams.
  - Single-page executive advisory PDF download per selected station.

```mermaid
graph TB
UI["Streamlit Inspector UI"] --> CSVExport["CSV Export Button<br/>Exports filtered stations"]
UI --> PDFExport["PDF Advisory Button<br/>Generates per-station PDF"]
PDFExport --> PDFGen["generate_executive_advisory_pdf()<br/>Matplotlib single-page PDF"]
CSVExport --> DF["Filtered Station DataFrame"]
PDFGen --> BytesIO["io.BytesIO Buffer"]
BytesIO --> Download["Browser Download"]
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

**Section sources**
- [app.py:302-388](file://app.py#L302-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

## Core Components
- Executive Advisory PDF Generator
  - Creates a single-page, vector-based PDF memo using Matplotlib.
  - Applies brand-consistent dark background and color-coded severity posture.
  - Includes station metadata (ID, asset name, hazard classification), corridor stationing, and fused telemetry metrics (InSAR shift, NDWI soil saturation, NDMI stress, coherence).
  - Embeds maintenance action directive text from the station record.
  - Returns bytes suitable for direct browser download via Streamlit.

- CSV Export for Work Orders
  - Exports the currently filtered station DataFrame to UTF-8 encoded CSV.
  - Uses a consistent file naming convention including the sector type.
  - Suitable for import into work order management systems or field team distribution workflows.

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

## Architecture Overview
The reporting pipeline is event-driven by user interactions in the inspector panel:
- User selects a station (either via map click or dropdown).
- The selected station row drives:
  - Visual metrics and sparkline chart.
  - Maintenance directive display.
  - Export buttons for CSV and PDF.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Inspector UI"
participant Gen as "generate_executive_advisory_pdf()"
participant Buf as "io.BytesIO"
participant DL as "Download Handler"
User->>UI : Select station
UI->>UI : Build CSV payload from filtered DataFrame
UI->>DL : Trigger CSV download
User->>UI : Click DOWNLOAD PDF ADVISORY
UI->>Gen : Generate PDF bytes for selected station
Gen->>Buf : Save figure to buffer
Buf-->>Gen : PDF bytes
Gen-->>UI : Return bytes
UI->>DL : Trigger PDF download
```

**Diagram sources**
- [app.py:767-788](file://app.py#L767-L788)
- [app.py:411-444](file://app.py#L411-L444)

## Detailed Component Analysis

### Executive Advisory PDF Generation
The PDF generator constructs a compact, professional memorandum tailored for field and executive audiences. It uses Matplotlib to render text-only content with precise layout control, ensuring crisp vector output when printed or zoomed.

Key behaviors:
- Figure setup: A4-like width with a custom height, dark background matching brand tokens.
- Axis configuration: Full-width axes turned off to create a clean memo canvas.
- Severity posture: Color-coded based on CRITICAL/WARNING/NOMINAL.
- Station metadata: ID, asset nomenclature, hazard classification, corridor stationing, and right-of-way offset.
- Fused telemetry metrics: InSAR displacement, NDWI soil saturation, NDMI moisture/stress index, and coherence percentage.
- Maintenance directive: Displays the recommendation string from the station record.
- Output: Saves to an in-memory buffer and returns bytes for Streamlit’s download button.

```mermaid
flowchart TD
Start(["Function Entry"]) --> Setup["Create Matplotlib Figure<br/>Set Dark Background"]
Setup --> ParseSeverity["Read Severity Posture<br/>Map Color"]
ParseSeverity --> AddHeader["Add Brand Header<br/>Sector Name"]
AddHeader --> AddStationMeta["Add Station Metadata<br/>ID, Asset, Hazard, Stationing"]
AddStationMeta --> AddMetrics["Add Fused Telemetry Metrics<br/>InSAR, NDWI, NDMI, Coherence"]
AddMetrics --> AddDirective["Add Maintenance Action Directive"]
AddDirective --> SavePDF["Save to BytesIO Buffer<br/>Format PDF"]
SavePDF --> End(["Return Bytes"])
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)

Practical customization points:
- Brand styling: Adjust face colors, typography sizes, and spacing within the figure to align with updated design tokens.
- Content sections: Insert additional fields from the station row (e.g., sensor provenance, confidence scores) before saving.
- Page dimensions: Modify figsize to fit more content or adhere to specific print layouts.

File naming convention:
- Generated files use a pattern like Claro_Advisory_{station_id}.pdf, ensuring clear association with the source station.

Integration notes:
- The returned bytes can be forwarded to external services (e.g., email, document management, or archival systems) after the Streamlit download step.

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)

### CSV Export for Work Order Management
The CSV export provides a structured dataset of the currently filtered stations, enabling downstream processing by work order management systems and field operations.

Key behaviors:
- Data source: The filtered DataFrame reflecting active layer and severity filters.
- Encoding: UTF-8 to ensure compatibility across platforms and systems.
- File naming: Claro_WorkOrders_{sector_type}.csv, where sector_type indicates utility or IPP contexts.
- Use cases:
  - Import into CMMS/EAM systems for work order creation.
  - Distribution to field teams for inspection and maintenance planning.
  - Scheduling tools for prioritizing critical and warning stations.

```mermaid
flowchart TD
Start(["User Clicks EXPORT CSV QUEUE"]) --> Filter["Use Current Filtered DataFrame"]
Filter --> Encode["Encode as UTF-8 CSV"]
Encode --> Name["Apply Naming Convention<br/>Claro_WorkOrders_{sector_type}.csv"]
Name --> Download["Trigger Browser Download"]
```

**Diagram sources**
- [app.py:767-788](file://app.py#L767-L788)

Field team distribution format considerations:
- Columns include identifiers, location proxies (corridor_km), hazard classification, severity, metric summary, and recommendation text.
- Teams can sort by severity and corridor stationing to prioritize dispatch.

External system integration examples:
- Map CSV columns to work order fields (asset_id → equipment ID, severity → priority, recommendation → task description).
- Automate ingestion via scheduled jobs or API endpoints that accept CSV payloads.

**Section sources**
- [app.py:767-788](file://app.py#L767-L788)

### Data Preparation and Filtering Context
The reporting components rely on a normalized DataFrame built from GeoJSON alert features. This ensures consistent fields for both CSV export and PDF generation.

Highlights:
- Normalization includes severity mapping, default values, sensor flags, numeric metrics, and recommendations.
- Filtering supports sensor layers (InSAR/Optical) and severity selection.
- The inspector UI defaults to a critical station if available, improving immediate focus for reporting.

**Section sources**
- [app.py:318-388](file://app.py#L318-L388)
- [app.py:465-476](file://app.py#L465-L476)

## Dependency Analysis
The reporting engine depends on:
- Matplotlib for PDF generation and vector graphics.
- Pandas for DataFrame operations and CSV serialization.
- Streamlit for UI controls and download handling.
- io module for in-memory buffer handling during PDF export.

```mermaid
graph LR
App["app.py"] --> MPL["matplotlib.pyplot"]
App --> PD["pandas.DataFrame"]
App --> ST["streamlit.download_button"]
App --> IO["io.BytesIO"]
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [app.py:7-14](file://app.py#L7-L14)

## Performance Considerations
- Vector PDFs: The advisory PDF is text-only and vector-based, keeping file sizes small while preserving crispness at any zoom level.
- Avoid embedding large images: Keep the PDF free of raster images to minimize size and improve field distribution efficiency.
- Efficient buffering: Using io.BytesIO avoids disk I/O overhead during generation.
- Minimal plotting: The PDF generator does not render complex charts; it focuses on concise textual information.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Font rendering problems in PDFs:
  - Ensure the environment has the fonts referenced by the application or rely on default Matplotlib fonts.
  - If custom fonts are required, install them in the runtime environment and verify availability.
- Blank or black PDF pages:
  - Confirm that the figure facecolor and axis settings are applied correctly.
  - Validate that the save operation targets the correct buffer and format.
- Large file sizes:
  - Avoid embedding high-resolution images in the PDF.
  - Prefer vector text and simple shapes over rasterized plots.
- CSV encoding errors:
  - Ensure UTF-8 encoding is used consistently when exporting.
  - Verify that special characters in recommendations do not break downstream parsers.

Operational checks:
- Verify that the selected station row contains all expected fields (severity, asset_id, hazard_type, corridor_km, dist_to_centerline_m, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, recommendation).
- Confirm that the filtered DataFrame is non-empty before attempting CSV export.

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

## Conclusion
The reporting and export engine delivers two primary outputs:
- A professional, brand-aligned executive advisory PDF per station, generated with Matplotlib and optimized for vector fidelity and compact file size.
- A CSV export of filtered stations designed for work order management systems and field team distribution.

These capabilities enable actionable insights to flow directly from spaceborne telemetry analysis to operational workflows, supporting rapid decision-making and maintenance scheduling across infrastructure sectors.

[No sources needed since this section summarizes without analyzing specific files]