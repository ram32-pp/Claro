# Main Dashboard Interface

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [config.toml](file://.streamlit/config.toml)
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
This document explains the main Streamlit dashboard interface for an enterprise infrastructure diagnostic platform. It focuses on:
- Zero-truncation flexbox UI design patterns
- Enterprise dark theme implementation with custom CSS overrides
- Responsive layout architecture
- Sector catalog system supporting utility grid corridors and wind farm assessments
- Dynamic sector switching and type-specific visualizations
- KPI card system with real-time metrics display and severity indicators
- Interactive sidebar controls for layer filtering and ROI simulation
- Practical examples of header bar configuration, column-based layouts, and session state management
- Performance considerations for large datasets and accessibility compliance for enterprise deployment

## Project Structure
The application is a single-page Streamlit app that loads GeoJSON datasets, builds normalized telemetry DataFrames, renders a geospatial map, and provides a right-hand inspector panel with actionable outputs. Configuration for the dark theme lives in a dedicated Streamlit config file. A verification script contains a parallel sector catalog used to validate sector definitions.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Dark Theme Config<br/>.streamlit/config.toml"]
A --> C["Sector Catalog<br/>SECTOR_CATALOG"]
C --> D["Utility Grid Corridors<br/>data/corridor_*.geojson"]
C --> E["Wind Farm Assets<br/>data/jhimpir_ipp_asset.geojson"]
C --> F["Alerts Datasets<br/>data/alerts_*.geojson"]
A --> G["PyDeck Map<br/>Scatterplot + PathLayer"]
A --> H["Inspector Panel<br/>KPI Cards + Metrics Bar"]
A --> I["Export Actions<br/>CSV + PDF Advisory"]
```

**Diagram sources**
- [app.py:19-232](file://app.py#L19-L232)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:447-459](file://app.py#L447-L459)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:1-232](file://app.py#L1-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

## Core Components
- Page configuration and enterprise dark theme via st.set_page_config and custom CSS
- Sector catalog mapping names to corridor and alerts GeoJSON files plus asset type
- Data ingestion pipeline with mtime-keyed caching and DataFrame normalization
- Layer filters and severity selection in the sidebar
- ROI simulator using slider inputs
- Header bar and zero-truncation KPI cards across four columns
- Two-column split layout: geospatial viewport (left) and inspector (right)
- PyDeck layers for corridor paths and scatterplot points
- Session state synchronization between map clicks and inspector selection
- Export actions for CSV queue and executive advisory PDF

**Section sources**
- [app.py:19-232](file://app.py#L19-L232)
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-484](file://app.py#L447-L484)
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The dashboard follows a clear data-to-UI flow:
- Sidebar selects a sector and filters layers/severity
- Data loader resolves file paths and caches results keyed by modification time
- Alerts are normalized into a DataFrame with standardized fields and derived sensor flags
- Filters reduce the dataset based on selected layers and severities
- Geospatial view renders corridor paths and scatterplot points with tooltips
- Inspector panel shows station details, fused metrics, offset gauge, sparkline trend, directive box, and export buttons
- Session state ensures consistent selection across reruns and map interactions

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Controls"
participant Loader as "Data Loader & Cache"
participant DF as "DataFrame Pipeline"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>Sidebar : Select sector, toggle layers, set severity
Sidebar-->>Loader : Trigger reload with sector info
Loader->>DF : Load GeoJSON (mtime-keyed cache)
DF-->>Map : Filtered alerts + corridor paths
Map-->>Inspector : Selection event updates session state
Inspector-->>User : Station details, metrics, directives, exports
```

**Diagram sources**
- [app.py:237-300](file://app.py#L237-L300)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:447-484](file://app.py#L447-L484)
- [app.py:558-638](file://app.py#L558-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Zero-Truncation Flexbox UI Design Patterns
The dashboard uses custom CSS classes to build KPI cards and metric bars that avoid text truncation:
- KPI cards use flex-direction column with white-space nowrap for labels and values
- Metric bars use flex row with equal units and borders between them
- Badge classes provide critical/warning/nominal severity styling
- Row-of-way gauge uses a track and fill div with percentage width

These patterns ensure compact, readable metrics across screen sizes without overflow or clipping.

**Section sources**
- [app.py:99-207](file://app.py#L99-L207)

### Enterprise Dark Theme Implementation with Custom CSS Overrides
The theme combines Streamlit’s built-in dark mode with explicit CSS overrides:
- st.set_page_config sets wide layout and expanded sidebar
- CSS sets background colors, fonts, header transparency, sidebar styling, and button styles
- Form control backgrounds and borders are customized for select widgets
- Buttons and download buttons receive consistent enterprise styling

This produces a cohesive dark UI with high contrast and accessible typography.

**Section sources**
- [app.py:19-232](file://app.py#L19-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### Responsive Layout Architecture
The layout uses Streamlit columns to create responsive sections:
- Four KPI cards in a 1:1:1:1 column ratio
- Two-column split with map at 1.35 and inspector at 0.65
- Subheader and divider elements maintain spacing and hierarchy
- The map height is fixed while content stretches horizontally

This structure adapts well to different viewport widths and keeps key information visible.

**Section sources**
- [app.py:486-553](file://app.py#L486-L553)
- [app.py:558-559](file://app.py#L558-L559)

### Sector Catalog System Supporting Utility Grid Corridors and Wind Farm Assessments
The sector catalog maps human-readable sector names to:
- Corridor GeoJSON path
- Alerts GeoJSON path
- Asset type: utility or ipp

Dynamic sector switching updates:
- Active sector info and type
- Resolved file paths
- DataFrame normalization defaults (e.g., coherence baseline)
- KPI card labels and risk posture logic

A verification script includes a parallel catalog for validation purposes.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:325-388](file://app.py#L325-L388)
- [app.py:447-459](file://app.py#L447-L459)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

### Dynamic Sector Switching and Type-Specific Visualizations
When the sector changes:
- The app recomputes center coordinates and zoom level based on alert bounds
- Corridor paths are extracted from LineString or MultiLineString features
- Scatterplot layer renders filtered alerts with color-coded severity
- Tooltip HTML displays id, asset, severity, stationing, and metric
- KPI cards switch labels and subtexts based on sector type

This enables seamless transitions between utility grid and wind farm contexts.

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:478-484](file://app.py#L478-L484)
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:572-638](file://app.py#L572-L638)

### KPI Card System with Real-Time Metrics Display and Severity Indicators
KPI cards show:
- Monitored corridor span or turbine track span
- Insar subsidence count or foundation breaches
- Signal coherence mean or peak NDWI moisture
- Risk posture with conditional action required or nominal

Severity indicators use badge classes and inline color logic to highlight critical conditions.

**Section sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:495-551](file://app.py#L495-L551)

### Interactive Sidebar Controls for Layer Filtering and ROI Simulation
Sidebar controls include:
- Monitoring sector selector
- Sentinel-1 InSAR and Sentinel-2 Optical toggles
- Severity multiselect filter
- ROI simulator with prevented outage cost slider and computed net risk multiple

Filters combine layer presence and severity to produce the final dataset shown on the map and inspector.

**Section sources**
- [app.py:255-300](file://app.py#L255-L300)
- [app.py:465-476](file://app.py#L465-L476)

### Header Bar Configuration and Column-Based Layouts
The header bar uses a flex container with title and sector label. Columns are used for:
- KPI cards in a four-column row
- Two-column split for map and inspector
- Equal-width action buttons for export and advisory download

This approach maintains alignment and readability across components.

**Section sources**
- [app.py:486-493](file://app.py#L486-L493)
- [app.py:495-553](file://app.py#L495-L553)
- [app.py:768-788](file://app.py#L768-L788)

### Session State Management for User Interactions
Session state stores:
- Selected station id per sector
- Synced selection when clicking map points
- Fallback to first critical station if available

This ensures consistent behavior across reruns and map interactions.

**Section sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-679](file://app.py#L667-L679)

### Practical Examples
- Header bar configuration:
  - Flex container with title and sector label
  - Subdued border and spacing
- Column-based layouts:
  - Four KPI cards in equal columns
  - Map and inspector in asymmetric columns
- Session state usage:
  - Per-sector station key
  - Map click sync and fallback logic

**Section sources**
- [app.py:486-493](file://app.py#L486-L493)
- [app.py:495-553](file://app.py#L495-L553)
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:640-648](file://app.py#L640-L648)

## Dependency Analysis
The dashboard depends on:
- Streamlit for UI and page configuration
- PyDeck for geospatial rendering
- Matplotlib for sparkline plots and PDF generation
- Pandas and NumPy for data processing
- JSON and OS modules for file handling and caching

```mermaid
graph LR
Streamlit["Streamlit UI"] --> PyDeck["PyDeck Map"]
Streamlit --> Matplotlib["Matplotlib Plots"]
Streamlit --> Pandas["Pandas DataFrame"]
Pandas --> JSON["GeoJSON Parser"]
Pandas --> OS["Filesystem Resolver"]
Matplotlib --> PDF["PDF Advisory Generator"]
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:572-638](file://app.py#L572-L638)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:572-638](file://app.py#L572-L638)

## Performance Considerations
- Use mtime-keyed cache keys to prevent stale reads when datasets change
- Normalize GeoJSON once and reuse the DataFrame across reruns
- Filter early by layer and severity to reduce map payload size
- Keep scatterplot radius and pickable options minimal for responsiveness
- Close matplotlib figures after rendering to free memory
- Avoid excessive tooltip HTML complexity for large feature counts

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file:
  - The app checks resolved_alerts and stops with an error if absent
  - Ensure processing scripts generate alerts before running the dashboard
- Empty dataset:
  - If df_alerts is empty, the app stops with an error
  - Verify GeoJSON features exist and contain valid geometry
- Sector name mismatch:
  - The verification script defines a separate catalog; ensure consistency with app.py
- Map rendering failures:
  - Using map_style=None relies on Streamlit’s Carto provider; do not pass raw Mapbox URLs without tokens

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)

## Conclusion
The dashboard delivers an enterprise-grade, dark-themed interface with robust sector management, dynamic visualizations, and actionable insights. Its zero-truncation flexbox patterns, responsive layout, and session state management provide a smooth user experience. With careful data loading, filtering, and caching strategies, it scales effectively for large datasets while maintaining clarity and performance.

[No sources needed since this section summarizes without analyzing specific files]