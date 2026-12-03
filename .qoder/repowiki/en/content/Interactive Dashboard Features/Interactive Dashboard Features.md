# Interactive Dashboard Features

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
This document explains the interactive dashboard sub-feature implemented with Streamlit. It focuses on:
- Zero-truncation flexbox UI design for KPI cards and inspector metrics
- Custom CSS styling for an enterprise dark theme
- PyDeck integration for advanced geospatial visualization
- Map-inspector synchronization mechanism
- Sector catalog management
- Real-time filtering by sensor layer and severity
- Telemetry inspector panel with fused multi-metric data, sparkline trend visualizations, and maintenance directives
- Export workflows for CSV work orders and PDF executive advisories

The goal is to help users understand how to interact with the dashboard, select sectors, filter alerts, inspect telemetry, and export reports while considering performance and customization options.

## Project Structure
The dashboard is a single-page Streamlit application that reads GeoJSON datasets from the data directory and renders a wide layout with a map viewport and an inspector panel. A small configuration file sets the default dark theme.

```mermaid
graph TB
A["Streamlit App<br/>app.py"] --> B["Sector Catalog<br/>SECTOR_CATALOG"]
A --> C["Data Ingestion<br/>load_geojson_with_mtime"]
A --> D["DataFrame Builder<br/>build_sector_dataframe"]
A --> E["Corridor Extractor<br/>extract_corridor_paths"]
A --> F["PDF Generator<br/>generate_executive_advisory_pdf"]
A --> G["PyDeck Map<br/>pdk.Deck + ScatterplotLayer"]
A --> H["Inspector Panel<br/>selectbox + HTML metrics + sparkline"]
A --> I["Export Buttons<br/>CSV + PDF"]
J["Theme Config<br/>.streamlit/config.toml"] --> A
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:391-444](file://app.py#L391-L444)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

**Section sources**
- [app.py:1-24](file://app.py#L1-L24)
- [app.py:237-253](file://app.py#L237-L253)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Core Components
- Page configuration and custom CSS for enterprise dark theme
- Sector catalog mapping corridor/alerts files to sector names and types
- Data ingestion with mtime-keyed caching
- DataFrame normalization into map- and inspector-ready fields
- Corridor path extraction for PyDeck PathLayer
- Executive advisory PDF generation
- PyDeck map with selectable scatter points
- Inspector panel with selection sync, fused metrics bar, RoW gauge, sparkline, directive box, and export buttons
- Expandable telemetry table

Key implementation references:
- Page config and CSS: [app.py:19-232](file://app.py#L19-L232)
- Sector catalog: [app.py:237-253](file://app.py#L237-L253)
- Data loading and caching: [app.py:304-322](file://app.py#L304-L322)
- DataFrame builder: [app.py:325-388](file://app.py#L325-L388)
- Corridor extractor: [app.py:391-408](file://app.py#L391-L408)
- PDF generator: [app.py:411-444](file://app.py#L411-L444)
- Map layers and view state: [app.py:572-638](file://app.py#L572-L638)
- Inspector panel and exports: [app.py:650-788](file://app.py#L650-L788)

**Section sources**
- [app.py:19-232](file://app.py#L19-L232)
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:391-444](file://app.py#L391-L444)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:650-788](file://app.py#L650-L788)

## Architecture Overview
The dashboard follows a linear pipeline:
- Sidebar selects a sector and filters
- Data is loaded and normalized into a DataFrame
- Filters are applied (sensor layers and severity)
- PyDeck renders corridor paths and telemetry scatter points
- Clicking a point updates session state and refreshes the inspector
- Inspector shows fused metrics, RoW gauge, sparkline, directive, and export actions

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Controls"
participant App as "Streamlit App"
participant Loader as "Data Loader"
participant DF as "DataFrame"
participant Map as "PyDeck Map"
participant Insp as "Inspector Panel"
User->>Sidebar : Select sector, toggle layers, choose severities
Sidebar-->>App : Rerun with new selections
App->>Loader : Resolve paths and load GeoJSON
Loader-->>DF : Build normalized DataFrame
App->>DF : Apply layer and severity masks
App->>Map : Render PathLayer + ScatterplotLayer
User->>Map : Click a station
Map-->>App : Selection event
App->>Insp : Update selected station via session state
Insp-->>User : Show fused metrics, RoW gauge, sparkline, directive
User->>Insp : Click EXPORT or DOWNLOAD
Insp-->>User : CSV queue or PDF advisory
```

