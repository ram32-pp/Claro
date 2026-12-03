# UI Frontend Architecture

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [config.toml](file://.streamlit/config.toml)
- [requirements.txt](file://requirements.txt)
- [alerts_jamshoro.geojson](file://data/alerts_jamshoro.geojson)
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
This document explains the Streamlit-based user interface architecture that implements a zero-truncation flexbox design pattern for an enterprise dark theme. It covers custom CSS styling, responsive layout optimization, PyDeck integration for geospatial visualization (layer management, interaction handling, and performance considerations), KPI cards using flexbox, and the inspector panel architecture for station detail display. It also documents how interactive map selection integrates with the telemetry inspection panel and provides guidance on accessibility and performance best practices.

## Project Structure
The application is a single-page Streamlit app that:
- Configures an enterprise dark theme via Streamlit’s theme settings and custom CSS overrides
- Loads sector-specific GeoJSON datasets for corridors and alerts
- Builds normalized DataFrames for map rendering and inspector panels
- Renders a two-column layout: a geospatial viewport (PyDeck) and a fused telemetry inspector
- Provides export actions (CSV and PDF advisory) and an expandable telemetry table

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Custom CSS & Theme<br/>.streamlit/config.toml"]
A --> C["Sector Catalog<br/>SECTOR_CATALOG"]
A --> D["Data Ingestion<br/>load_geojson_with_mtime / build_sector_dataframe"]
A --> E["KPI Cards<br/>Flexbox Layout"]
A --> F["PyDeck Map<br/>PathLayer + ScatterplotLayer"]
A --> G["Inspector Panel<br/>Metrics Bar + Gauge + Sparkline"]
A --> H["Export Actions<br/>CSV + PDF Advisory"]
D --> I["GeoJSON Inputs<br/>alerts_*.geojson / corridor_*.geojson"]
F --> J["Selection Sync<br/>session_state"]
J --> G
```

**Diagram sources**
- [app.py:17-232](file://app.py#L17-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:302-463](file://app.py#L302-L463)
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-649](file://app.py#L558-L649)
- [app.py:650-788](file://app.py#L650-L788)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [alerts_jamshoro.geojson:1-50](file://data/alerts_jamshoro.geojson#L1-L50)
- [corridor_jamshoro.geojson:1-30](file://data/corridor_jamshoro.geojson#L1-L30)

**Section sources**
- [app.py:1-232](file://app.py#L1-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Custom CSS system and enterprise dark theme
  - Global background, typography, header transparency, sidebar styling, form controls, buttons, and component containers
  - Zero-truncation KPI card classes and inspector metric bar classes using flexbox
- Sector catalog and sidebar configuration
  - Sector selector, layer toggles (InSAR/Optical), severity multiselect, ROI slider
- Data ingestion and normalization
  - Mtime-keyed caching for GeoJSON
  - DataFrame builder normalizing features into map-ready columns and inspector-ready metrics
- Geospatial viewport (PyDeck)
  - PathLayer for corridor paths
  - ScatterplotLayer for alert scatterers with pickable interactions
  - ViewState auto-zoom based on coordinate span
  - Tooltip styling and selection sync to inspector
- Inspector panel
  - Station picker prioritized by severity
  - Four-metric flex bar (InSAR shift, NDWI soil, NDMI stress, coherence)
  - Right-of-way offset gauge
  - Time-series sparkline plot
  - Action directives and export buttons (CSV, PDF advisory)
- Expandable telemetry table

**Section sources**
- [app.py:17-232](file://app.py#L17-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:302-463](file://app.py#L302-L463)
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-649](file://app.py#L558-L649)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The UI follows a clear separation between presentation (CSS/HTML), data processing (GeoJSON normalization), and visualization (PyDeck). The main flow:
- Configure page and theme
- Load and cache sector data
- Build filtered dataset based on layer and severity filters
- Render top KPI bar using flexbox
- Render left column (map) and right column (inspector)
- Synchronize map selection to inspector via session state
- Provide export actions and a browsable telemetry table

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit Runtime"
participant App as "app.py"
participant Data as "GeoJSON Files"
participant Deck as "PyDeck"
participant Inspector as "Inspector Panel"
User->>Streamlit : Open app
Streamlit->>App : Initialize page config & CSS
App->>Data : Resolve & load GeoJSON (cached by mtime)
Data-->>App : Alerts & Corridor data
App->>App : Normalize to DataFrame, apply filters
App->>Deck : Render PathLayer + ScatterplotLayer
Deck-->>User : Interactive map with tooltips
User->>Deck : Click scatterer
Deck-->>App : Selection event (object id)
App->>Inspector : Update selected station via session_state
Inspector-->>User : Show metrics, gauge, sparkline, directive
User->>App : Export CSV / Download PDF
App-->>User : File download
```

**Diagram sources**
- [app.py:17-232](file://app.py#L17-L232)
- [app.py:302-463](file://app.py#L302-L463)
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-649](file://app.py#L558-L649)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Custom CSS Styling System and Enterprise Dark Theme
- Theme configuration via Streamlit’s theme settings sets base colors, fonts, and spacing
- Custom CSS overrides:
  - Main block container sizing and padding for maximum viewport utilization
  - Transparent header and visible sidebar toggle control
  - Sidebar background and border styling
  - Form select dropdowns and action buttons styled for dark theme
  - Zero-truncation KPI card containers and labels
  - Inspector metrics bar and unit cells with flexbox distribution
  - Badge classes for severity color coding
  - Row gauge track and fill styles
  - Directive box styling

Responsive patterns:
- Flexbox used for KPI cards and inspector metric bars to prevent truncation across viewports
- clamp() used for font sizes to scale values fluidly
- Column widths set for map and inspector to balance space usage

Accessibility considerations:
- alt attributes provided for PyDeck chart and plots
- Semantic HTML structure for headers and labels
- High contrast text colors against dark backgrounds

**Section sources**
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [app.py:17-232](file://app.py#L17-L232)

### KPI Card System with Flexbox Layout
- Top KPI bar uses four equal-width columns
- Each KPI card uses flexbox to stack label, value, and subtext without truncation
- Conditional content based on sector type (utility vs IPP)
- Dynamic risk posture indicators based on critical count

```mermaid
flowchart TD
Start(["Render KPI Bar"]) --> Compute["Compute max_km, total_stns, crit_count, mean_coh_pct"]
Compute --> Branch{"Sector Type?"}
Branch --> |IPP| IPPCards["Render IPP KPIs:<br/>Track Span, Foundation Breaches,<br/>Peak NDWI, Plant Risk Posture"]
Branch --> |Utility| UtilityCards["Render Utility KPIs:<br/>Monitored Corridor, InSAR Subsidence,<br/>Signal Coherence, Grid Risk Posture"]
IPPCards --> End(["Display KPI Cards"])
UtilityCards --> End
```

**Diagram sources**
- [app.py:486-553](file://app.py#L486-L553)

**Section sources**
- [app.py:486-553](file://app.py#L486-L553)

### PyDeck Integration for Advanced Geospatial Visualization
- Layer management:
  - PathLayer for corridor paths extracted from GeoJSON LineString/MultiLineString
  - ScatterplotLayer for alert points with color mapping and radius scaling
- Interaction handling:
  - selection_mode="single-object" and on_select="rerun"
  - Extract selected object id and sync to session state for inspector update
- Performance optimization:
  - Auto-highlight enabled for pickable layer
  - Radius min/max pixels to balance visibility and performance
  - ViewState computed from data bounds with adaptive zoom level
  - Basemap style set to None to use Streamlit’s Carto provider matching the dark theme

```mermaid
classDiagram
class Deck {
+layers
+initial_view_state
+map_style
+tooltip
}
class PathLayer {
+id
+data
+get_path
+get_color
+width_scale
+width_min_pixels
+get_width
+pickable
}
class ScatterplotLayer {
+id
+data
+get_position
+get_color
+get_radius
+radius_min_pixels
+radius_max_pixels
+pickable
+auto_highlight
}
class ViewState {
+longitude
+latitude
+zoom
+pitch
}
Deck --> PathLayer : "contains"
Deck --> ScatterplotLayer : "contains"
Deck --> ViewState : "uses"
```

**Diagram sources**
- [app.py:572-628](file://app.py#L572-L628)

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:572-649](file://app.py#L572-L649)

### Inspector Panel Architecture for Station Detail Display
- Station picker:
  - Prioritizes CRITICAL then WARNING then NOMINAL
  - Sorted by severity rank and corridor km
  - Selectbox synchronized with session state
- Metrics bar:
  - Four units displayed in a flex row
  - Values colored by severity
- Right-of-way offset gauge:
  - Percentage calculated relative to sector-specific envelope
  - Visual track and fill bar
- Sparkline plot:
  - Uses trend_dates/trend_values if available; otherwise synthetic monthly series
  - Styled to match dark theme
- Directive box:
  - Displays maintenance action recommendation
- Export actions:
  - CSV export of filtered dataset
  - PDF advisory generation and download

```mermaid
flowchart TD
Pick["Select Station"] --> Fetch["Fetch station_row"]
Fetch --> Severity["Determine severity badge & color"]
Severity --> Metrics["Render 4-metric flex bar"]
Metrics --> Gauge["Render RoW offset gauge"]
Gauge --> Spark["Render sparkline plot"]
Spark --> Directive["Render directive box"]
Directive --> Actions["Render export buttons"]
Actions --> End(["Inspector Complete"])
```

**Diagram sources**
- [app.py:658-788](file://app.py#L658-L788)

**Section sources**
- [app.py:650-788](file://app.py#L650-L788)

### Integration Between Interactive Map Selection and Inspector Panel
- Map selection triggers rerun and updates session state with clicked station id
- Inspector reads session state to determine current station
- If no selection exists, defaults to first CRITICAL or first available station
- Ensures consistent state across map and inspector

```mermaid
sequenceDiagram
participant Map as "PyDeck Map"
participant State as "Session State"
participant Inspector as "Inspector Panel"
Map->>Map : on_select="rerun"
Map-->>Inspector : selection objects
Inspector->>State : set selected_station_{sector} = clicked_id
Inspector->>Inspector : read selected_station_{sector}
Inspector-->>User : updated details
```

**Diagram sources**
- [app.py:630-649](file://app.py#L630-L649)
- [app.py:658-680](file://app.py#L658-L680)

**Section sources**
- [app.py:630-649](file://app.py#L630-L649)
- [app.py:658-680](file://app.py#L658-L680)

### Data Ingestion and Normalization Pipeline
- resolve_filepath: resolves primary or fallback file paths
- load_geojson_with_mtime: caches GeoJSON keyed by modification time
- build_sector_dataframe:
  - Iterates features, extracts coordinates, properties
  - Normalizes severity, sensor flags, numeric metrics
  - Adds derived fields (id, asset_id, hazard_type, metric, recommendation)
- extract_corridor_paths: converts GeoJSON LineString/MultiLineString to PathLayer-compatible paths

```mermaid
flowchart TD
Start(["Resolve Paths"]) --> Load["Load GeoJSON (mtime-keyed cache)"]
Load --> Normalize["Build Sector DataFrame"]
Normalize --> Filter["Apply Layer + Severity Filters"]
Filter --> Bounds["Compute Bounds & Zoom"]
Bounds --> Render["Render Layers"]
Render --> End(["Ready for Visualization"])
```

**Diagram sources**
- [app.py:302-463](file://app.py#L302-L463)

**Section sources**
- [app.py:302-463](file://app.py#L302-L463)

## Dependency Analysis
External dependencies are declared in requirements.txt and imported at runtime:
- streamlit: UI framework and components
- pydeck: geospatial visualization layers and interactivity
- matplotlib: sparkline plotting and PDF advisory generation
- pandas/numpy: data manipulation and numerical operations
- geopandas/rasterio/shapely: geospatial processing (available but not directly used in app.py)
- folium/streamlit-folium/plotly: available for extended visualization needs

```mermaid
graph TB
Req["requirements.txt"] --> ST["streamlit"]
Req --> PDK["pydeck"]
Req --> MPL["matplotlib"]
Req --> PD["pandas"]
Req --> NP["numpy"]
Req --> GP["geopandas"]
Req --> RS["rasterio"]
Req --> SH["shapely"]
Req --> FL["folium"]
Req --> SF["streamlit-folium"]
Req --> PL["plotly"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Performance Considerations
- Caching:
  - GeoJSON loading cached by file mtime to avoid stale reads
- Rendering:
  - ScatterplotLayer radius min/max pixels to balance clarity and GPU load
  - Auto-highlight reduces unnecessary redraws
  - Adaptive zoom based on coordinate span minimizes over/under zooming
- Interactions:
  - selection_mode="single-object" limits selection overhead
  - on_select="rerun" ensures prompt updates without excessive re-renders
- Data filtering:
  - Early mask construction for layer and severity reduces DataFrame size before rendering
- Export:
  - CSV export streams filtered DataFrame bytes
  - PDF advisory generation closes figures to free memory

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing dataset files:
  - If resolved_alerts is None, the app stops with an error instructing to run processing first
- Empty datasets:
  - If df_alerts is empty after normalization, the app stops with an error indicating zero alert features
- No selection:
  - If no objects are selected, inspector falls back to default station from session state
- Tooltip issues:
  - Ensure tooltip html and style are correctly formatted; verify basemap style is None to avoid black canvas

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:630-649](file://app.py#L630-L649)

## Conclusion
The UI frontend architecture combines a robust custom CSS system with Streamlit’s theming to deliver an enterprise-grade dark theme. The zero-truncation flexbox pattern ensures optimal viewport utilization across KPI cards and inspector metrics. PyDeck integration provides performant geospatial visualization with clear interaction handling and seamless synchronization to the inspector panel. The pipeline emphasizes caching, efficient filtering, and responsive design, while accessibility is addressed through semantic markup and alt attributes. This architecture supports scalable monitoring sectors and actionable telemetry insights.