# Application Sector Verification

<cite>
**Referenced Files in This Document**
- [scripts/verify_app_sectors.py](file://scripts/verify_app_sectors.py)
- [app.py](file://app.py)
- [verify_10_of_10.py](file://verify_10_of_10.py)
- [scripts/merge_alerts.py](file://scripts/merge_alerts.py)
- [data/corridor.geojson](file://data/corridor.geojson)
- [data/alerts.geojson](file://data/alerts.geojson)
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
This document explains the application sector verification utilities that ensure configuration consistency and data integrity across the Claro platform. The focus is on automated validation of sector definitions, asset catalog synchronization, and cross-reference integrity between different data sources. It covers how the system detects configuration drift, missing assets, and inconsistent metadata for utility grid corridors, wind farm sectors, and substation monitoring zones. It also provides guidance for running verification scripts, interpreting error reports, integrating checks into deployment pipelines, and troubleshooting common configuration validation failures.

## Project Structure
The repository contains:
- A Streamlit-based application that renders telemetry dashboards per sector.
- A dedicated sector verification script that validates sector catalogs and alert datasets.
- A broader 10-of-10 verification suite that checks environment files, GeoJSON schema constraints, and code-level expectations.
- Data assets under a `data` directory containing corridor and alert GeoJSON files.

```mermaid
graph TB
App["Application Entry<br/>app.py"]
VerifyAppSectors["Sector Verification Script<br/>scripts/verify_app_sectors.py"]
VerifySuite["10-of-10 Verification Suite<br/>verify_10_of_10.py"]
MergeAlerts["Alert Normalizer<br/>scripts/merge_alerts.py"]
DataCorridor["Corridor GeoJSON<br/>data/corridor.geojson"]
DataAlerts["Alerts GeoJSON<br/>data/alerts.geojson"]
App --> DataCorridor
App --> DataAlerts
VerifyAppSectors --> DataAlerts
VerifySuite --> DataCorridor
VerifySuite --> DataAlerts
VerifySuite --> App
VerifySuite --> MergeAlerts
```

**Diagram sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [verify_10_of_10.py:12-23](file://verify_10_of_10.py#L12-L23)
- [scripts/merge_alerts.py:5-23](file://scripts/merge_alerts.py#L5-L23)

**Section sources**
- [app.py:237-253](file://app.py#L237-L253)
- [scripts/verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [verify_10_of_10.py:1-81](file://verify_10_of_10.py#L1-L81)

## Core Components
- Sector Catalog Definition: Both the application and the verification script define sector catalogs mapping human-readable sector names to file paths and operational modes.
- Asset Catalog Synchronization: The application resolves primary or fallback asset paths and loads GeoJSON with mtime-aware caching to avoid stale reads.
- Cross-Reference Integrity: The verification script asserts presence of corridor and alerts files, ensures non-empty features, normalizes severity and color fields, and computes coordinate ranges.
- Configuration Drift Detection: The 10-of-10 suite checks environment files, corridor geometry constraints, alert schema requirements, and code-level expectations such as map binding and basemap usage.

Key responsibilities:
- Validate sector definitions exist and are consistent between the app and the verification script.
- Ensure alert datasets contain required properties and valid coordinates.
- Enforce buffer compliance and hazard-type distribution for SAR and optical alerts.
- Confirm code-level integration points like map click binding and ROI simulation.

**Section sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [app.py:304-388](file://app.py#L304-L388)
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

## Architecture Overview
The verification architecture consists of three layers:
- Data Layer: Corridor and alerts GeoJSON files provide spatial and attribute data.
- Validation Layer: Scripts assert file existence, schema correctness, and business rules (severity normalization, buffer compliance).
- Application Layer: The Streamlit app consumes validated data, applies filters, and renders interactive telemetry views.

```mermaid
sequenceDiagram
participant User as "Operator"
participant VerifyScript as "verify_app_sectors.py"
participant App as "app.py"
participant Data as "GeoJSON Assets"
User->>VerifyScript : Run sector verification
VerifyScript->>Data : Assert corridor/alerts exist
VerifyScript->>Data : Load alerts and normalize fields
VerifyScript-->>User : Print verified sector summary
User->>App : Launch dashboard
App->>Data : Resolve paths and load GeoJSON
App-->>User : Render telemetry map and inspector
```

**Diagram sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [app.py:304-388](file://app.py#L304-L388)

## Detailed Component Analysis

### Sector Catalog Consistency
Both the application and the verification script define sector catalogs. The verification script’s catalog uses keys like “Renewable IPP: Jhimpir 50MW Wind Corridor” and maps them to specific corridor and alerts files with a mode field (“ipp” or “utility”). The application’s catalog uses slightly different naming but similar structure, mapping sectors to corridor and alerts paths with a type field.

Consistency checks:
- File path alignment: Ensure both catalogs point to existing files.
- Mode/type alignment: Ensure “ipp” vs “utility” classification matches expected behavior.
- Feature count: Alerts must contain at least one feature.

```mermaid
flowchart TD
Start(["Start Sector Validation"]) --> ReadCatalog["Read Sector Catalog"]
ReadCatalog --> ForEachSector{"For Each Sector"}
ForEachSector --> CheckFiles["Assert Corridor & Alerts Exist"]
CheckFiles --> LoadAlerts["Load Alerts GeoJSON"]
LoadAlerts --> HasFeatures{"Has Features?"}
HasFeatures --> |No| FailEmpty["Fail: No Features"]
HasFeatures --> |Yes| NormalizeFields["Normalize Severity & Color Fields"]
NormalizeFields --> ComputeRanges["Compute Lon/Lat Ranges"]
ComputeRanges --> Report["Print Verified Summary"]
Report --> End(["End"])
FailEmpty --> End
```

**Diagram sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)

**Section sources**
- [scripts/verify_app_sectors.py:5-21](file://scripts/verify_app_sectors.py#L5-L21)
- [app.py:237-253](file://app.py#L237-L253)

### Asset Catalog Synchronization
The application resolves asset paths using a fallback strategy:
- Primary path from sector catalog.
- Fallback by basename.
- Fallback under `data/`.
- Fallback renaming for IPP assets.

It then loads GeoJSON with mtime-keyed caching to prevent stale reads. If alerts are missing or empty, it stops execution and shows an error.

```mermaid
flowchart TD
Start(["Resolve Asset Paths"]) --> CandidateList["Build Candidate Paths"]
CandidateList --> ExistsCheck{"Path Exists & Non-Empty?"}
ExistsCheck --> |Yes| UsePath["Use Resolved Path"]
ExistsCheck --> |No| NextCandidate["Try Next Candidate"]
NextCandidate --> ExistsCheck
UsePath --> LoadGeoJSON["Load GeoJSON with MTime Cache"]
LoadGeoJSON --> EmptyCheck{"Features Empty?"}
EmptyCheck --> |Yes| StopError["Stop With Error"]
EmptyCheck --> |No| BuildDataFrame["Build Sector DataFrame"]
BuildDataFrame --> End(["Ready for Rendering"])
```

**Diagram sources**
- [app.py:304-388](file://app.py#L304-L388)

**Section sources**
- [app.py:304-388](file://app.py#L304-L388)

### Cross-Reference Integrity Between Data Sources
The verification script performs:
- Presence assertions for corridor and alerts files.
- Feature count validation.
- Field normalization for severity and color.
- Numeric value harmonization between numeric_val and ndwi_soil_saturation.
- Coordinate extraction and range computation.

The 10-of-10 suite adds:
- Environment file presence checks.
- Strict 2D RFC 7946 corridor geometry validation.
- Alert schema checks including hazard-type distribution and required fields.
- Buffer compliance enforcement for SAR and optical alerts.
- Code-level checks for process_radar.py, merge_alerts.py, and app.py integration points.

```mermaid
flowchart TD
Start(["Cross-Reference Validation"]) --> EnvChecks["Check Environment Files"]
EnvChecks --> CorridorSchema["Validate Corridor Geometry"]
CorridorSchema --> AlertsSchema["Validate Alerts Schema"]
AlertsSchema --> BufferCompliance["Enforce Buffer Compliance"]
BufferCompliance --> CodeChecks["Run Code-Level Checks"]
CodeChecks --> Score["Compute Pass/Fail Score"]
Score --> End(["Report Results"])
```

**Diagram sources**
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

**Section sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

### Verification Algorithms for Configuration Drift, Missing Assets, and Inconsistent Metadata
- Configuration Drift Detection:
  - Compare sector catalog keys and file mappings between app and verification script.
  - Validate that corridor and alerts paths referenced by sectors exist and are non-empty.
- Missing Assets Detection:
  - Assert corridor and alerts files exist before processing.
  - Stop execution if alerts dataset is missing or contains zero features.
- Inconsistent Metadata Detection:
  - Normalize severity values to a fixed set; default to nominal when invalid.
  - Ensure color_rgb defaults based on severity when missing.
  - Harmonize numeric_val and ndwi_soil_saturation fields.
  - Enforce buffer compliance thresholds per hazard type.

```mermaid
flowchart TD
Start(["Drift & Integrity Checks"]) --> CatalogSync["Sync Sector Catalogs"]
CatalogSync --> AssetPresence["Assert Asset Presence"]
AssetPresence --> MetadataNormalization["Normalize Metadata Fields"]
MetadataNormalization --> BufferRules["Apply Buffer Rules"]
BufferRules --> ReportIssues["Report Issues & Scores"]
ReportIssues --> End(["Validation Complete"])
```

**Diagram sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

**Section sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

### Concrete Examples of Verification Script Execution and Error Reporting
- Running the sector verification script:
  - Execute the script to validate each sector defined in its catalog.
  - Expected output includes per-sector summaries with station counts, mode, and coordinate ranges.
  - On success, the script prints a final success message.
- Error reporting formats:
  - Missing corridor or alerts files trigger assertion errors with file paths.
  - Empty alerts datasets cause assertion failures indicating no features.
  - The application displays user-facing errors when datasets are missing or empty.

Example outputs:
- Per-sector summary line: “Verified ‘{sector name}’: {count} stations, Mode: {mode}, Lon range: [{min},{max}], Lat range: [{min},{max}]”.
- Final success message: “ALL SECTORS VALIDATED SUCCESSFULLY!”
- Application error messages: “Missing dataset file: '{alerts_path}'. Run processing first.” and “Dataset '{alerts_path}' contains zero alert features.”

**Section sources**
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [app.py:447-463](file://app.py#L447-L463)

### Remediation Procedures for Detected Inconsistencies
- Missing Corridor or Alerts Files:
  - Regenerate or copy the required GeoJSON files to the expected paths.
  - Ensure filenames match those referenced in the sector catalogs.
- Empty Alerts Datasets:
  - Re-run processing pipelines to populate alerts with normalized features.
  - Validate that hazard_type and required fields are present.
- Invalid Severity or Missing Colors:
  - Normalize severity values to CRITICAL, WARNING, or NOMINAL.
  - Provide color_rgb defaults based on severity.
- Buffer Compliance Violations:
  - Filter or correct alerts exceeding buffer thresholds per hazard type.
- Code-Level Integration Issues:
  - Update process_radar.py to include atmospheric phase screen removal and union_all logic.
  - Ensure merge_alerts.py uses safe .get() sorting.
  - Confirm app.py has orthogonal KPIs, fit_bounds(), bidirectional map click binding, and enterprise basemap usage.

**Section sources**
- [verify_10_of_10.py:50-74](file://verify_10_of_10.py#L50-L74)
- [scripts/merge_alerts.py:5-23](file://scripts/merge_alerts.py#L5-L23)

## Dependency Analysis
The verification utilities depend on:
- GeoJSON data files for corridors and alerts.
- Python libraries: json, os, pandas.
- Streamlit components for the application layer.

```mermaid
graph TB
VerifyAppSectors["verify_app_sectors.py"] --> Pandas["pandas"]
VerifyAppSectors --> JSON["json"]
VerifyAppSectors --> OS["os"]
App["app.py"] --> Streamlit["streamlit"]
App --> PyDeck["pydeck"]
App --> Pandas
App --> JSON
VerifySuite["verify_10_of_10.py"] --> Pathlib["pathlib"]
VerifySuite --> JSON
```

**Diagram sources**
- [scripts/verify_app_sectors.py:1-3](file://scripts/verify_app_sectors.py#L1-L3)
- [app.py:7-14](file://app.py#L7-L14)
- [verify_10_of_10.py:1-2](file://verify_10_of_10.py#L1-L2)

**Section sources**
- [scripts/verify_app_sectors.py:1-3](file://scripts/verify_app_sectors.py#L1-L3)
- [app.py:7-14](file://app.py#L7-L14)
- [verify_10_of_10.py:1-2](file://verify_10_of_10.py#L1-L2)

## Performance Considerations
- Caching Strategy: The application uses mtime-keyed caching to avoid reloading unchanged GeoJSON files, improving dashboard responsiveness.
- Data Normalization: Field normalization occurs during DataFrame construction; ensure minimal redundant computations by leveraging vectorized operations where possible.
- Filtering Efficiency: Apply sensor layer and severity filters early to reduce rendering overhead.
- Map Rendering: Limit the number of scatterplot points and use appropriate zoom levels based on coordinate spans.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common configuration validation failures and resolutions:
- Missing Dataset File:
  - Symptom: Application stops with an error indicating a missing alerts file.
  - Resolution: Generate or place the alerts GeoJSON at the expected path; re-run processing pipelines.
- Zero Alert Features:
  - Symptom: Application reports that the dataset contains zero alert features.
  - Resolution: Populate alerts with normalized features; verify hazard_type and required fields.
- Assertion Errors in Verification Script:
  - Symptom: Script fails due to missing corridor or alerts files or empty features.
  - Resolution: Ensure all referenced files exist and contain valid GeoJSON features.
- Buffer Compliance Failures:
  - Symptom: Alerts exceed buffer thresholds for their hazard types.
  - Resolution: Filter or correct alerts to comply with SAR<=60m and OPT<=30m rules.
- Code-Level Check Failures:
  - Symptom: 10-of-10 suite reports missing functions or patterns in scripts/app.
  - Resolution: Update scripts and app code to meet the specified integration requirements.

**Section sources**
- [app.py:447-463](file://app.py#L447-L463)
- [scripts/verify_app_sectors.py:23-62](file://scripts/verify_app_sectors.py#L23-L62)
- [verify_10_of_10.py:6-74](file://verify_10_of_10.py#L6-L74)

## Conclusion
The Claro platform’s application sector verification utilities provide robust checks for configuration consistency and data integrity. They validate sector definitions, synchronize asset catalogs, and enforce cross-reference integrity across utility grid corridors, wind farm sectors, and substation monitoring zones. By integrating these checks into deployment pipelines and automated quality assurance workflows, operators can detect configuration drift, missing assets, and inconsistent metadata early, ensuring reliable telemetry visualization and actionable maintenance directives.

[No sources needed since this section summarizes without analyzing specific files]