**Diagram sources**
- [app.py:262-284](file://app.py#L262-L284)
- [app.py:304-388](file://app.py#L304-L388)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:572-638](file://app.py#L572-L638)
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:650-788](file://app.py#L650-L788)

## Detailed Component Analysis

### Zero-Truncation Flexbox UI Design
The top KPI bar uses flexbox containers to ensure labels, values, and subtext never wrap or truncate. Each card uses:
- Columnar flex layout with centered content
- Monospace value font with clamp sizing
- Uppercase label and subtle subtext
- Consistent borders and shadows

Custom CSS classes define:
- `.kpi-card-container` for card structure
- `.kpi-label`, `.kpi-value`, `.kpi-subtext` for typography
- `.inspector-metrics-bar` and `.inspector-metric-unit` for the four-metric inspector bar

These styles guarantee consistent alignment across screen sizes and prevent truncation of long asset IDs or metric values.

**Section sources**
- [app.py:99-133](file://app.py#L99-L133)
- [app.py:135-170](file://app.py#L135-L170)

### Enterprise Dark Theme Styling
The app enforces a dark theme through both Streamlit configuration and inline CSS:
- `st.set_page_config` sets wide layout and expanded sidebar
- Inline CSS overrides background colors, fonts, header transparency, sidebar border, and button styles
- The theme config file sets base dark mode, primary color, background colors, text color, border color, padding, and fonts

This combination yields a cohesive enterprise look with high contrast and readable typography.

**Section sources**
- [app.py:19-24](file://app.py#L19-L24)
- [app.py:26-232](file://app.py#L26-L232)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

### PyDeck Integration for Geospatial Visualization
The map viewport renders:
- A PathLayer for corridor lines extracted from GeoJSON
- A ScatterplotLayer for telemetry points colored by severity
- A ViewState computed from dataset bounds with adaptive zoom
- Tooltips styled to match the dark theme
- Single-object selection with rerun to synchronize the inspector

Basemap rendering relies on Streamlit’s default Carto provider without explicit style URLs to avoid token issues.

**Section sources**
- [app.py:391-408](file://app.py#L391-L408)
- [app.py:572-638](file://app.py#L572-L638)

### Map-Inspector Synchronization Mechanism
Selection flows between the map and inspector:
- Map click returns selected objects; the first object’s id is validated against the full alert set
- The id is stored in session state under a sector-scoped key
- The inspector reads this key to populate its selectbox and row details
- If no selection exists, the inspector defaults to the first critical station or the first available station

This ensures consistent state across reruns and interactions.

```mermaid
flowchart TD
Start(["Map Click"]) --> GetSel["Get Selected Objects"]
GetSel --> HasSel{"Any Object?"}
HasSel --> |No| End(["No Change"])
HasSel --> |Yes| ValidateId["Validate ID Against Alert Set"]
ValidateId --> Valid{"ID Valid?"}
Valid --> |No| End
Valid --> |Yes| StoreState["Store ID in Session State"]
StoreState --> RefreshInsp["Inspector Reads Session State"]
RefreshInsp --> End
```

**Diagram sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:650-680](file://app.py#L650-L680)

**Section sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:650-680](file://app.py#L650-L680)

### Sector Catalog Management
The sector catalog maps human-readable sector names to:
- Corridor GeoJSON path
- Alerts GeoJSON path
- Sector type (utility or ipp)

Users select a sector in the sidebar; the app resolves file paths with fallback logic and loads corresponding datasets. The sector type influences KPI labels, RoW envelope thresholds, and inspector titles.

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [app.py:304-315](file://app.py#L304-L315)
- [app.py:447-459](file://app.py#L447-L459)

### Real-Time Filtering Capabilities
Filters include:
- Sensor layer toggles: InSAR and Optical
- Severity multiselect: CRITICAL, WARNING, NOMINAL

Filtering logic:
- Layer mask combines rows where has_insar or has_optical matches toggles
- Severity mask further restricts rows to selected severities
- If no severity is selected, the filtered set becomes empty

Centering and zoom are computed from the full alert set to maintain consistent framing when filters change.

**Section sources**
- [app.py:273-284](file://app.py#L273-L284)
- [app.py:465-483](file://app.py#L465-L483)

### Telemetry Inspector Panel
The inspector panel displays:
- Station badge with severity and asset info
- Fused four-metric flex bar: InSAR shift, NDWI soil saturation, NDMI stress, coherence
- Right-of-way offset gauge with sector-specific envelope
- Sparkline trend plot using matplotlib, falling back to synthetic months if trend data is absent
- Maintenance action directive box
- Dual export buttons: CSV work order queue and PDF executive advisory

The panel prioritizes critical/warning stations in the picker dropdown for intuitive triage.

**Section sources**
- [app.py:650-788](file://app.py#L650-L788)

### Export Workflows
- CSV export: Encodes the filtered DataFrame as UTF-8 bytes and triggers a download named by sector type
- PDF advisory: Generates a vector PDF with station metadata, fused telemetry, and directive text, then triggers a download named by station id

Both actions are triggered from equal-width columns beneath the directive box.

**Section sources**
- [app.py:411-444](file://app.py#L411-L444)
- [app.py:767-788](file://app.py#L767-L788)

## Dependency Analysis
The dashboard depends on:
- Streamlit for UI components and page configuration
- PyDeck for geospatial layers and selection events
- Matplotlib for sparklines and PDF generation
- Pandas and NumPy for data manipulation
- JSON and OS modules for file handling and caching keys

```mermaid
graph LR
ST["Streamlit"] --> APP["app.py"]
PDK["PyDeck"] --> APP
MPL["Matplotlib"] --> APP
PD["Pandas"] --> APP
NP["NumPy"] --> APP
JSON["JSON"] --> APP
OS["OS"] --> APP
CFG[".streamlit/config.toml"] --> APP
```

**Diagram sources**
- [app.py:7-14](file://app.py#L7-L14)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

**Section sources**
- [app.py:7-14](file://app.py#L7-L14)
- [config.toml:1-13](file://.streamlit/config.toml#L1-L13)

## Performance Considerations
- Use mtime-keyed cache keys for GeoJSON loading to avoid stale reads and reduce recomputation
- Keep PyDeck layers minimal: only render corridor paths and telemetry scatter points
- Avoid heavy computations inside reruns; rely on cached loaders and precomputed DataFrame fields
- Prefer selecting subsets for inspector operations; the selectbox operates on filtered or full sets depending on availability
- For large datasets, consider reducing marker radius and disabling auto-highlight if interaction feels sluggish
- Reuse figure objects and close plots promptly to free memory during repeated sparkline rendering

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing dataset file: The app stops with an error if the resolved alerts file is missing; run processing scripts to generate datasets
- Empty dataset: If the alerts file contains zero features, the app stops with an error; verify preprocessing outputs
- No severity selected: The filtered set becomes empty; select at least one severity to display results
- Basemap black canvas: Avoid passing raw Mapbox-GL style URLs; rely on Streamlit’s default Carto provider with the dark theme
- Map selection not syncing: Ensure selection_mode is single-object and on_select triggers rerun; validate clicked id against the alert set

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [app.py:465-476](file://app.py#L465-L476)
- [app.py:608-616](file://app.py#L608-L616)
- [app.py:630-648](file://app.py#L630-L648)

## Conclusion
The dashboard delivers a cohesive, enterprise-grade interface for infrastructure diagnostics. Its zero-truncation flexbox design, dark theme styling, and PyDeck integration provide clear geospatial context. The inspector panel synthesizes multi-sensor telemetry into actionable insights, while robust filtering and export capabilities support operational workflows. By following the documented patterns, teams can customize sectors, adjust filters, and extend the inspector for additional infrastructure types without compromising performance or usability.

[No sources needed since this section summarizes without analyzing specific files]