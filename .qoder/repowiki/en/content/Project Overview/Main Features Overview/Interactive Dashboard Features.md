# Interactive Dashboard Features

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [config.toml](file://.streamlit/config.toml)
- [alerts_jhimpir.geojson](file://data/alerts_jhimpir.geojson)
- [corridor_jamshoro.geojson](file://data/corridor_jamshoro.geojson)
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
This document explains the interactive dashboard built with Streamlit and PyDeck that provides real-time geospatial telemetry visualization, sector-specific parameter tuning, and a detailed inspector panel for station-level analysis. The UI emphasizes a zero-truncation flexbox design to maximize usable viewport area, an enterprise dark theme, responsive KPI cards, synchronized map selection, custom severity-based color coding, and exportable outputs (CSV and PDF). It also documents session state management for user interactions and responsive design principles across devices.

## Project Structure
The application is a single-page Streamlit app with:
- A configuration file defining the dark theme and typography.
- A main Python script orchestrating data ingestion, filtering, visualization, and exports.
- GeoJSON datasets for corridors and alerts used by the map and inspector.

```mermaid
graph TB
subgraph "App"
A["app.py"]
C[".streamlit/config.toml"]
end
subgraph "Data"
D1["data/alerts_*.geojson"]
D2["data/corridor_*.geojson"]
end
A --> D1
A --> D2
A --> C
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [alerts_jhimpir.geojson:1-200](file://data/alerts_jhimpir.geojson#L1-L200)
- [corridor_jamshoro.geojson:1-200](file://data/corridor_jamshoro.geojson#L1-L200)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Core Components
- Zero-truncation flexbox UI and enterprise dark theme via CSS overrides and Streamlit theme config.
- Sector catalog and sidebar controls for layer filters and severity selection.
- Data ingestion pipeline with mtime-keyed caching and DataFrame normalization.
- PyDeck map with PathLayer corridor and ScatterplotLayer scatterers, including tooltips and selection sync.
- Inspector panel with fused multi-metric bar, right-of-way gauge, sparkline trend plot, directive box, and export buttons.
- Session state management for persistent station selection across reruns.
- Responsive layout using columns and clamp-based font sizing.

Key implementation references:
- Page config and CSS: [app.py:19-232](file://app.py#L19-L232), [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- Sector catalog and sidebar: [app.py:237-300](file://app.py#L237-L300)
- Data loading and normalization: [app.py:304-388](file://app.py#L304-L388)
- Corridor path extraction: [app.py:391-408](file://app.py#L391-L408)
- Filtering logic: [app.py:465-476](file://app.py#L465-L476)
- Map layers and view state: [app.py:572-638](file://app.py#L572-L638)
- Inspector metrics and sparkline: [app.py:693-757](file://app.py#L693-L757)
- Export CSV/PDF: [app.py:767-788](file://app.py#L767-L788), [app.py:411-444](file://app.py#L411-L444)

**Section sources**
- [app.py:19-232](file://app.py#L19-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:693-757](file://app.py#L693-L757)
- [app.py:767-788](file://app.py#L767-L788)
- [app.py:411-444](file://app.py#L411-L444)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Architecture Overview
The dashboard follows a clear flow from configuration and data ingestion through filtering, rendering, and interaction synchronization.

```mermaid
sequenceDiagram
participant User as "User"
participant App as "Streamlit App"
participant Loader as "Data Loader<br/>build_sector_dataframe"
participant Filter as "Filtering Logic"
participant Map as "PyDeck Map"
participant Insp as "Inspector Panel"
User->>App : Open dashboard
App->>Loader : Load alerts & corridor GeoJSON
Loader-->>App : DataFrame + paths
App->>Filter : Apply sensor layers + severity
Filter-->>App : df_filtered
App->>Map : Render PathLayer + ScatterplotLayer
User->>Map : Click scatterer
Map-->>App : selected object id
App->>Insp : Update station selection via session_state
Insp-->>User : Show metrics, gauge, sparkline, directives
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:640-680](file://app.py#L640-L680)
- [app.py:693-757](file://app.py#L693-L757)

## Detailed Component Analysis

### Zero-Truncation Flexbox UI and Enterprise Dark Theme
- The app sets a wide layout and injects CSS to:
  - Maximize viewport width and reduce padding.
  - Set a dark background and text colors.
  - Hide default Streamlit chrome elements.
  - Style sidebar, header, and control components.
  - Implement custom KPI cards and inspector metric bars using flexbox.
- The Streamlit theme config defines base dark mode, primary/secondary colors, borders, fonts, and paddings.

Practical outcomes:
- Full-width content area with minimal margins.
- Consistent dark palette across components.
- Custom KPI cards with responsive font sizes using clamp().
- Styled select boxes, buttons, and download buttons.

**Section sources**
- [app.py:19-232](file://app.py#L19-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Sector Catalog and Sidebar Controls
- Sector catalog maps human-readable names to GeoJSON files and types (utility vs IPP).
- Sidebar includes:
  - Monitoring sector selector.
  - Layer filters for InSAR and Optical sensors.
  - Severity multiselect filter.
  - Utility economics ROI simulator slider.

Behavior:
- Selecting a sector updates active dataset paths.
- Layer checkboxes toggle inclusion of features based on sensor metadata.
- Severity multiselect narrows displayed points.

**Section sources**
- [app.py:237-300](file://app.py#L237-L300)

### Data Ingestion and Normalization
- resolve_filepath resolves primary or fallback relative paths.
- load_geojson_with_mtime caches GeoJSON keyed by file modification time to avoid stale reads.
- build_sector_dataframe normalizes each feature into a DataFrame row with:
  - Standardized IDs, asset names, hazard type, severity.
  - Color mapping (RGB and hex) based on severity if not provided.
  - Sensor flags (has_insar, has_optical).
  - Numeric fields (numeric_val, ndwi_soil_saturation, ndmi_moisture_index, coherence).
  - Derived fields (metric string, recommendation, corridor_km).

Complexity:
- O(N) over features for normalization.
- Safe defaults ensure robustness when properties are missing.

**Section sources**
- [app.py:304-388](file://app.py#L304-L388)

### Corridor Path Extraction
- extract_corridor_paths converts LineString/MultiLineString coordinates into PyDeck PathLayer format.
- Returns empty list if no corridor data.

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)

### Filtering and View Computation
- Applies sensor layer mask (InSAR/Optical) and severity filter.
- Computes bounding box and center point; selects zoom level based on coordinate span.

Edge cases:
- If no severity selected, returns empty filtered set.
- Graceful handling of missing datasets.

**Section sources**
- [app.py:465-483](file://app.py#L465-L483)

### Geospatial Telemetry Viewport (PyDeck Map)
- Layers:
  - PathLayer for corridor lines.
  - ScatterplotLayer for telemetry points with size and color mapped to properties.
- Tooltip styled to match dark theme.
- Selection mode enabled; selected object ID synced to session state.

Interaction pattern:
- Clicking a scatterer updates the inspector’s selected station.

**Section sources**
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:640-649](file://app.py#L640-L649)

### Inspector Panel: Station Detail, Multi-Metric Fusion, Trend Sparkline
- Displays:
  - Severity badge and station identity.
  - Fused metrics bar: InSAR shift, NDWI soil saturation, NDMI stress, coherence.
  - Right-of-way offset gauge with sector-specific envelope.
  - Sparkline trend plot with optional trend_dates/trend_values or synthetic months.
  - Maintenance action directive box.
  - Export buttons for CSV queue and PDF advisory.

Responsive behavior:
- Metrics bar uses flexbox with equal units.
- Gauge width computed relative to sector envelope.
- Sparkline uses tight layout and stretch width.

**Section sources**
- [app.py:650-788](file://app.py#L650-L788)
- [app.py:411-444](file://app.py#L411-L444)

### Session State Management
- Stores selected station per sector under keys like selected_station_<sector>.
- Defaults to first CRITICAL station if available, else first station.
- Syncs map click selection back to session state.

Robustness:
- Validates selected_id against known IDs before updating.
- Falls back to picker default if current_id is invalid.

**Section sources**
- [app.py:560-567](file://app.py#L560-L567)
- [app.py:640-649](file://app.py#L640-L649)
- [app.py:667-680](file://app.py#L667-L680)

### Sector-Specific Parameter Tuning
- Utility vs IPP sectors influence:
  - KPI labels and subtexts.
  - Right-of-way envelope (60m utility vs 150m IPP).
  - Default coherence values.
  - ROI simulator presence in sidebar.

**Section sources**
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:720-732](file://app.py#L720-L732)
- [app.py:286-300](file://app.py#L286-L300)

### Practical Examples: Map Interaction Patterns, Layer Filters, Severity Coloring
- Map interaction patterns:
  - Click scatterer to update inspector.
  - Hover tooltip shows id, asset, severity, stationing, metric.
- Layer filters:
  - Toggle InSAR and Optical layers independently.
- Severity-based color coding:
  - CRITICAL: red (#ef4444)
  - WARNING: amber (#f59e0b)
  - NOMINAL: green (#10b981)
  - Applied to scatter points, badges, gauges, and PDF advisory.

**Section sources**
- [app.py:587-628](file://app.py#L587-L628)
- [app.py:273-284](file://app.py#L273-L284)
- [app.py:335-351](file://app.py#L335-L351)
- [app.py:682-685](file://app.py#L682-L685)

### Custom CSS Styling for Professional Appearance
- Key styles:
  - .kpi-card-container for zero-truncation KPI cards.
  - .inspector-metrics-bar for fused metric display.
  - .row-gauge-track/.row-gauge-fill for offset gauge.
  - .directive-box for maintenance actions.
  - Button and select styling for consistent look.

These classes are injected via st.markdown with unsafe_allow_html=True.

**Section sources**
- [app.py:99-231](file://app.py#L99-L231)

### Responsive Design Principles
- Columns layout for KPIs and map/inspector split.
- clamp() for fluid font scaling.
- Stretch widths for charts and tables.
- Compact spacing and reduced header height to preserve viewport.

**Section sources**
- [app.py:495-551](file://app.py#L495-L551)
- [app.py:558-559](file://app.py#L558-L559)
- [app.py:120-127](file://app.py#L120-L127)

## Dependency Analysis
External dependencies include Streamlit, PyDeck, Matplotlib, and others listed in requirements.

```mermaid
graph LR
R["requirements.txt"] --> S["streamlit"]
R --> P["pydeck"]
R --> M["matplotlib"]
R --> F["folium"]
R --> SF["streamlit-folium"]
R --> PL["plotly"]
R --> GP["geopandas"]
R --> RS["rasterio"]
R --> NP["numpy"]
R --> PD["pandas"]
R --> SH["shapely"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Use mtime-keyed cache for GeoJSON loads to prevent stale reads and unnecessary reprocessing.
- Keep map layers minimal; only add PathLayer when corridor exists.
- Avoid heavy computations inside rerun loops; rely on cached functions.
- Prefer vectorized pandas operations for filtering.
- Limit chart redraws by using compact figures and closing matplotlib figures after use.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file:
  - Symptom: Error message indicating missing dataset; app stops.
  - Resolution: Ensure processing scripts have generated the expected GeoJSON files.
- Empty dataset:
  - Symptom: Error stating zero alert features.
  - Resolution: Verify input GeoJSON contains valid features and properties.
- No severity selected:
  - Symptom: Filtered dataframe becomes empty.
  - Resolution: Select at least one severity in the sidebar.
- Map selection not syncing:
  - Symptom: Inspector does not update on map click.
  - Resolution: Confirm selection_mode="single-object" and on_select="rerun"; check session_state key validity.

Operational references:
- Dataset checks and stop conditions: [app.py:447-463](file://app.py#L447-L463)
- Severity filter edge case: [app.py:473-476](file://app.py#L473-L476)
- Map selection sync: [app.py:640-649](file://app.py#L640-L649)

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:473-476](file://app.py#L473-L476)
- [app.py:640-649](file://app.py#L640-L649)

## Conclusion
The dashboard delivers a professional, enterprise-grade interface combining zero-truncation flexbox layouts, a cohesive dark theme, and responsive KPI cards. Real-time map selection synchronizes seamlessly with a detailed inspector panel that presents fused multi-metric insights, actionable directives, and export capabilities. Sector-specific tuning ensures appropriate parameters for both utility and IPP contexts. With careful session state management and robust error handling, the system remains reliable across varying screen sizes and datasets.

[No sources needed since this section summarizes without analyzing specific files]