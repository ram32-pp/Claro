# Testing and Validation

<cite>
**Referenced Files in This Document**
- [test_app.py](file://test_app.py)
- [verify_10_of_10.py](file://verify_10_of_10.py)
- [app.py](file://app.py)
- [requirements.txt](file://requirements.txt)
- [runtime.txt](file://runtime.txt)
- [scripts/process_radar.py](file://scripts/process_radar.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [standardize_alerts.py](file://standardize_alerts.py)
- [scripts/process_optical.py](file://scripts/process_optical.py)
- [scripts/jhimpir_multispectral_audit.py](file://scripts/jhimpir_multispectral_audit.py)
- [scripts/verify_app_sectors.py](file://scripts/verify_app_sectors.py)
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
This document describes the testing and validation framework for quality assurance and deployment verification across the satellite data processing pipeline and interactive application. It covers automated tests, data validation checks, performance verification procedures, and deployment verification workflows including environment validation, dependency checking, and configuration validation. It also explains testing methodology for satellite data processing accuracy, geospatial coordinate validation, and alert classification correctness, with concrete examples of test execution, validation workflows, and continuous integration best practices.

## Project Structure
The repository contains:
- An interactive Streamlit application for visualization and inspection
- Processing scripts for radar (InSAR) and optical (Sentinel-2) data
- A merge step to consolidate dual-sensor alerts into a unified schema
- Standardization utilities for specific datasets
- A comprehensive 10/10 verification suite that validates environment, data schemas, buffer compliance, and code-level requirements
- Sector-specific validators to ensure all monitoring sectors load correctly

```mermaid
graph TB
subgraph "Data"
C["data/corridor.geojson"]
A["data/alerts.geojson"]
R["data/radar_alerts.geojson"]
O["data/optical_alerts.geojson"]
end
subgraph "Processing Scripts"
PR["scripts/process_radar.py"]
PO["scripts/process_optical.py"]
MA["scripts/merge_alerts.py"]
SA["standardize_alerts.py"]
JH["scripts/jhimpir_multispectral_audit.py"]
end
subgraph "Application"
APP["app.py"]
end
subgraph "Testing & Validation"
V10["verify_10_of_10.py"]
VS["scripts/verify_app_sectors.py"]
TA["test_app.py"]
end
PR --> R
PO --> O
MA --> A
SA --> A
JH --> A
C --> PR
C --> PO
R --> MA
O --> MA
A --> APP
V10 --> C
V10 --> A
V10 --> PR
V10 --> MA
V10 --> APP
VS --> A
TA --> APP
```

**Diagram sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)
- [scripts/jhimpir_multispectral_audit.py:1-726](file://scripts/jhimpir_multispectral_audit.py#L1-L726)
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [test_app.py:1-4](file://test_app.py#L1-L4)

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [app.py:1-803](file://app.py#L1-L803)

## Core Components
- Verification Suite: A deterministic 10-check suite validating environment files, corridor geometry, alert schema, buffer compliance, and required code patterns in processing scripts and the app.
- Radar Processing: APS removal, LOS-to-vertical decomposition, coherence filtering, distance-based buffering, severity classification, and export to GeoJSON.
- Optical Processing: Dual-season Sentinel-2 NDVI persistence filter, cloud masking, vectorization, and alert generation within statutory RoW buffers.
- Merge Consolidation: Fault-tolerant normalization of SAR and optical features, safe sorting by severity and magnitude, and standardized field population.
- Application: Streamlit UI with sector catalog, layer filters, KPI cards, map interaction, inspector panel, CSV/PDF export, and robust data loading with mtime caching.
- Sector Validators: Assertive checks ensuring each sector’s corridor and alerts exist, are non-empty, and normalize correctly for display.

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)
- [app.py:1-803](file://app.py#L1-L803)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

## Architecture Overview
The testing and validation architecture integrates environment checks, data schema validation, buffer compliance enforcement, and code-level assertions to enforce quality gates before deployment. The flow ensures that:
- Environment files are present and consistent
- Corridor geometry adheres to strict 2D RFC 7946 constraints
- Alerts contain required fields and correct hazard types
- Buffer distances comply with tiered thresholds per sensor type
- Code includes required functions and patterns for safety and enterprise basemaps

```mermaid
flowchart TD
Start(["Start Verification"]) --> EnvCheck["Check requirements.txt & runtime.txt"]
EnvCheck --> CorridorCheck["Validate corridor.geojson 2D vertices & properties"]
CorridorCheck --> AlertSchema["Load alerts.geojson & validate schema"]
AlertSchema --> BufferCheck["Enforce SAR<=60m, OPT<=30m buffer rules"]
BufferCheck --> CodeChecks["Verify process_radar.py, merge_alerts.py, app.py patterns"]
CodeChecks --> Score["Compute pass/fail score"]
Score --> End(["End Verification"])
```

**Diagram sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

## Detailed Component Analysis

### Verification Suite (verify_10_of_10.py)
The suite performs ten checks covering environment presence, corridor geometry, alert schema, buffer compliance, and code-level requirements. It prints a pass/fail summary and computes a score.

Key validations include:
- Presence of requirements.txt and runtime.txt
- Strict 2D RFC 7946 corridor with expected vertex count and no extraneous properties
- Alerts populated with both SAR and optical hazards
- SAR features include vertical_rate_mm_yr and dist_to_centerline_m
- Tiered buffer compliance: SAR <= 60m, OPT <= 30m
- Required functions/patterns in radar processing, merging, and app logic

```mermaid
sequenceDiagram
participant Runner as "Test Runner"
participant Suite as "verify_10_of_10.py"
participant FS as "Filesystem"
participant JSON as "GeoJSON Parser"
Runner->>Suite : Execute verification
Suite->>FS : Check requirements.txt & runtime.txt
Suite->>FS : Read corridor.geojson
Suite->>JSON : Parse coordinates & properties
Suite->>FS : Read alerts.geojson
Suite->>JSON : Parse features & properties
Suite->>FS : Read app.py, process_radar.py, merge_alerts.py
Suite->>Suite : Evaluate checks & compute score
Suite-->>Runner : Print PASS/FAIL results
```

**Diagram sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

### Radar Processing Pipeline (scripts/process_radar.py)
Radar processing implements:
- Atmospheric Phase Screen (APS) removal using planar fitting on high-coherence pixels
- Line-of-Sight (LOS) to vertical displacement conversion using incidence angle
- Annual rate computation based on baseline days
- Persistent scatterer filtering with coherence thresholds
- Distance-based buffering from centerline and severity classification
- Export to GeoJSON with standardized fields

```mermaid
flowchart TD
LoadCorridor["Load corridor.geojson"] --> Buffer["Buffer centerline 60m"]
Buffer --> MaskRaster["Mask disp_tif & corr_tif"]
MaskRaster --> APS["Remove APS ramp"]
APS --> Convert["Convert LOS to Vertical"]
Convert --> Filter["Filter by Coherence & Thresholds"]
Filter --> Classify["Classify Severity"]
Classify --> Export["Export GeoJSON Alerts"]
```

**Diagram sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

**Section sources**
- [scripts/process_radar.py:1-127](file://scripts/process_radar.py#L1-L127)

### Optical Processing Pipeline (scripts/process_optical.py)
Optical processing uses:
- Google Earth Engine initialization and authentication
- Dual-season Sentinel-2 L2A compositing (pre-monsoon and post-monsoon)
- NDVI persistence filter to identify woody canopy encroachment
- Vectorization of persistent clusters within 30m RoW buffer
- Alert generation with standardized fields and recommendations

```mermaid
flowchart TD
InitEE["Initialize Earth Engine"] --> BufferRoW["Build 30m RoW Buffer"]
BufferRoW --> Season1["Season 1: Pre-Monsoon NDVI"]
Season1 --> Season2["Season 2: Post-Monsoon NDVI"]
Season2 --> Filter["NDVI Persistence Filter"]
Filter --> Vectorize["Vectorize Clusters"]
Vectorize --> Alerts["Generate Alerts GeoJSON"]
```

**Diagram sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

**Section sources**
- [scripts/process_optical.py:1-122](file://scripts/process_optical.py#L1-L122)

### Merge Consolidation (scripts/merge_alerts.py)
Merge consolidation provides:
- Fault-tolerant loading of SAR and optical feeds
- Normalization of properties with safe .get() usage
- Safe sorting prioritizing CRITICAL severity and absolute magnitude
- Reassignment of IDs and export to unified alerts.geojson

```mermaid
flowchart TD
LoadSAR["Load SAR GeoJSON"] --> NormalizeSAR["Normalize SAR Features"]
LoadOPT["Load OPT GeoJSON"] --> NormalizeOPT["Normalize OPT Features"]
NormalizeSAR --> Combine["Combine Features"]
NormalizeOPT --> Combine
Combine --> Sort["Sort by Severity & Magnitude"]
Sort --> AssignIDs["Assign Unified IDs"]
AssignIDs --> Export["Export alerts.geojson"]
```

**Diagram sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

**Section sources**
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

### Standardization Utility (standardize_alerts.py)
Standardization utility:
- Reads multispectral input and injects critical foundation breaches at specified indices
- Assigns asset IDs, hazard types, colors, metrics, and recommendations
- Outputs standardized alerts for the Jhimpir IPP corridor

```mermaid
flowchart TD
ReadInput["Read Multispectral GeoJSON"] --> InjectCritical["Inject Critical Indices"]
InjectCritical --> AssignFields["Assign Fields & Metrics"]
AssignFields --> WriteOutput["Write Standardized GeoJSON"]
```

**Diagram sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

**Section sources**
- [standardize_alerts.py:1-92](file://standardize_alerts.py#L1-L92)

### Interactive Application (app.py)
The application provides:
- Sector catalog selection and layer filters
- Mtime-keyed caching for GeoJSON loads
- DataFrame normalization with severity mapping, color assignment, and metric extraction
- PyDeck map rendering with path layers and scatterplot layers
- Inspector panel with fused telemetry metrics, sparklines, and action directives
- CSV and PDF export capabilities

```mermaid
sequenceDiagram
participant User as "User"
participant App as "app.py"
participant Cache as "Streamlit Cache"
participant Map as "PyDeck Map"
participant Inspector as "Inspector Panel"
User->>App : Select Sector & Filters
App->>Cache : Load GeoJSON with mtime key
Cache-->>App : DataFrames
App->>Map : Render PathLayer & ScatterplotLayer
Map-->>App : Selection Event
App->>Inspector : Update Selected Station
Inspector-->>User : Metrics, Sparkline, Directive
User->>App : Export CSV / Download PDF
```

**Diagram sources**
- [app.py:1-803](file://app.py#L1-L803)

**Section sources**
- [app.py:1-803](file://app.py#L1-L803)

### Sector Validators (scripts/verify_app_sectors.py)
Sector validators assert:
- Corridor and alerts files exist for each sector
- Alerts contain features and can be normalized into a DataFrame
- Coordinates, severity, and numeric values are present or defaulted
- Lon/Lat ranges are printed for verification

```mermaid
flowchart TD
ForEachSector["Iterate Sectors"] --> AssertFiles["Assert Corridor & Alerts Exist"]
AssertFiles --> LoadAlerts["Load Alerts GeoJSON"]
LoadAlerts --> NormalizeRows["Normalize Rows & Defaults"]
NormalizeRows --> ValidateRange["Validate Lon/Lat Ranges"]
ValidateRange --> Report["Print Summary"]
```

**Diagram sources**
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

**Section sources**
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

### Conceptual Overview
Conceptually, the testing and validation framework enforces:
- Environment readiness via file presence checks
- Data integrity through schema and buffer compliance
- Code correctness via pattern assertions
- Deployment reliability through sector validation and application sanity checks

```mermaid
flowchart TD
Env["Environment Checks"] --> Data["Data Validation"]
Data --> Code["Code Pattern Checks"]
Code --> Deploy["Deployment Verification"]
Deploy --> Gate["Quality Gate Enforcement"]
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

## Dependency Analysis
Dependencies are declared in requirements.txt and pinned in runtime.txt. The verification suite ensures these files exist, which is a prerequisite for deployment.

```mermaid
graph TB
RT["runtime.txt"] --> ENV["Python Runtime"]
REQ["requirements.txt"] --> DEPS["Python Dependencies"]
DEPS --> APP["app.py"]
DEPS --> RADAR["scripts/process_radar.py"]
DEPS --> OPTICAL["scripts/process_optical.py"]
DEPS --> MERGE["scripts/merge_alerts.py"]
```

**Diagram sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

## Performance Considerations
- Use mtime-keyed caching in the application to avoid stale reads and reduce I/O overhead.
- Prefer union_all over unary_union where applicable to improve performance and avoid deprecated methods.
- Limit feature sampling in radar processing to control output size and processing time.
- Employ server-side reductions in GEE pipelines to minimize client-side data transfer.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and debugging techniques:
- Missing dataset files: Ensure alerts.geojson exists and contains features; the application stops early if missing.
- Empty alerts: Verify processing scripts ran successfully and produced valid outputs.
- Buffer violations: Check dist_to_centerline_m values against thresholds (SAR <= 60m, OPT <= 30m).
- Coordinate precision: Ensure coordinates are rounded to six decimals and strictly 2D.
- Code pattern failures: Confirm required functions like remove_atmospheric_phase_screen, union_all, fit_bounds, and ESRI basemap references are present.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/merge_alerts.py:1-83](file://scripts/merge_alerts.py#L1-L83)

## Conclusion
The testing and validation framework ensures environment readiness, data integrity, buffer compliance, and code correctness. By integrating automated checks, sector validators, and application sanity tests, it enforces quality gates that maintain data processing reliability and deployment confidence. Continuous integration should execute the verification suite, sector validators, and application smoke tests to catch regressions early.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Test Execution Examples
- Run the 10/10 verification suite to evaluate environment, data, and code patterns.
- Execute sector validators to confirm all monitoring sectors load and normalize correctly.
- Launch the application to perform interactive smoke tests and verify map interactions and exports.

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)
- [test_app.py:1-4](file://test_app.py#L1-L4)

### Quality Gate Enforcement
- Fail fast on missing environment files or empty datasets.
- Enforce buffer compliance and schema requirements before deployment.
- Require code patterns for safety and enterprise basemaps.

**Section sources**
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)
- [scripts/verify_app_sectors.py:1-63](file://scripts/verify_app_sectors.py#L1-L63)

### Continuous Integration Best Practices
- Install dependencies from requirements.txt and pin Python version via runtime.txt.
- Execute verification suite and sector validators in CI pipelines.
- Archive generated artifacts (alerts.geojson, reports) for traceability.
- Fail builds on any failed check to prevent unvalidated deployments.

**Section sources**
- [requirements.txt:1-14](file://requirements.txt#L1-L14)
- [runtime.txt:1-2](file://runtime.txt#L1-L2)
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)