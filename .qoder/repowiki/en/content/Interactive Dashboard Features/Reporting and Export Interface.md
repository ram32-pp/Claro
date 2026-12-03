# Reporting and Export Interface

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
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
This document explains the reporting and export interface for executive advisory PDF generation and CSV queue export within the infrastructure diagnostic platform. It focuses on:
- The generate_executive_advisory_pdf function that produces a professional, branded single-page PDF with hazard classification, severity posture, fused sensor metrics, and maintenance action directives.
- The CSV export mechanism for work order management systems, including field selection and formatting for downstream processing.
- The dual-button layout for equal-width actions, file naming conventions, and MIME type handling.
- Integration points with field operations workflows and maintenance scheduling systems.

## Project Structure
The application is implemented as a Streamlit web app. All core logic, UI, data ingestion, visualization, and export functionality are contained in a single module.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Sector Catalog & Filters"]
A --> C["Data Ingestion & Normalization"]
A --> D["Geospatial Viewport (PyDeck)"]
A --> E["Inspector Panel"]
A --> F["Export Actions"]
F --> G["CSV Queue Export"]
F --> H["Executive Advisory PDF"]
```

**Diagram sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-787](file://app.py#L650-L787)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [app.py:237-284](file://app.py#L237-L284)

## Core Components
- Sector catalog and filters: Select monitoring sector, toggle InSAR/Optical layers, filter by severity.
- Data normalization: GeoJSON features are normalized into a DataFrame with standardized fields for mapping and inspection.
- Geospatial viewport: PyDeck map layering corridor paths and telemetry scatter points with tooltips.
- Inspector panel: Station selection, fused metric display, right-of-way offset gauge, sparkline trend, and directive box.
- Export actions: Dual equal-width buttons to export CSV queue and download the executive advisory PDF.

Key responsibilities:
- Data pipeline: resolve files, load GeoJSON, build sector DataFrame, extract corridor paths.
- Visualization: render map and inspector components.
- Reporting: generate branded PDF advisory; export filtered telemetry as CSV.

**Section sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-787](file://app.py#L650-L787)

## Architecture Overview
The reporting and export flow integrates user interactions with data processing and output generation.

```mermaid
sequenceDiagram
participant User as "Field Operator"
participant UI as "Streamlit UI"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
participant Export as "Export Actions"
participant PDF as "PDF Generator"
participant CSV as "CSV Exporter"
User->>UI : Select sector, layers, severity
UI->>Map : Render telemetry scatter + corridor
User->>Map : Click station scatter
Map-->>UI : Selected station ID
UI->>Inspector : Update selected station row
User->>Export : Click EXPORT CSV QUEUE
Export->>CSV : Build CSV from filtered DataFrame
CSV-->>User : Download Claro_WorkOrders_{sector_type}.csv
User->>Export : Click DOWNLOAD PDF ADVISORY
Export->>PDF : Generate advisory PDF for selected station
PDF-->>User : Download Claro_Advisory_{station_id}.pdf
```

**Diagram sources**
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-787](file://app.py#L650-L787)
- [app.py:411-444](file://app.py#L411-L444)

## Detailed Component Analysis

### Executive Advisory PDF Generation
The generate_executive_advisory_pdf function creates a single-page vector PDF memorandum with:
- Branded header and sector context.
- Station identification, asset nomenclature, and hazard classification.
- Severity posture with color-coded emphasis.
- Corridor stationing and right-of-way offset.
- Fused telemetry line showing InSAR shift, NDWI soil saturation, NDMI moisture index, and coherence percentage.
- Maintenance action directive text.
- Footer attribution to the dual-sensor engine.

```mermaid
flowchart TD
Start(["Function Entry"]) --> InitFig["Initialize figure and axes<br/>Set dark background"]
InitFig --> ReadFields["Read severity, station fields<br/>Compute severity color"]
ReadFields --> Header["Render header and sector name"]
Header --> InfoBlock["Render station ID, severity posture,<br/>asset nomenclature, hazard classification,<br/>corridor stationing and RoW offset"]
InfoBlock --> TelemetryLine["Render fused telemetry line:<br/>InSAR shift, NDWI soil, NDMI, coherence"]
TelemetryLine --> Directive["Render maintenance action directive"]
Directive --> Footer["Render footer attribution"]
Footer --> SavePDF["Save figure to BytesIO as PDF"]
SavePDF --> End(["Return bytes payload"])
```

**Diagram sources**
- [app.py:411-444](file://app.py#L411-L444)

Implementation highlights:
- Uses matplotlib figure with custom dimensions and dark theme colors.
- Text elements include station metadata and fused metrics derived from the selected station row.
- Outputs a BytesIO buffer containing the PDF bytes for immediate download.

Integration points:
- Called when the user clicks the “DOWNLOAD PDF ADVISORY” button.
- Receives the selected station row and current sector name to populate the advisory.

File naming and MIME handling:
- File name: Claro_Advisory_{station_id}.pdf
- MIME type: application/pdf

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:779-787](file://app.py#L779-L787)

### CSV Queue Export Mechanism
The CSV export provides a filtered set of telemetry records suitable for downstream work order management systems.

Behavior:
- Exports the currently filtered DataFrame (by layer and severity).
- Encodes the CSV content as UTF-8 bytes.
- Uses a consistent file naming convention based on sector type.
- Declares MIME type as text/csv for proper browser handling.

```mermaid
flowchart TD
Start(["Button Click"]) --> FilteredDF["Use df_filtered<br/>(layer + severity mask)"]
FilteredDF --> ToCSV["Convert DataFrame to CSV string"]
ToCSV --> Encode["Encode as UTF-8 bytes"]
Encode --> Name["Apply file name pattern<br/>Claro_WorkOrders_{sector_type}.csv"]
Name --> MIME["Set MIME type text/csv"]
MIME --> Download["Trigger browser download"]
```

**Diagram sources**
- [app.py:767-778](file://app.py#L767-L778)

Field selection and formatting:
- The exported CSV includes all columns present in the filtered DataFrame.
- The inspector table exposes a curated subset of columns for browsing, but the export uses the full filtered dataset.
- Fields include identifiers, stationing, hazard classification, severity, metric values, and recommendations.

Downstream integration:
- Work order systems can ingest the CSV to create or update maintenance tickets.
- The sector-type suffix helps route files to appropriate pipelines (utility vs IPP).

**Section sources**
- [app.py:767-778](file://app.py#L767-L778)
- [app.py:793-800](file://app.py#L793-L800)

### Dual-Button Layout and Interaction Model
The inspector panel presents two equal-width action buttons side-by-side:
- Left: EXPORT CSV QUEUE
- Right: DOWNLOAD PDF ADVISORY

Layout details:
- Buttons are placed in two Streamlit columns with equal width.
- Both buttons use stretch width to fill their column.
- Each button has a unique key to avoid state collisions.

Interaction model:
- CSV export operates on the current filtered dataset.
- PDF advisory generation operates on the currently selected station row.

```mermaid
flowchart LR
A["Inspector Panel"] --> B["Column 1: EXPORT CSV QUEUE"]
A --> C["Column 2: DOWNLOAD PDF ADVISORY"]
B --> D["df_filtered.to_csv()"]
C --> E["generate_executive_advisory_pdf(station_row, sector_name)"]
```

**Diagram sources**
- [app.py:767-787](file://app.py#L767-L787)

**Section sources**
- [app.py:767-787](file://app.py#L767-L787)

### Concrete Examples: PDF Template Content
The executive advisory PDF template incorporates:
- Station telemetry data: numeric displacement, NDWI soil saturation, NDMI moisture index, and coherence percentage.
- Severity posture: color-coded status reflecting CRITICAL, WARNING, or NOMINAL.
- Hazard classification: derived from the station’s hazard_type field.
- Maintenance action directive: recommendation text guiding field operations.

Example scenarios:
- Utility sector: Emphasizes tower monitoring, subsidence metrics, and grid risk posture.
- IPP sector: Highlights turbine track span, foundation breaches, and plant risk posture.

These examples demonstrate how the PDF consolidates multi-sensor insights into an actionable field advisory.

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:501-550](file://app.py#L501-L550)

## Dependency Analysis
The reporting and export interface depends on several internal functions and external libraries.

```mermaid
graph TB
subgraph "App Module"
A["app.py"]
B["build_sector_dataframe"]
C["extract_corridor_paths"]
D["generate_executive_advisory_pdf"]
end
subgraph "External Libraries"
E["Streamlit (st.download_button, st.columns)"]
F["Matplotlib (plt.figure, savefig)"]
G["Pandas (DataFrame.to_csv)"]
H["PyDeck (pdk.Deck, pdk.Layer)"]
end
A --> B
A --> C
A --> D
A --> E
A --> F
A --> G
A --> H
```

**Diagram sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:767-787](file://app.py#L767-L787)

Coupling and cohesion:
- High cohesion within the app module: data loading, visualization, and export are tightly integrated.
- Low coupling to external modules beyond standard scientific Python stack.

Potential circular dependencies:
- None observed; functions are linearly composed.

External integration points:
- Streamlit for UI and downloads.
- Matplotlib for PDF rendering.
- Pandas for CSV serialization.
- PyDeck for geospatial visualization.

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:767-787](file://app.py#L767-L787)

## Performance Considerations
- Data caching: GeoJSON loading uses mtime-keyed cache to prevent stale reads and reduce I/O overhead.
- Filtering efficiency: Layer and severity masks are applied before rendering to minimize map and inspector workload.
- PDF generation: Single-page vector PDFs are lightweight; ensure station rows contain required fields to avoid recomputation.
- CSV export: Converting filtered DataFrame to CSV is efficient; keep filters tight to limit payload size.

Recommendations:
- Pre-filter datasets during ingestion if possible.
- Avoid unnecessary re-renders by leveraging Streamlit session state for selections.
- Monitor memory usage when working with large GeoJSON files.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file: If the alerts file path cannot be resolved, the app stops with an error. Ensure the correct sector is selected and data files exist.
- Empty dataset: If no alert features are found, the app stops with an error. Validate the GeoJSON structure and feature count.
- Selection synchronization: If clicking the map does not update the inspector, verify the selected object contains an id matching the DataFrame.
- PDF generation errors: Ensure the selected station row includes required fields such as severity, hazard_type, corridor_km, dist_to_centerline_m, numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence, and recommendation.

Operational checks:
- Verify sector catalog mappings point to valid GeoJSON files.
- Confirm layer toggles and severity filters produce non-empty results.
- Validate that the inspector dropdown options match available station IDs.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:411-444](file://app.py#L411-L444)

## Conclusion
The reporting and export interface delivers a streamlined workflow for field operations and maintenance scheduling:
- Executive advisory PDFs provide a concise, branded summary of station telemetry, severity posture, and maintenance directives.
- CSV exports supply structured, filtered telemetry for downstream work order systems.
- The dual-button layout ensures intuitive access to both outputs with clear naming conventions and MIME handling.
- Integration with geospatial visualization and inspector panels supports rapid decision-making and operational follow-up.

[No sources needed since this section summarizes without analyzing specific files]