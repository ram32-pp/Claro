# Geospatial Visualization Layer

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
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
This document explains the geospatial visualization layer built with PyDeck inside a Streamlit application. It focuses on:
- ScatterplotLayer for telemetry points
- PathLayer for corridor visualization
- Enterprise dark theme styling and Carto dark basemap integration
- View state management with automatic zoom calculation
- Tooltip customization
- Zero-truncation flexbox design for maximum viewport utilization
- Dynamic layer addition/removal based on user filters
- Selection events that update the inspector panel
- Performance considerations for large datasets, coordinate handling, and responsive layout optimization

The implementation is contained primarily in the main application file and uses GeoJSON inputs for corridors and alerts.

## Project Structure
The geospatial visualization layer lives in the main application script. Data assets include sector-specific corridor and alert GeoJSON files. The map renders telemetry scatterers over a Carto dark basemap provided by Streamlit’s default provider.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["PyDeck Deck"]
B --> C["ScatterplotLayer<br/>Telemetry Points"]
B --> D["PathLayer<br/>Corridor Paths"]
A --> E["Carto Dark Basemap<br/>(Streamlit Default Provider)"]
A --> F["Inspector Panel<br/>Selection + Metrics"]
G["Corridor GeoJSON<br/>data/corridor_jamshoro.geojson"] --> D
H["Alerts GeoJSON<br/>data/alerts_jamshoro.geojson"] --> C
```

**Diagram sources**
- [app.py:572-628](file://app.py#L572-L628)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:325-388](file://app.py#L325-L388)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:572-628](file://app.py#L572-L628)

## Core Components
- Telemetry DataFrame normalization: Converts GeoJSON features into a pandas DataFrame with standardized fields such as id, asset_id, severity, lon, lat, color_rgb, metric, and derived sensor flags.
- Corridor path extraction: Parses LineString and MultiLineString geometries into 2D coordinate arrays suitable for PathLayer.
- Layer construction: Conditionally adds PathLayer for corridors and ScatterplotLayer for filtered telemetry points.
- View state computation: Calculates center longitude/latitude and an adaptive zoom level based on the bounding span of all alerts.
- Tooltip configuration: Custom HTML and style for hover tooltips aligned with the enterprise dark theme.
- Inspector synchronization: Map selection updates session state to reflect the selected station in the inspector panel.

Key responsibilities are implemented in functions and blocks within the main application script.

**Section sources**
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:478-483](file://app.py#L478-L483)
- [app.py:572-628](file://app.py#L572-L628)
- [app.py:630-648](file://app.py#L630-L648)

## Architecture Overview
The visualization pipeline ingests sector-specific GeoJSON data, normalizes it into a DataFrame, applies user-driven filters, computes view state, builds PyDeck layers, and synchronizes selection events to the inspector.

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit App"
participant Loader as "GeoJSON Loader"
participant Normalizer as "DataFrame Builder"
participant Filter as "Filter Engine"
participant Deck as "PyDeck Deck"
participant Map as "PyDeck Chart"
participant Inspector as "Inspector Panel"
User->>Streamlit : Select sector and filters
Streamlit->>Loader : Load corridor and alerts GeoJSON
Loader-->>Streamlit : Raw GeoJSON
Streamlit->>Normalizer : Normalize features to DataFrame
Normalizer-->>Streamlit : DataFrame with telemetry fields
Streamlit->>Filter : Apply sensor and severity filters
Filter-->>Streamlit : Filtered DataFrame
Streamlit->>Deck : Build PathLayer and ScatterplotLayer
Deck-->>Map : Render map with Carto dark basemap
User->>Map : Click telemetry point
Map-->>Streamlit : Selection event (object id)
Streamlit->>Inspector : Update session state and metrics
Inspector-->>User : Show selected station details
```

