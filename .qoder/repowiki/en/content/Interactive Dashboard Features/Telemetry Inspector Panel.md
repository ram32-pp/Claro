# Telemetry Inspector Panel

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
This document explains the telemetry inspector panel that displays station details and fuses multiple geospatial metrics into a compact, responsive UI. It focuses on:
- The fused metrics bar showing InSAR shift, NDWI soil saturation, NDMI stress index, and coherence values.
- The right-of-way offset gauge visualization.
- Time-series sparkline plots with trend analysis.
- Maintenance action directive generation.
- Station selection via dropdown or map interaction.
- Dynamic severity badge coloring.
- Inspector synchronization with map selections.
- Sector-specific logic for utility versus IPP monitoring.
- Metric normalization and responsive design patterns.

The implementation is contained within a single Streamlit application that loads sector data, builds a normalized DataFrame, renders a PyDeck map, and provides an inspector panel with KPIs, charts, and export actions.

## Project Structure
At runtime, the application:
- Configures page layout and dark theme CSS.
- Defines sector catalog entries for utility and IPP monitoring.
- Loads corridor and alert GeoJSON files.
- Normalizes features into a DataFrame with standardized fields.
- Renders a two-column layout: a geospatial viewport (left) and the inspector panel (right).
- Provides CSV and PDF export capabilities.

```mermaid
graph TB
App["Streamlit App Entry<br/>app.py"] --> Catalog["Sector Catalog<br/>Utility vs IPP"]
Catalog --> Loader["GeoJSON Loader<br/>with mtime cache"]
Loader --> Builder["DataFrame Builder<br/>Normalized Fields"]
Builder --> Map["PyDeck Map<br/>Scatterplot + Tooltip"]
Builder --> Inspector["Inspector Panel<br/>Metrics Bar, Gauge, Sparkline, Directive"]
Inspector --> ExportCSV["Export CSV Queue"]
Inspector --> ExportPDF["Executive Advisory PDF"]
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:17-232](file://app.py#L17-L232)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

## Core Components
- Sector catalog and type routing: Utility grid lines vs IPP wind corridors determine default coherence thresholds, envelope sizes, and KPI labels.
- Data ingestion and normalization: Reads GeoJSON, standardizes severity, sensor flags, numeric metrics, offsets, and recommendations.
- Map viewport: PyDeck scatterplot layer with tooltips and selection mode; syncs selected object ID to session state.
- Inspector panel: Dropdown picker, fused metrics bar, RoW offset gauge, sparkline plot, maintenance directive, and export buttons.
- Executive advisory PDF generator: Produces a vector PDF memo summarizing station telemetry and recommended actions.

Key responsibilities:
- Severity handling and color mapping.
- Metric defaults based on sector type.
- Responsive flexbox styling for compact metric display.
- Synchronization between map clicks and inspector selection.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

## Architecture Overview
The inspector panel integrates tightly with the map viewport through shared session state and DataFrame filtering.

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Controls"
participant Map as "PyDeck Map"
participant Session as "Session State"
participant Inspector as "Inspector Panel"
participant Data as "DataFrame"
User->>Sidebar : Select sector / filters
Sidebar-->>Data : Apply sector catalog & filters
Data-->>Map : Render scatterplot layer
User->>Map : Click station marker
Map-->>Session : Update selected station ID
Session-->>Inspector : Provide selected station ID
Inspector->>Data : Lookup station row
Inspector-->>User : Show fused metrics, gauge, sparkline, directive
```

