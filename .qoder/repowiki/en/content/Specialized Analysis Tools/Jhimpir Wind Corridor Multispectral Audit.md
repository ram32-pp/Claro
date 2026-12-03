# Jhimpir Wind Corridor Multispectral Audit

<cite>
**Referenced Files in This Document**
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [app.py](file://app.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [standardize_alerts.py](file://standardize_alerts.py)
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
10. [Appendices](#appendices)

## Introduction
This document explains the Jhimpir Wind Corridor multispectral audit system that assesses wind farm foundation conditions and detects vegetation encroachment using Sentinel-2 L2A harmonized imagery processed through Google Earth Engine. The workflow ingests a linear corridor asset, generates geodesic stationing at 50-meter intervals, computes spectral indices (NDWI, NDMI, NDVI, NDBI), classifies soil saturation and moisture hazards, and produces both machine-readable alerts and an executive visual report. A fallback terrain simulation engine ensures continuity when Earth Engine is unavailable. The Claro Streamlit application integrates these outputs into a dark-mode dashboard with fused InSAR and optical telemetry for operational decision-making.

## Project Structure
The repository contains:
- A standalone multispectral audit script that orchestrates GEE processing, classification, and deliverable export.
- An optical pipeline focused on dual-season woody canopy detection within statutory right-of-way buffers.
- A standardization step that converts multispectral outputs into a unified alert schema consumed by the main monitoring app.
- A Streamlit application providing interactive visualization, filtering, and advisory PDF generation.

```mermaid
graph TB
subgraph "Data Layer"
CORRIDOR["Corridor GeoJSON"]
ALERTS_RAW["Multispectral Alerts GeoJSON"]
ALERTS_STD["Standardized Alerts GeoJSON"]
end
subgraph "Processing Layer"
AUDIT["Jhimpir Multispectral Audit"]
OPTICAL["Optical Woody Canopy Filter"]
STANDARDIZE["Alert Standardizer"]
end
subgraph "Presentation Layer"
APP["Claro Streamlit App"]
end
CORRIDOR --> AUDIT
AUDIT --> ALERTS_RAW
ALERTS_RAW --> STANDARDIZE
STANDARDIZE --> ALERTS_STD
OPTICAL --> ALERTS_STD
ALERTS_STD --> APP
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:128-208](file://scripts/jhimpir_multispectral_audit.py#L128-L208)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:1-803](file://app.py#L1-L803)
- [requirements.txt:1-14](file://requirements.txt#L1-L14)

## Core Components
- Asset ingestion and corridor synthesis: Loads or generates a WGS84 LineString representing the Jhimpir IPP wind corridor and metadata such as asset ID, voltage class, and operator.
- Geodesic stationing: Projects to UTM Zone 42N, samples points every 50 meters, and reprojects back to WGS84 while preserving linear stationing.
- GEE Sentinel-2 L2A pipeline: Buffers the corridor, applies QA60 and SCL cloud/shadow masks, composites median reflectance, computes NDWI/NDMI/NDVI/NDBI, and samples at 10-meter scale.
- Fallback terrain simulator: Produces deterministic, spatially correlated spectral profiles calibrated to arid regolith and localized wash features when GEE is unavailable.
- Hazard classification: Applies NDWI thresholds to classify CRITICAL, WARNING, and NOMINAL conditions with actionable directives.
- Deliverables: Exports a GeoJSON alerts feature collection and a 300 DPI executive chart with three panels (NDWI, NDMI, NDVI).
- Optical woody canopy filter: Dual-season NDVI persistence logic identifies deep-rooted encroaching vegetation within a 30m right-of-way buffer.
- Alert standardization: Normalizes multispectral outputs into a unified schema with severity, hazard type, color codes, and recommendations for the main app.
- Streamlit dashboard: Visualizes corridors and alerts, filters by sensor layer and severity, shows fused metrics, and exports CSV/PDF advisories.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:128-208](file://scripts/jhimpir_multispectral_audit.py#L128-L208)
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [scripts/jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

## Architecture Overview
The system follows a clear pipeline from vector asset ingestion through GEE-based multispectral analysis to risk classification and reporting. The Streamlit app consumes standardized alerts and overlays them on a map with optional InSAR and optical layers.

```mermaid
sequenceDiagram
participant User as "Operator"
participant Audit as "Multispectral Audit Script"
participant GEE as "Google Earth Engine"
participant Sim as "Terrain Simulator"
participant Std as "Standardizer"
participant App as "Streamlit Dashboard"
User->>Audit : Run audit
Audit->>Audit : Load or generate corridor asset
Audit->>Audit : Sample stations every 50m
alt GEE available
Audit->>GEE : Buffer, mask, composite, compute indices, sample
GEE-->>Audit : Telemetry nodes with NDWI/NDMI/NDVI/NDBI
else GEE unavailable
Audit->>Sim : Generate calibrated spectral profiles
Sim-->>Audit : Synthetic telemetry nodes
end
Audit->>Audit : Classify hazards (CRITICAL/WARNING/NOMINAL)
Audit->>Std : Export multispectral GeoJSON
Std-->>App : Standardized alerts
App->>User : Interactive map, KPIs, inspector, PDF advisory
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

## Detailed Component Analysis

### Asset Ingestion and Corridor Synthesis
The module locates a corridor GeoJSON across candidate paths; if missing, it synthesizes a canonical LineString spanning the Jhimpir wind corridor with realistic curvature and metadata including asset ID, sector name, voltage class, and creation timestamp.

```mermaid
flowchart TD
Start(["Start"]) --> CheckAsset["Check candidate paths for corridor GeoJSON"]
CheckAsset --> Found{"Asset found?"}
Found --> |Yes| LoadAsset["Load existing LineString and metadata"]
Found --> |No| Generate["Generate canonical corridor with curvature"]
Generate --> SaveAsset["Save synthesized asset to data directory"]
LoadAsset --> End(["Return LineString"])
SaveAsset --> End
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)

### Geodesic Stationing at 50-Meter Intervals
The corridor is projected to UTM Zone 42N to ensure metric precision. Points are interpolated at 50-meter intervals along the line, then reprojected back to WGS84. Each node carries stationing metadata including kilometer distance and unique IDs.

```mermaid
flowchart TD
Start(["Start"]) --> Project["Project WGS84 LineString to UTM Zone 42N"]
Project --> Length["Compute total length in meters"]
Length --> Sample["Interpolate points every 50 meters"]
Sample --> Reproject["Reproject points back to WGS84"]
Reproject --> AttachMeta["Attach stationing metadata (km, m, id)"]
AttachMeta --> End(["Return sample nodes"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)

### Sentinel-2 L2A Harmonized Pipeline
The GEE pipeline performs:
- 150-meter corridor buffer
- Production QA60 and SCL masking for clouds, cirrus, and shadows
- Median composite over the observation window
- Computation of NDWI, NDMI, NDVI, NDBI
- Server-side sampling at 10-meter scale across all station nodes

```mermaid
flowchart TD
Start(["Start GEE Pipeline"]) --> Buffer["Create 150m buffer around corridor"]
Buffer --> Mask["Apply QA60 + SCL cloud/shadow mask"]
Mask --> Composite["Compute median composite"]
Composite --> Indices["Compute NDWI, NDMI, NDVI, NDBI"]
Indices --> Sample["Sample indices at 10m scale for each station"]
Sample --> Merge["Merge sampled values into station nodes"]
Merge --> End(["Return enriched telemetry"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)

### Atmospheric Correction Procedures
Atmospheric correction is provided by the Sentinel-2 Surface Reflectance Harmonized collection used in the pipeline. The script queries this collection directly and does not apply additional local atmospheric correction steps.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:289-294](file://scripts/jhimpir_multispectral_audit.py#L289-L294)

### Terrain Simulation Fallback Engine
When Earth Engine is unavailable or fails, the fallback simulator generates deterministic spectral profiles calibrated to arid regolith and localized wash features. It adds micro-noise and clips values to realistic bounds.

```mermaid
flowchart TD
Start(["Start Fallback"]) --> Seed["Set random seed for determinism"]
Seed --> Depressions["Model topographical depressions (wash channels)"]
Depressions --> Noise["Add Gaussian noise per index"]
Noise --> Compute["Compute NDWI, NDMI, NDVI, NDBI arrays"]
Compute --> Clip["Clip values to realistic ranges"]
Clip --> Attach["Attach values to station nodes"]
Attach --> End(["Return synthetic telemetry"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)

### Hazard Classification Rules for Soil Saturation Monitoring
Classification uses NDWI thresholds:
- NDWI > 0.15 → CRITICAL SOIL SATURATION
- 0.0 ≤ NDWI ≤ 0.15 → MODERATE MOISTURE
- NDWI < 0.0 → DRY SUBGRADE

Each classification includes a severity level and an action directive.

```mermaid
flowchart TD
Start(["Start Classification"]) --> ReadNDWI["Read NDWI value"]
ReadNDWI --> Crit{"NDWI > 0.15?"}
Crit --> |Yes| Critical["Classify CRITICAL<br/>Directive: Emergency dewatering & pile inspection"]
Crit --> |No| Mod{"0.0 <= NDWI <= 0.15?"}
Mod --> |Yes| Warning["Classify WARNING<br/>Directive: Subgrade compaction & drainage clearance"]
Mod --> |No| Nominal["Classify NOMINAL<br/>Directive: Maintain periodic surveillance"]
Critical --> Stats["Update risk stats"]
Warning --> Stats
Nominal --> Stats
Stats --> End(["Return classified nodes"])
```

**Diagram sources**
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)

### Earth Engine Authentication Examples
Authentication supports multiple environments:
- Existing credentials via environment variables or project ID
- Colab native authentication flow
- Interactive authentication prompt for headless/cloud runners

Configuration examples:
- Initialize with explicit project ID
- Initialize without project ID to use default credentials
- Trigger Colab user auth when running inside Colab

Common issues:
- Missing earthengine-api package
- Unfulfilled authentication due to expired tokens or network restrictions
- Graceful fallback to terrain simulator when GEE cannot be initialized

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)

### Parameter Configuration for Observation Windows
The pipeline accepts start_date and end_date parameters to define the primary observation window. If no scenes are found, it falls back to a verified baseline season with relaxed cloudiness thresholds.

Examples:
- Primary window: June to November 2026
- Baseline fallback: June to November 2024 with higher cloudiness tolerance

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:256-310](file://scripts/jhimpir_multispectral_audit.py#L256-L310)

### Output Interpretation for Critical Infrastructure Alerts
Outputs include:
- GeoJSON alerts with stationing, spectral indices, hazard classification, severity, and directives
- Executive 300 DPI chart with NDWI, NDMI, and NDVI panels, threshold lines, and critical peak annotations

Interpretation guidance:
- NDWI peaks above 0.15 indicate critical soil saturation requiring immediate dewatering and structural inspection
- NDMI indicates subgrade hydrological stress; values above 0.20 trigger high moisture warnings
- NDVI indicates surface cover; dense canopy above 0.30 suggests potential erosion retention but also vegetation encroachment risk

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- [scripts/jhimpir_multispectral_audit.py:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)

### Optical Woody Canopy Detection
The optical pipeline uses dual-season Sentinel-2 L2A imagery to detect persistent woody canopy within a 30-meter right-of-way buffer. It requires NDVI thresholds in both dry and wet seasons to distinguish deep-rooted trees from seasonal crops.

Key steps:
- Pre-monsoon and post-monsoon median composites
- NDVI computation for both seasons
- Persistence mask combining thresholds
- Vectorization and alert formatting

**Section sources**
- [scripts/process_optical.py:14-122](file://scripts/process_optical.py#L14-L122)

### Alert Standardization and Integration with Main Workflow
The standardizer converts multispectral outputs into a unified schema with severity, hazard type, color codes, and recommendations. It injects active critical foundation breaches for live pitching and prepares fused metrics for the Streamlit app.

Integration points:
- Reads multispectral GeoJSON
- Writes standardized GeoJSON consumed by the app
- Ensures consistent fields for map rendering and inspector display

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [app.py:237-253](file://app.py#L237-L253)

## Dependency Analysis
The system depends on geospatial libraries, Earth Engine API, and visualization tools. The requirements file lists core packages for the Streamlit app, while the audit script manages its own dependencies dynamically.

```mermaid
graph TB
REQS["requirements.txt"]
EE["earthengine-api"]
GEO["geopandas / shapely / rasterio"]
VIS["matplotlib / pydeck / streamlit"]
NUM["numpy / pandas"]
REQS --> VIS
REQS --> GEO
REQS --> NUM
AUDIT["jhimpir_multispectral_audit.py"] --> EE
AUDIT --> GEO
AUDIT --> VIS
AUDIT --> NUM
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [scripts/jhimpir_multispectral_audit.py:21-29](file://scripts/jhimpir_multispectral_audit.py#L21-L29)

## Performance Considerations
- Use server-side GEE operations (buffer, mask, composite, reduceRegions) to minimize client-side data transfer.
- Limit observation windows to relevant seasons and apply cloudiness filters to reduce scene counts.
- Prefer median composites over full image stacks to lower memory usage.
- Cache GeoJSON loads in the Streamlit app using mtime keys to avoid redundant parsing.
- For large-scale corridor analysis, consider splitting corridors into segments and parallelizing GEE requests where possible.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common Earth Engine authentication issues:
- Missing earthengine-api package: Install dependencies before initializing GEE.
- Expired or invalid credentials: Re-authenticate interactively or refresh Colab session.
- Network restrictions: Ensure outbound access to Earth Engine endpoints.
- Project ID misconfiguration: Verify environment variables or pass explicit project ID.

Operational checks:
- Confirm corridor GeoJSON exists or allow synthesis.
- Validate that sample nodes are generated and contain valid coordinates.
- Inspect GEE logs for masked pixels or empty composites.
- Verify output files are written and non-empty.

**Section sources**
- [scripts/jhimpir_multispectral_audit.py:71-125](file://scripts/jhimpir_multispectral_audit.py#L71-L125)
- [scripts/jhimpir_multispectral_audit.py:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)

## Conclusion
The Jhimpir Wind Corridor multispectral audit system provides a robust, resilient workflow for assessing foundation conditions and detecting vegetation encroachment. It combines precise geodesic stationing, production-grade cloud masking, multi-index computation, and empirical hazard classification. The fallback simulator ensures continuity, while the Streamlit dashboard enables interactive exploration and executive reporting. By following the authentication and parameter configuration guidance, operators can reliably run audits across different environments and observation windows.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Key Function Reference
- Asset ingestion and synthesis: [load_or_create_jhimpir_asset:130-208](file://scripts/jhimpir_multispectral_audit.py#L130-L208)
- Geodesic stationing: [sample_corridor_every_50m:213-251](file://scripts/jhimpir_multispectral_audit.py#L213-L251)
- GEE pipeline: [execute_sentinel2_gee_pipeline:256-381](file://scripts/jhimpir_multispectral_audit.py#L256-L381)
- Fallback simulator: [simulate_jhimpir_telemetry:386-428](file://scripts/jhimpir_multispectral_audit.py#L386-L428)
- Hazard classification: [classify_infrastructure_risks:433-468](file://scripts/jhimpir_multispectral_audit.py#L433-L468)
- GeoJSON export: [export_multispectral_geojson:473-532](file://scripts/jhimpir_multispectral_audit.py#L473-L532)
- Executive chart: [generate_executive_spectral_chart:537-666](file://scripts/jhimpir_multispectral_audit.py#L537-L666)
- Orchestrator: [run_jhimpir_multispectral_audit:671-722](file://scripts/jhimpir_multispectral_audit.py#L671-L722)
- Optical pipeline: [run_optical_pipeline:14-122](file://scripts/process_optical.py#L14-L122)
- Standardizer: [standardize_alerts:1-92](file://standardize_alerts.py#L1-L92)
- App sector catalog: [SECTOR_CATALOG:237-253](file://app.py#L237-L253)