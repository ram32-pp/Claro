# Session State Management

<cite>
**Referenced Files in This Document**
- [app.py](file://app.py)
- [.streamlit/config.toml](file://.streamlit/config.toml)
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
This document explains how the Claro platform uses Streamlit’s session state to maintain user interactions, sector selections, and filter states across components. It focuses on:
- How map clicks synchronize with the inspector panel
- Event-driven updates via pydeck selection callbacks
- Reactive UI refreshes when state changes
- Initialization patterns for per-sector station selection
- Data persistence through Streamlit’s caching layer
- Cleanup and memory considerations
- Debugging techniques for state-related issues

The goal is to make the session state model clear and actionable for both new and experienced users.

## Project Structure
At runtime, the application is a single-page Streamlit app that:
- Renders a sidebar with sector selection and filters
- Displays a geospatial telemetry viewport (pyDeck map)
- Shows an inspector panel with metrics and actions
- Uses st.session_state to keep selected station consistent between map and inspector

```mermaid
graph TB
A["Sidebar Controls<br/>Sector selectbox + Layer checkboxes + Severity multiselect"] --> B["Data Ingestion & Caching<br/>GeoJSON load + DataFrame build"]
B --> C["Geospatial Viewport<br/>pyDeck ScatterplotLayer + PathLayer"]
C --> D["Map Selection Event<br/>on_select='rerun'"]
D --> E["Session State Update<br/>selected_station_{sector}"]
E --> F["Inspector Panel<br/>selectbox + metrics + charts + downloads"]
F --> G["Re-render Cycle<br/>Streamlit reruns script"]
```

**Diagram sources**
- [app.py:255-284](file://app.py#L255-L284)
- [app.py:301-388](file://app.py#L301-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

**Section sources**
- [app.py:255-284](file://app.py#L255-L284)
- [app.py:301-388](file://app.py#L301-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

## Core Components
- Sector catalog and sidebar controls:
  - Sector selection drives which GeoJSON datasets are loaded and filtered
  - Layer checkboxes toggle sensor visibility (InSAR/Optical)
  - Severity multiselect filters alerts by severity
- Data ingestion and caching:
  - Mtime-keyed cache prevents stale reads
  - DataFrame normalization prepares fields for map and inspector
- Geospatial viewport:
  - pyDeck layers render corridor paths and scatter points
  - selection_mode="single-object" and on_select="rerun" enable event-driven updates
- Inspector panel:
  - Selectbox lists stations prioritized by severity
  - Metrics, gauges, sparkline chart, and action buttons render based on selected station
- Session state:
  - Per-sector key "selected_station_{sector}" stores the active station id
  - Map click writes to session state; inspector reads from it

Key responsibilities:
- Maintain a single source of truth for the selected station per sector
- Keep map and inspector synchronized
- Ensure reactive UI updates without manual re-renders

**Section sources**
- [app.py:237-284](file://app.py#L237-L284)
- [app.py:301-388](file://app.py#L301-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

## Architecture Overview
The session state architecture centers around a per-sector station identifier that bridges the map and inspector. The flow is event-driven: clicking a point triggers a rerun, which updates session state and causes the inspector to reflect the new selection.

```mermaid
sequenceDiagram
participant User as "User"
participant Sidebar as "Sidebar Controls"
participant Map as "pyDeck Map"
participant SS as "st.session_state"
participant Inspector as "Inspector Panel"
User->>Sidebar : Change sector / filters
Sidebar-->>SS : Persist sector/filters (via widget keys)
Sidebar->>Map : Rebuild layers with filtered data
User->>Map : Click a scatter point
Map->>SS : Write selected_station_{sector} = clicked_id
SS-->>Inspector : Read current_id from session state
Inspector->>Inspector : Render metrics/charts for selected station
Inspector-->>User : Updated view
```

**Diagram sources**
- [app.py:255-284](file://app.py#L255-L284)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

## Detailed Component Analysis

### Session State Initialization Patterns
- Per-sector station key:
  - Key format: "selected_station_{sector_name}"
  - If not present, initialize to the first CRITICAL station if available; otherwise default to the first alert
- Guarding against invalid values:
  - Inspector validates current_id against available picker_ids and falls back to the first option if needed

```mermaid
flowchart TD
Start(["Script Run"]) --> CheckKey{"Has 'selected_station_{sector}'?"}
CheckKey --> |No| InitDefault["Find first CRITICAL row<br/>Else pick first row"]
InitDefault --> SetState["Set st.session_state['selected_station_{sector}']"]
CheckKey --> |Yes| UseExisting["Use existing value"]
UseExisting --> ValidatePicker{"Value in picker_ids?"}
ValidatePicker --> |No| Fallback["Fallback to picker_ids[0]"]
ValidatePicker --> |Yes| Proceed["Proceed with current_id"]
Fallback --> Proceed
Proceed --> End(["Continue rendering"])
```

**Diagram sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:667-679](file://app.py#L667-L679)

**Section sources**
- [app.py:560-566](file://app.py#L560-L566)
- [app.py:667-679](file://app.py#L667-L679)

### Synchronization Between Map Selections and Inspector Updates
- Map configuration:
  - selection_mode="single-object"
  - on_select="rerun" ensures a full script rerun on selection change
- On rerun:
  - Read map_state.selection to get the clicked object id
  - Validate id exists in df_alerts
  - Write to st.session_state["selected_station_{sector}"]
- Inspector reacts:
  - Reads st.session_state.get("selected_station_{sector}", ...)
  - Computes index for selectbox using picker_ids.index(current_id)
  - Writes selected_id back to session state after user selects from dropdown

```mermaid
sequenceDiagram
participant Map as "pyDeck Map"
participant Rerun as "Streamlit Rerun"
participant SS as "st.session_state"
participant Inspector as "Inspector Panel"
Map->>Rerun : on_select triggers rerun
Rerun->>Map : Access map_state.selection
Rerun->>SS : st.session_state["selected_station_{sector}"] = clicked_id
Rerun->>Inspector : Read current_id from SS
Inspector->>Inspector : Compute selectbox index
Inspector->>SS : st.session_state["selected_station_{sector}"] = selected_id
Inspector-->>Rerun : Render updated metrics and charts
```

**Diagram sources**
- [app.py:630-648](file://app.py#L630-L648)
- [app.py:667-679](file://app.py#L667-L679)

**Section sources**
- [app.py:630-648](file://app.py#L630-L648)
- [app.py:667-679](file://app.py#L667-L679)

### Conditional Rendering Based on Session State
- Inspector title adapts to sector type ("Structural Telemetry Inspector" vs "Geotechnical Telemetry Inspector")
- KPI cards differ by sector_type ("utility" vs "ipp")
- Gauge thresholds differ by sector_type (IPP uses 150m envelope; utility uses 60m)

These conditionals ensure the UI reflects the active sector context derived from sidebar selection and cached data.

**Section sources**
- [app.py:501-551](file://app.py#L501-L551)
- [app.py:650-656](file://app.py#L650-L656)
- [app.py:720-732](file://app.py#L720-L732)

### Handling Complex Nested State Structures
- Map selection returns nested objects:
  - map_state.selection.get("objects", {}).get("telemetry_scatter", [])
- Robust access pattern:
  - Try/except block guards against malformed or empty selection payloads
  - Validation checks clicked_id against set(df_alerts["id"]) before writing to session state

This defensive approach prevents state corruption when the map payload is unexpected.

**Section sources**
- [app.py:640-648](file://app.py#L640-L648)

### Data Persistence Mechanisms
- File-based persistence:
  - GeoJSON files under data/ are read and normalized into DataFrames
- Cache-based persistence:
  - @st.cache_data decorators on load_geojson_with_mtime and build_sector_dataframe
  - mtime parameter ensures cache invalidation when underlying files change

These mechanisms reduce recomputation and I/O overhead while keeping data fresh.

**Section sources**
- [app.py:301-388](file://app.py#L301-L388)

### Cleanup Procedures
- No explicit cleanup routines are implemented in the app:
  - There is no del st.session_state or st.session_state.clear()
  - Session keys are scoped per sector name, reducing cross-sector interference
- Memory management:
  - Matplotlib figures are closed explicitly after plotting
  - Large DataFrames are created once per run and reused within the same script execution

Best practice note:
- For long-running sessions or multi-user deployments, consider adding explicit cleanup logic to remove stale keys when sectors change or on logout/reset actions.

**Section sources**
- [app.py:734-757](file://app.py#L734-L757)

## Dependency Analysis
The session state depends on several components:
- Sidebar widgets provide sector and filter inputs
- Data ingestion functions produce the DataFrame used by both map and inspector
- pyDeck map emits selection events that update session state
- Inspector reads and writes session state to stay in sync

```mermaid
graph LR
SB["Sidebar Widgets"] --> DF["DataFrame (df_alerts)"]
SB --> MAP["pyDeck Map"]
DF --> MAP
DF --> INS["Inspector Panel"]
MAP --> SS["st.session_state"]
SS --> INS
```

**Diagram sources**
- [app.py:255-284](file://app.py#L255-L284)
- [app.py:301-388](file://app.py#L301-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

**Section sources**
- [app.py:255-284](file://app.py#L255-L284)
- [app.py:301-388](file://app.py#L301-L388)
- [app.py:558-648](file://app.py#L558-L648)
- [app.py:650-787](file://app.py#L650-L787)

## Performance Considerations
- Caching strategy:
  - Mtime-keyed cache avoids unnecessary file reads and DataFrame rebuilds
- Filtering efficiency:
  - Boolean masks applied early reduce dataset size for map and inspector
- Rendering cost:
  - PyDeck layers are built once per run; selection only triggers rerun
- Charting:
  - Matplotlib figures are closed after use to free memory
- Recommendations:
  - Avoid storing large objects in session state; prefer lightweight identifiers (station ids)
  - Consider expiring or resetting session keys on sector change or user reset actions

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- State corruption:
  - Symptom: Inspector shows wrong station after map click
  - Cause: Invalid or missing clicked_id in map selection payload
  - Resolution: Ensure validation against df_alerts["id"] before writing to session state; wrap access in try/except
- Stale selection:
  - Symptom: Inspector does not update after changing sector
  - Cause: Missing initialization for new sector key
  - Resolution: Initialize "selected_station_{sector}" when key is absent; fallback to first valid id
- Memory growth:
  - Symptom: App slows down over time
  - Cause: Unclosed matplotlib figures or large objects in session state
  - Resolution: Close figures explicitly; avoid storing heavy data in session state
- Debugging techniques:
  - Inspect map_state.selection structure during rerun to confirm payload shape
  - Log current_id and picker_ids to verify index computation
  - Verify that on_select="rerun" is set so selection changes trigger full re-execution

**Section sources**
- [app.py:640-648](file://app.py#L640-L648)
- [app.py:667-679](file://app.py#L667-L679)
- [app.py:734-757](file://app.py#L734-L757)

## Conclusion
Claro’s session state management leverages Streamlit’s session state to keep the map and inspector synchronized through a simple, robust pattern:
- Per-sector station identifier stored in session state
- Event-driven updates via pyDeck selection callbacks
- Defensive validation to prevent state corruption
- Caching for performance and data freshness

By following these patterns and troubleshooting tips, developers can maintain reliable, responsive UIs that scale with user interactions and complex datasets.

[No sources needed since this section summarizes without analyzing specific files]