**Diagram sources**
- [app.py:262-284](file://app.py#L262-L284)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Fused Metrics Bar (InSAR Shift, NDWI Soil Saturation, NDMI Stress Index, Coherence)
The inspector panel renders a compact flexbox bar containing four metric units:
- InSAR shift (numeric displacement in millimeters).
- NDWI soil saturation (normalized difference water index).
- NDMI stress index (normalized difference moisture index).
- Coherence percentage.

Implementation highlights:
- Values are pulled from the selected station’s DataFrame row.
- Colors are derived from the station’s severity code.
- Flexbox CSS ensures equal-width units with separators and responsive font sizing.

```mermaid
flowchart TD
Start(["Inspector Row Selected"]) --> ReadValues["Read numeric_val, ndwi_soil_saturation,<br/>ndmi_moisture_index, coherence"]
ReadValues --> ColorCode["Resolve severity color"]
ColorCode --> BuildBar["Build HTML flexbar with 4 metric units"]
BuildBar --> Render["Render via st.markdown"]
```

**Diagram sources**
- [app.py:693-718](file://app.py#L693-L718)

**Section sources**
- [app.py:693-718](file://app.py#L693-L718)

### Right-of-Way Offset Gauge Visualization
The RoW offset gauge visualizes how far a station lies from the centerline relative to sector-specific envelopes:
- IPP sectors use a 150m envelope.
- Utility sectors use a 60m envelope.
- The gauge width is clamped between 10% and 100% to ensure visibility.

```mermaid
flowchart TD
Start(["Station Row"]) --> ReadOffset["Read dist_to_centerline_m"]
ReadOffset --> DetermineEnv{"Sector Type?"}
DetermineEnv --> |IPP| SetMaxIPP["Set max_env = 150m"]
DetermineEnv --> |Utility| SetMaxUtil["Set max_env = 60m"]
SetMaxIPP --> ComputePct["Compute gauge_pct = clamp(10%, (offset/max_env)*100%, 100%)"]
SetMaxUtil --> ComputePct
ComputePct --> RenderGauge["Render track + colored fill"]
```

**Diagram sources**
- [app.py:720-732](file://app.py#L720-L732)

**Section sources**
- [app.py:720-732](file://app.py#L720-L732)

### Time-Series Sparkline Plot with Trend Analysis
The inspector panel draws a small sparkline chart:
- If the station row contains trend_dates and trend_values lists, it plots those time series.
- Otherwise, it synthesizes a simple linear trend over six months using the current InSAR displacement value.
- The plot uses the severity-derived color and includes a zero baseline reference line.

```mermaid
flowchart TD
Start(["Sparkline Rendering"]) --> CheckTrend{"trend_dates and trend_values present?"}
CheckTrend --> |Yes| PlotTrend["Plot provided dates vs values"]
CheckTrend --> |No| Synthesize["Synthesize 6-month linspace from numeric_val"]
PlotTrend --> Style["Apply severity color, zero baseline, minimal spines"]
Synthesize --> Style
Style --> Display["Display via st.pyplot"]
```

**Diagram sources**
- [app.py:734-757](file://app.py#L734-L757)

**Section sources**
- [app.py:734-757](file://app.py#L734-L757)

### Maintenance Action Directive Generation
Each station carries a recommendation string used to generate:
- A directive box in the inspector panel.
- An executive advisory PDF summary including station metadata, fused telemetry, and the directive text.

```mermaid
flowchart TD
Start(["Selected Station"]) --> ReadRec["Read recommendation field"]
ReadRec --> RenderBox["Render directive box in inspector"]
ReadRec --> GeneratePDF["Generate vector PDF advisory"]
GeneratePDF --> Download["Offer download button"]
```

**Diagram sources**
- [app.py:759-788](file://app.py#L759-L788)
- [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:759-788](file://app.py#L759-L788)
- [app.py:411-444](file://app.py#L411-L444)

### Station Selection via Dropdown and Map Interaction
Selection flow:
- Dropdown picker sorts stations by severity rank and corridor kilometer, prioritizing critical/warning alerts.
- Map selection updates session state with the clicked station ID.
- Inspector reads session state to render the selected station’s details.

```mermaid
sequenceDiagram
participant User as "User"
participant Picker as "Dropdown Picker"
participant Session as "Session State"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>Picker : Choose station label
Picker-->>Session : Write selected station ID
User->>Map : Click station marker
Map-->>Session : Overwrite selected station ID
Session-->>Inspector : Provide current station ID
Inspector-->>User : Refresh inspector content
```

**Diagram sources**
- [app.py:658-681](file://app.py#L658-L681)
- [app.py:640-648](file://app.py#L640-L648)

**Section sources**
- [app.py:658-681](file://app.py#L658-L681)
- [app.py:640-648](file://app.py#L640-L648)

### Dynamic Severity Badge Coloring
Severity badges are dynamically colored:
- CRITICAL maps to red.
- WARNING maps to amber.
- NOMINAL maps to green.
Colors are applied both in the inspector header and across metric values.

```mermaid
flowchart TD
Start(["Station Severity"]) --> MapColor{"Severity == 'CRITICAL'?"}
MapColor --> |Yes| Red["Use #ef4444"]
MapColor --> |No| CheckWarn{"Severity == 'WARNING'?"}
CheckWarn --> |Yes| Amber["Use #f59e0b"]
CheckWarn --> |No| Green["Use #10b981"]
Red --> Apply["Apply to badge and metric colors"]
Amber --> Apply
Green --> Apply
```

**Diagram sources**
- [app.py:682-691](file://app.py#L682-L691)

**Section sources**
- [app.py:682-691](file://app.py#L682-L691)

### Inspector Synchronization with Map Selections
The inspector synchronizes with map selections by:
- Reading the selected objects from the PyDeck selection state.
- Extracting the station ID from the first selected object.
- Updating session state if the ID exists in the dataset.

```mermaid
sequenceDiagram
participant Map as "PyDeck Map"
participant State as "Session State"
participant Inspector as "Inspector Panel"
Map->>State : On select -> set selected_station_{sector}
Inspector->>State : Read selected_station_{sector}
Inspector-->>Inspector : Load station row and render
```

**Diagram sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-681](file://app.py#L667-L681)

**Section sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-681](file://app.py#L667-L681)

### Sector-Specific Logic: Utility vs IPP Monitoring
Sector type affects:
- Default coherence threshold: Utility defaults to 0.72; IPP defaults to 0.78.
- RoW envelope size: Utility uses 60m; IPP uses 150m.
- Top KPI labels and risk posture messaging.
- Inspector title wording.

```mermaid
flowchart TD
Start(["Sector Catalog"]) --> TypeCheck{"Type == 'ipp'?"}
TypeCheck --> |Yes| IPPDefaults["Default coherence 0.78<br/>RoW envelope 150m<br/>IPP KPIs"]
TypeCheck --> |No| UtilDefaults["Default coherence 0.72<br/>RoW envelope 60m<br/>Utility KPIs"]
IPPDefaults --> Render["Render sector-specific UI"]
UtilDefaults --> Render
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:362-363](file://app.py#L362-L363)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:720-732](file://app.py#L720-L732)
- [app.py:650-656](file://app.py#L650-L656)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:362-363](file://app.py#L362-L363)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:650-656](file://app.py#L650-L656)
- [app.py:720-732](file://app.py#L720-L732)

### Metric Normalization and Defaults
Normalization steps during DataFrame building:
- Severity normalization to uppercase and validation against allowed values.
- Sensor flag detection for InSAR and Optical layers.
- Numeric metric extraction with safe defaults when missing.
- Coherence default depends on sector type.
- Offset and corridor kilometer assignment.

```mermaid
flowchart TD
Start(["GeoJSON Feature"]) --> NormalizeSev["Normalize severity to CRITICAL/WARNING/NOMINAL"]
NormalizeSev --> DetectSensors["Detect has_insar / has_optical"]
DetectSensors --> ExtractMetrics["Extract numeric_val, ndwi, ndmi, coherence, offset"]
ExtractMetrics --> ApplyDefaults{"Coherence default by sector"}
ApplyDefaults --> BuildRow["Append normalized row"]
```

**Diagram sources**
- [app.py:325-388](file://app.py#L325-L388)

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)

### Responsive Design Patterns
Responsive behaviors include:
- Zero-truncation flexbox cards and metric bars with clamp-based font sizing.
- Compact inspector layout with gap-controlled columns.
- Dark theme overrides and transparent header to maximize usable viewport area.
- Minimal spines and small tick fonts for sparklines to fit narrow panels.

```mermaid
flowchart TD
Start(["CSS Styles"]) --> FlexCards["Flexbox KPI Cards"]
FlexCards --> MetricsBar["Fused Metrics Bar with clamp font sizes"]
MetricsBar --> DarkTheme["Dark Theme Overrides"]
DarkTheme --> SparklineCompact["Compact Sparkline Styling"]
```

**Diagram sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:734-757](file://app.py#L734-L757)

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:734-757](file://app.py#L734-L757)

## Dependency Analysis
The inspector panel depends on:
- Sector catalog for file paths and type routing.
- GeoJSON loader and DataFrame builder for normalized telemetry.
- PyDeck map for interactive selection.
- Session state for cross-component synchronization.
- Matplotlib for sparkline rendering and PDF generation.

```mermaid
graph LR
Catalog["Sector Catalog"] --> Loader["GeoJSON Loader"]
Loader --> Builder["DataFrame Builder"]
Builder --> Map["PyDeck Map"]
Builder --> Inspector["Inspector Panel"]
Inspector --> Export["CSV/PDF Export"]
Map --> Inspector
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Performance Considerations
- Caching: GeoJSON loading and DataFrame building are cached keyed by file modification time to avoid stale reads and repeated parsing.
- Filtering: Layer and severity masks reduce the number of points rendered on the map and in the inspector.
- Chart rendering: Sparkline figures are closed after rendering to free memory.
- Layout: Compact figure sizes and minimal axes reduce rendering overhead.

Recommendations:
- Keep sector datasets lean and pre-normalized.
- Avoid excessive tooltip content to reduce DOM overhead.
- Use appropriate zoom levels based on coordinate span to balance detail and performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file: The app stops with an error if the alerts GeoJSON path cannot be resolved. Ensure processing scripts have generated the expected files.
- Empty dataset: If the alerts file contains zero features, the app stops with an error. Validate the pipeline output.
- No map selection: If no objects are selected, the inspector falls back to the first available station or the default session state.
- Invalid severity: Non-standard severity values are normalized to NOMINAL.
- Sensor flags: If neither InSAR nor Optical flags are detected, InSAR is assumed true to keep points visible.

Operational checks:
- Verify sector catalog paths resolve correctly.
- Confirm severity values are one of CRITICAL, WARNING, NOMINAL.
- Ensure coherence and offset fields exist or rely on defaults.

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:335-351](file://app.py#L335-L351)
- [app.py:353-363](file://app.py#L353-L363)
- [app.py:640-648](file://app.py#L640-L648)

## Conclusion
The telemetry inspector panel delivers a cohesive, sector-aware dashboard that fuses multi-sensor metrics into a compact, responsive interface. It supports intuitive station selection via dropdown and map interactions, dynamic severity-driven visuals, and actionable outputs such as CSV exports and executive advisory PDFs. Sector-specific logic ensures appropriate defaults and envelopes for utility and IPP monitoring, while robust normalization and caching maintain reliability and performance.

[No sources needed since this section summarizes without analyzing specific files]