**Diagram sources**
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:572-628](file://app.py#L572-L628)
- [app.py:630-648](file://app.py#L630-L648)

## Detailed Component Analysis

### ScatterplotLayer for Telemetry Points
ScatterplotLayer visualizes telemetry points using normalized lon/lat coordinates and per-point color values. Radius scaling and pickability enable interactive highlighting and selection.

- Position mapping: Uses lon and lat columns from the DataFrame.
- Color mapping: Uses precomputed color_rgb arrays for consistent enterprise theming.
- Radius behavior: Configured with base radius and pixel bounds for visibility across zoom levels.
- Interaction: Enabled via pickable and auto-highlight flags; selection propagates to the inspector.

```mermaid
flowchart TD
Start(["Build ScatterplotLayer"]) --> CheckData{"Filtered DataFrame Empty?"}
CheckData --> |No| AddLayer["Append ScatterplotLayer<br/>get_position=[lon,lat]<br/>get_color=color_rgb<br/>radius_min/max_pixels"]
CheckData --> |Yes| SkipLayer["Skip ScatterplotLayer"]
AddLayer --> ConfigurePick["pickable=True<br/>auto_highlight=True"]
ConfigurePick --> End(["Layer Ready"])
SkipLayer --> End
```

**Diagram sources**
- [app.py:587-599](file://app.py#L587-L599)

**Section sources**
- [app.py:587-599](file://app.py#L587-L599)

### PathLayer for Corridor Visualization
PathLayer draws corridor lines extracted from GeoJSON geometries. It supports both LineString and MultiLineString types and produces paths compatible with PyDeck rendering.

- Extraction logic: Iterates features, checks geometry type, converts coordinates to 2D arrays, and appends path objects.
- Styling: Bright cyan color with alpha blending, width scale, and minimum pixel width for legibility over the dark basemap.
- Interactivity: Disabled for performance and clarity since corridors serve as context rather than selectable targets.

```mermaid
flowchart TD
Start(["Extract Corridor Paths"]) --> HasData{"Corridor GeoJSON Present?"}
HasData --> |No| ReturnEmpty["Return empty paths"]
HasData --> |Yes| Iterate["Iterate Features"]
Iterate --> TypeCheck{"Geometry Type"}
TypeCheck --> |LineString| ConvertLS["Convert Coordinates to 2D Array"]
TypeCheck --> |MultiLineString| ConvertMLS["Loop Lines and Convert Coordinates"]
ConvertLS --> Append["Append {path: coords}"]
ConvertMLS --> Append
Append --> NextFeature{"More Features?"}
NextFeature --> |Yes| Iterate
NextFeature --> |No| ReturnPaths["Return paths list"]
```

**Diagram sources**
- [app.py:391-408](file://app.py#L391-L408)

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:572-585](file://app.py#L572-L585)

### Custom Styling for Enterprise Dark Theme
The application injects CSS overrides to establish a cohesive dark theme, including background colors, typography, header transparency, sidebar styling, KPI cards, inspector metrics bar, gauge tracks, and action buttons.

- Base theme: Dark background and light text with Inter and JetBrains Mono fonts.
- Header: Transparent header preserves sidebar toggle controls.
- Sidebar: Dark background with subtle borders and visible expand/collapse controls.
- KPI cards: Flexbox containers with labels, values, and subtext optimized for compact display.
- Inspector metrics: Horizontal flex bar with four equal units separated by dividers.
- Gauge track: Thin progress bar reflecting right-of-way offset relative to sector envelope.
- Buttons: Consistent blue tones with hover states and compact padding.

These styles ensure the map and inspector panels remain readable and visually aligned under the enterprise dark theme.

**Section sources**
- [app.py:26-232](file://app.py#L26-L232)

### Map Configuration and Carto Dark Basemap Integration
The map uses Streamlit’s default Carto provider with map_style=None to inherit the active dark theme. Passing a raw Mapbox-GL style URL would fail without a token and produce a black canvas; therefore, the theme-driven Carto dark basemap is used.

- Basemap strategy: Rely on Streamlit’s default Carto provider to match the dark theme.
- View state: Center computed from alert bounding box; pitch set to 30 degrees for depth perception.
- Tooltip: Custom HTML and style align with the dark theme and show key telemetry fields.

```mermaid
flowchart TD
Start(["Configure Map"]) --> SetView["Compute center_lon/center_lat<br/>and zoom_level"]
SetView --> CreateDeck["Create pdk.Deck<br/>layers + initial_view_state"]
CreateDeck --> Basemap["map_style=None<br/>Use Streamlit Carto dark provider"]
Basemap --> Tooltip["Custom tooltip HTML/style"]
Tooltip --> Render["Render st.pydeck_chart"]
```

**Diagram sources**
- [app.py:478-483](file://app.py#L478-L483)
- [app.py:601-628](file://app.py#L601-L628)

**Section sources**
- [app.py:478-483](file://app.py#L478-L483)
- [app.py:601-628](file://app.py#L601-L628)

### View State Management with Automatic Zoom Calculation
Automatic zoom is derived from the geographic span of all alerts. The center is the midpoint of min/max longitude and latitude. Zoom levels are chosen based on thresholds of the maximum coordinate span.

- Span calculation: coord_span = max(lon_range, lat_range).
- Zoom thresholds: Higher zoom for smaller spans; lower zoom for larger spans.
- Pitch: Fixed at 30 degrees to enhance spatial context.

```mermaid
flowchart TD
Start(["Compute View State"]) --> Bounds["min_lon/max_lon<br/>min_lat/max_lat"]
Bounds --> Center["center_lon = (min+max)/2<br/>center_lat = (min+max)/2"]
Center --> Span["coord_span = max(lon_range, lat_range)"]
Span --> Zoom{"coord_span < 0.08 ?"}
Zoom --> |Yes| Z12["zoom = 12.2"]
Zoom --> |No| Check2{"coord_span < 0.18 ?"}
Check2 --> |Yes| Z11["zoom = 11.2"]
Check2 --> |No| Z10["zoom = 10.4"]
Z12 --> Pitch["pitch = 30"]
Z11 --> Pitch
Z10 --> Pitch
Pitch --> End(["ViewState Ready"])
```

**Diagram sources**
- [app.py:478-483](file://app.py#L478-L483)

**Section sources**
- [app.py:478-483](file://app.py#L478-L483)

### Tooltip Customization
Tooltips are styled to match the enterprise dark theme and present concise telemetry information on hover.

- HTML structure: Station id, asset name, severity, corridor stationing, and metric value.
- Style: Dark background, light text, and subtle border.

**Section sources**
- [app.py:616-627](file://app.py#L616-L627)

### Zero-Truncation Flexbox Design Maximizing Viewport Utilization
The UI uses flexbox-based KPI cards and inspector metrics bars to avoid truncation and maximize usable area.

- KPI cards: Columnar flex containers with label/value/subtext, fixed height and min-height constraints.
- Inspector metrics bar: Four equal-width units with separators, ensuring compact presentation of fused metrics.
- Typography: Monospace values with clamp sizing for responsive scaling.

```mermaid
flowchart TD
Start(["KPI Card Layout"]) --> Container["Flex column container<br/>height=100%, min-height=76px"]
Container --> Label["kpi-label (uppercase, muted)"]
Label --> Value["kpi-value (monospace, clamp size)"]
Value --> Subtext["kpi-subtext (accent color)"]
Subtext --> End(["Compact, No Truncation"])
```

**Diagram sources**
- [app.py:99-133](file://app.py#L99-L133)

**Section sources**
- [app.py:99-133](file://app.py#L99-L133)

### Dynamic Layer Addition/Removal Based on User Filters
Layers are conditionally added depending on sensor toggles and severity filters.

- Sensor toggles: InSAR and Optical checkboxes determine which telemetry points are included.
- Severity filter: Multiselect restricts displayed points to selected severities.
- Filtering logic: Boolean mask combines sensor flags; severity filter further narrows results.
- Layer inclusion: PathLayer always included if corridor paths exist; ScatterplotLayer only when filtered data is non-empty.

```mermaid
flowchart TD
Start(["Apply Filters"]) --> Insar{"InSAR Enabled?"}
Insar --> |Yes| MaskInsar["mask |= has_insar"]
Insar --> |No| SkipInsar["Skip InSAR mask"]
MaskInsar --> Optical{"Optical Enabled?"}
SkipInsar --> Optical
Optical --> |Yes| MaskOptical["mask |= has_optical"]
Optical --> |No| SkipOptical["Skip Optical mask"]
MaskOptical --> Severity{"Severity Selected?"}
SkipOptical --> Severity
Severity --> |Yes| FilterSev["df_filtered = df_filtered[severity in selected]"]
Severity --> |No| ClearFilter["df_filtered = empty"]
FilterSev --> Layers["Add PathLayer if paths exist<br/>Add ScatterplotLayer if not empty"]
ClearFilter --> Layers
```

**Diagram sources**
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:572-599](file://app.py#L572-L599)

**Section sources**
- [app.py:465-483](file://app.py#L465-L483)
- [app.py:572-599](file://app.py#L572-L599)

### Selection Events Triggering Inspector Updates
Clicking a telemetry point triggers a selection event that updates the inspector panel.

- Selection mode: Single-object selection enabled on the chart.
- Event handling: On select triggers rerun; selection object id is read and validated against known ids.
- Session state: Selected station id stored in session state keyed by sector.
- Inspector refresh: Dropdown and metrics reflect the newly selected station.

```mermaid
sequenceDiagram
participant User as "User"
participant Map as "PyDeck Chart"
participant App as "Streamlit App"
participant Inspector as "Inspector Panel"
User->>Map : Click telemetry point
Map-->>App : selection.objects.telemetry_scatter
App->>App : Validate clicked id in df_alerts
App->>App : st.session_state[sector_station_key] = clicked_id
App->>Inspector : Rebuild dropdown and metrics
Inspector-->>User : Updated station details and sparkline
```

**Diagram sources**
- [app.py:630-648](file://app.py#L630-L648)
- [app.py:658-681](file://app.py#L658-L681)

**Section sources**
- [app.py:630-648](file://app.py#L630-L648)
- [app.py:658-681](file://app.py#L658-L681)

## Dependency Analysis
The geospatial visualization layer depends on:
- Streamlit for UI components and PyDeck chart embedding.
- PyDeck for map rendering and layer composition.
- Pandas for DataFrame manipulation and filtering.
- GeoJSON inputs for corridor and alert data.

```mermaid
graph TB
Streamlit["Streamlit"] --> PyDeck["PyDeck"]
PyDeck --> Layers["PathLayer + ScatterplotLayer"]
Streamlit --> CSS["Enterprise Dark CSS Overrides"]
Streamlit --> Filters["Sensor + Severity Filters"]
Filters --> DataFrame["Pandas DataFrame"]
DataFrame --> Layers
GeoCorridor["Corridor GeoJSON"] --> Layers
GeoAlerts["Alerts GeoJSON"] --> DataFrame
```

**Diagram sources**
- [app.py:12-14](file://app.py#L12-L14)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:572-628](file://app.py#L572-L628)

**Section sources**
- [app.py:12-14](file://app.py#L12-L14)
- [app.py:304-322](file://app.py#L304-L322)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:572-628](file://app.py#L572-L628)

## Performance Considerations
- Large datasets:
  - Use caching for GeoJSON loading keyed by file modification time to avoid stale reads.
  - Keep ScatterplotLayer radius bounds reasonable to reduce GPU memory pressure.
  - Avoid unnecessary re-renders by relying on selection_mode="single-object" and on_select="rerun".
- Coordinate system handling:
  - Ensure lon/lat are floats and within WGS84 bounds before passing to PyDeck.
  - Validate geometry types and skip malformed features during extraction.
- Responsive layout optimization:
  - Use width="stretch" for charts and tables to fill available space.
  - Clamp font sizes and use flexbox containers to prevent overflow and truncation.
  - Limit inspector plots to lightweight sparklines and close figures promptly.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing dataset file:
  - If the resolved alerts file does not exist or is empty, the app stops with an error message.
- Empty filtered results:
  - When no severity is selected, the filtered DataFrame becomes empty; ScatterplotLayer is skipped.
- Selection validation:
  - Only valid station ids present in df_alerts are accepted; invalid selections are ignored.
- Basemap rendering:
  - Using map_style=None ensures the Carto dark basemap matches the theme; custom style URLs may fail without tokens.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:473-476](file://app.py#L473-L476)
- [app.py:641-648](file://app.py#L641-L648)
- [app.py:608-611](file://app.py#L608-L611)

## Conclusion
The geospatial visualization layer integrates PyDeck with Streamlit to deliver an enterprise-grade dark-themed map experience. It renders telemetry scatterers and corridor paths, computes adaptive view state, customizes tooltips, and synchronizes selection events to an inspector panel. The zero-truncation flexbox design maximizes viewport utilization, while dynamic filtering controls layer visibility. Careful attention to performance, coordinate handling, and responsive layout ensures robust operation across varying dataset sizes and screen configurations.

[No sources needed since this section summarizes without analyzing specific files]