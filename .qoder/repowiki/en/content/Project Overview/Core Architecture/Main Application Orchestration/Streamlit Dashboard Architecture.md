# Streamlit Dashboard Architecture

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [config.toml](file://.streamlit/config.toml)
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
This document explains the Streamlit dashboard architecture implemented in app.py for an enterprise-grade geospatial diagnostic platform. It focuses on:
- The Streamlit layout organization and responsive design patterns
- Custom CSS injection and enterprise dark theme integration
- Zero-truncation flexbox design that optimizes viewport utilization across screen sizes
- Component hierarchy from top-level containers to interactive elements
- Practical examples of custom CSS, layout configuration, and theme customization
- Performance considerations for large geospatial datasets and optimization strategies for smooth user interactions

The dashboard combines a wide main area with a collapsible sidebar, a pydeck-based geospatial telemetry viewport, and a fused inspector panel for structural/geotechnical metrics. It also provides CSV export and PDF advisory generation.

## Project Structure
At runtime, the application is driven by a single entry point:
- app.py: Main Streamlit application logic, including page configuration, CSS styling, data ingestion, filtering, visualization, and exports
- .streamlit/config.toml: Streamlit theme configuration for dark mode, colors, fonts, and padding

```mermaid
graph TB
A["Streamlit Runtime"] --> B["app.py<br/>Page config, CSS, Layout, Data, Viz, Exports"]
B --> C[".streamlit/config.toml<br/>Theme, Colors, Fonts, Padding"]
B --> D["Local GeoJSON Datasets<br/>Corridors & Alerts"]
B --> E["PyDeck Map Layer"]
B --> F["Matplotlib Sparkline Plot"]
```

**Diagram sources**
- [app.py:1-14](file://app.py#L1-L14)
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:735-757](file://app.py#L735-L757)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

**Section sources**
- [app.py:1-14](file://app.py#L1-L14)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Core Components
- Page configuration and enterprise dark CSS overrides
  - Wide layout, expanded sidebar, and full-page dark theme via st.set_page_config and injected CSS
- Sector catalog and sidebar controls
  - Sector selection, layer toggles (InSAR/Optical), severity filters, and ROI simulator
- Data ingestion and caching
  - File path resolution, mtime-keyed GeoJSON loading, DataFrame normalization, corridor path extraction
- Top KPI bar and zero-truncation flexbox cards
  - Four-column KPI row using flexbox classes to prevent text truncation and adapt to screen width
- Geospatial telemetry viewport
  - PyDeck map with PathLayer (corridor) and ScatterplotLayer (telemetry points), tooltip styling, and selection sync
- Inspector panel
  - Station picker, fused metric bar, right-of-way gauge, sparkline plot, directive box, and action buttons
- Export functionality
  - CSV queue export and PDF advisory generation

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-408](file://app.py#L304-L408)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:793-803](file://app.py#L793-L803)

## Architecture Overview
The dashboard follows a layered architecture:
- Presentation layer: Streamlit UI components, custom CSS, and pydeck/map rendering
- Business logic layer: Data normalization, filtering, sector-specific metrics, and advisory generation
- Data access layer: Local GeoJSON files with mtime-aware caching

```mermaid
graph TB
subgraph "Presentation Layer"
P1["Sidebar Controls"]
P2["Top Header + KPI Bar"]
P3["Map Viewport (PyDeck)"]
P4["Inspector Panel"]
P5["Export Buttons"]
end
subgraph "Business Logic Layer"
L1["Sector Catalog & Filters"]
L2["Data Normalization"]
L3["Filtering & Zoom Calculation"]
L4["PDF Advisory Generator"]
end
subgraph "Data Access Layer"
D1["Corridor GeoJSON"]
D2["Alerts GeoJSON"]
end
P1 --> L1
P2 --> L3
P3 --> L3
P4 --> L2
P5 --> L4
L1 --> D1
L1 --> D2
L2 --> D2
L3 --> D1
L3 --> D2
L4 --> L2
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-408](file://app.py#L304-L408)
- [app.py:447-483](file://app.py#L447-L483)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

## Detailed Component Analysis

### Streamlit Layout Organization and Responsive Behavior
- Page configuration sets a wide layout and expanded sidebar for maximum usable space.
- Custom CSS maximizes block container width and reduces padding to optimize viewport usage.
- The top header uses a flexbox layout to align title and sector label without truncation.
- The KPI bar uses four columns with flexbox card classes to ensure labels and values remain visible across screen sizes.
- The main content splits into two columns: map viewport (left) and inspector (right).

```mermaid
flowchart TD
Start(["App Start"]) --> Config["Set Page Config<br/>Wide Layout + Expanded Sidebar"]
Config --> CSS["Inject Enterprise Dark CSS"]
CSS --> Sidebar["Build Sidebar Controls"]
Sidebar --> Header["Render Subdued Header Bar"]
Header --> KPIColumns["Create 4-Column KPI Row"]
KPIColumns --> Split["Split Columns: Map | Inspector"]
Split --> End(["Responsive Dashboard Ready"])
```

**Diagram sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-559](file://app.py#L558-L559)

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:488-553](file://app.py#L488-L553)
- [app.py:558-559](file://app.py#L558-L559)

### Custom CSS Styling Integration and Enterprise Dark Theme
- The app injects a comprehensive style block that:
  - Imports Inter and JetBrains Mono fonts
  - Overrides the main block container to maximize width and reduce padding
  - Sets the app background, text color, and font family
  - Hides default Streamlit chrome (menu, footer, deploy/status widgets)
  - Styles the sidebar background and border
  - Defines subdued header bar styles
  - Provides zero-truncation flexbox classes for KPI cards and inspector metric bars
  - Styles form controls and action buttons for consistent dark theme appearance
- Streamlit’s built-in theme configuration complements this with base dark theme, primary color, background colors, text color, border color, padding, and fonts.

```mermaid
classDiagram
class StreamlitCSS {
"+Overrides block-container max-width/padding"
"+Sets app background/text/font"
"+Hides default chrome"
"+Styles sidebar/header/KPI/inspector"
"+Stylizes form controls/buttons"
}
class StreamlitTheme {
"+base = dark"
"+primaryColor"
"+backgroundColor"
"+secondaryBackgroundColor"
"+textColor"
"+borderColor"
"+paddingTop/Bottom"
"+font/codeFont"
}
StreamlitCSS --> StreamlitTheme : "Complements"
```

**Diagram sources**
- [app.py:26-232](file://app.py#L26-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Zero-Truncation Flexbox Design Pattern
- The KPI cards use a flexbox column layout with white-space nowrap to prevent label/value truncation.
- Font sizes use clamp() to scale responsively while maintaining readability.
- The inspector metric bar uses flexbox with equal units and borders between them, ensuring compact display of four metrics without overflow.
- These patterns maintain visual integrity across different screen widths and device orientations.

```mermaid
flowchart TD
A["KPI Card Container"] --> B["Flex Column Layout"]
B --> C["Label (nowrap)"]
B --> D["Value (clamp font size)"]
B --> E["Subtext (nowrap)"]
F["Inspector Metric Bar"] --> G["Flex Row Units"]
G --> H["Metric Label (nowrap)"]
G --> I["Metric Value (clamp font size)"]
```

**Diagram sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)

**Section sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)

### Component Hierarchy and Interactive Elements
- Sidebar:
  - Sector selector, layer checkboxes, severity multiselect, ROI simulator
- Top header:
  - Title and active sector label
- KPI bar:
  - Four KPI cards with sector-specific metrics
- Map viewport:
  - PyDeck layers (PathLayer for corridors, ScatterplotLayer for telemetry points)
  - Tooltip styling and selection handling
- Inspector panel:
  - Station picker dropdown prioritizing critical/warning alerts
  - Fused metric bar (InSAR shift, NDWI soil, NDMI stress, coherence)
  - Right-of-way offset gauge
  - Sparkline plot
  - Directive box
  - Action buttons (CSV export, PDF advisory download)

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Controls"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
participant Data as "Filtered DataFrame"
User->>Sidebar : Select sector / toggle layers / filter severity
Sidebar-->>Data : Apply filters
Data-->>Map : Render ScatterplotLayer
Map-->>User : Show telemetry points
User->>Map : Click station
Map-->>Inspector : Sync selected station ID
Inspector-->>User : Display fused metrics, gauge, sparkline, directives
User->>Inspector : Click export actions
Inspector-->>User : Download CSV / PDF advisory
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:465-477](file://app.py#L465-L477)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:465-477](file://app.py#L465-L477)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

### Data Ingestion, Normalization, and Filtering
- resolve_filepath: Resolves primary or fallback paths for corridor/alerts datasets.
- load_geojson_with_mtime: Loads GeoJSON keyed by file modification time to avoid stale cache reads.
- build_sector_dataframe: Normalizes features into a DataFrame with standardized fields (severity, coordinates, sensor flags, metrics, recommendations).
- extract_corridor_paths: Converts LineString/MultiLineString geometries into PyDeck PathLayer-compatible paths.
- Filtering: Applies sensor layer masks and severity filters; computes bounding box and zoom level based on coordinate span.

```mermaid
flowchart TD
Start(["Start"]) --> Resolve["Resolve File Paths"]
Resolve --> LoadGeo["Load GeoJSON with MTime Key"]
LoadGeo --> Normalize["Normalize Features to DataFrame"]
Normalize --> ExtractPaths["Extract Corridor Paths"]
ExtractPaths --> Filter["Apply Sensor + Severity Filters"]
Filter --> Bounds["Compute Bounds & Zoom Level"]
Bounds --> End(["Ready for Visualization"])
```

**Diagram sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:465-483](file://app.py#L465-L483)

**Section sources**
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:318-322](file://app.py#L318-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:465-483](file://app.py#L465-L483)

### Geospatial Telemetry Viewport (PyDeck)
- Layers:
  - PathLayer for corridor paths
  - ScatterplotLayer for telemetry points with color mapping and radius scaling
- View state:
  - Centered on computed bounds with dynamic zoom level
- Interaction:
  - Selection mode triggers rerun and syncs selected station ID to session state
- Tooltip:
  - Styled HTML tooltip showing key attributes

```mermaid
sequenceDiagram
participant App as "app.py"
participant Deck as "pdk.Deck"
participant Map as "st.pydeck_chart"
participant Session as "Session State"
App->>Deck : Build layers (PathLayer, ScatterplotLayer)
Deck-->>Map : Render map with view state
Map-->>App : on_select triggers rerun
App->>Session : Update selected station ID
Session-->>App : Provide current station for inspector
```

**Diagram sources**
- [app.py:572-638](file://app.py#L572-L638)

**Section sources**
- [app.py:572-638](file://app.py#L572-L638)

### Inspector Panel and Metrics
- Station picker:
  - Prioritizes critical/warning alerts; sorts by severity rank and corridor stationing
- Fused metric bar:
  - Displays InSAR shift, NDWI soil saturation, NDMI stress, and coherence
- Right-of-way gauge:
  - Visualizes offset relative to sector-specific envelope limits
- Sparkline plot:
  - Matplotlib chart with dark theme styling
- Directive box:
  - Displays maintenance action recommendation
- Action buttons:
  - CSV export of filtered dataset
  - PDF advisory generation and download

```mermaid
flowchart TD
Picker["Station Picker"] --> Row["Select Station Row"]
Row --> Metrics["Fused Metric Bar"]
Row --> Gauge["Right-of-Way Gauge"]
Row --> Sparkline["Sparkline Plot"]
Row --> Directive["Maintenance Directive"]
Directive --> Actions["Export CSV / Download PDF"]
```

**Diagram sources**
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:650-788](file://app.py#L650-L788)

### Practical Examples
- Custom CSS injection:
  - Injected via st.markdown with unsafe_allow_html=True to apply enterprise dark theme, hide default chrome, and define flexbox card/metric styles
- Layout configuration:
  - st.set_page_config with layout="wide" and initial_sidebar_state="expanded"
  - st.columns([1.35, 0.65]) for map-inspector split
- Theme customization:
  - .streamlit/config.toml defines base dark theme, primary/background/text/border colors, padding, and fonts

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:558-559](file://app.py#L558-L559)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Dependency Analysis
- External libraries:
  - streamlit: UI framework and page configuration
  - pydeck: Geospatial visualization layers
  - matplotlib: Sparkline plots
  - pandas/numpy: Data manipulation and numeric operations
  - json/io/os: File I/O and JSON parsing
- Internal dependencies:
  - Sidebar controls drive data filtering and sector selection
  - Data normalization feeds both map and inspector panels
  - Inspector actions depend on filtered dataset and selected station row

```mermaid
graph LR
ST["streamlit"] --> APP["app.py"]
PDK["pydeck"] --> MAP["Geospatial Viewport"]
MPL["matplotlib"] --> SPARK["Sparkline Plot"]
PD["pandas"] --> DF["DataFrame Normalization"]
NP["numpy"] --> NUM["Numeric Operations"]
JSON["json/io/os"] --> DATA["File I/O"]
APP --> MAP
APP --> SPARK
APP --> DF
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:304-408](file://app.py#L304-L408)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:735-757](file://app.py#L735-L757)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:304-408](file://app.py#L304-L408)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:735-757](file://app.py#L735-L757)

## Performance Considerations
- Caching strategy:
  - Use @st.cache_data for GeoJSON loading keyed by file modification time to prevent stale reads and reduce reprocessing when files change
- Data normalization:
  - Precompute derived fields (severity, coordinates, sensor flags, metrics) during DataFrame construction to minimize per-render computation
- Filtering efficiency:
  - Apply boolean masks for sensor layers and severity filters before rendering layers to reduce payload size
- Map performance:
  - Limit ScatterplotLayer radius_min_pixels/radius_max_pixels and pickable properties to balance interactivity and rendering cost
- Chart rendering:
  - Close matplotlib figures after plotting to free memory
- Large datasets:
  - Consider downsampling or clustering scatter points if feature count grows significantly
  - Use server-side pagination or virtualized tables for large telemetry records
- Interaction responsiveness:
  - Keep on_select handlers minimal; rely on session state to sync selections efficiently
  - Avoid heavy computations inside render loops; precompute where possible

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing dataset files:
  - If resolved_alerts is None, the app stops with an error instructing to run processing first
- Empty alert features:
  - If df_alerts is empty after normalization, the app stops with an error indicating zero alert features
- Basemap rendering issues:
  - Passing raw Mapbox-GL style.json URLs to Carto provider fails without token; rely on theme-driven Carto dark basemap by setting map_style=None
- Selection synchronization:
  - Ensure selected station ID exists in df_alerts before updating session state; wrap selection handling in try/except to avoid crashes

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:608-616](file://app.py#L608-L616)
- [app.py:640-648](file://app.py#L640-L648)

## Conclusion
The Streamlit dashboard in app.py implements a robust, enterprise-grade architecture combining a wide responsive layout, custom CSS-driven dark theme, and zero-truncation flexbox patterns to optimize viewport utilization. It integrates geospatial telemetry visualization with a detailed inspector panel, providing actionable insights through fused metrics and export capabilities. With careful caching, efficient filtering, and thoughtful interaction design, the application maintains smooth performance even with substantial geospatial datasets.

[No sources needed since this section summarizes without analyzing specific files]