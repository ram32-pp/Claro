---
kind: error_handling
name: Ad-hoc Python Exception Handling Across Scripts and Streamlit App
category: error_handling
scope:
    - '**'
source_files:
    - app.py
    - scripts/merge_alerts.py
    - scripts/sindhorb_analyzer.py
    - standardize_alerts.py
    - scripts/jhimpir_multispectral_audit.py
    - scripts/process_optical.py
---

## Overview

Claro v5.0 is a small Streamlit demo engine plus a handful of standalone processing scripts. It has no dedicated error-handling framework, custom exception hierarchy, or centralized logging configuration. Errors are handled in an ad-hoc, per-file manner using three distinct patterns depending on context.

## Patterns Observed

### 1. Streamlit UI-level failures (`app.py`)

The main application uses Streamlit's built-in user-facing primitives:

- `st.error(message)` followed by `st.stop()` to halt execution when required data is missing (lines 450–463). This surfaces a red banner in the UI and stops the script rather than raising.
- A bare `try / except Exception: pass` around pydeck selection sync (lines 641–648) silently swallows any exception from `map_state.selection`, treating it as non-fatal — the map still renders even if click-to-inspector sync fails.

No custom exceptions, no structured logging, no error codes are used in the app.

### 2. Script-level validation via explicit `raise FileNotFoundError`

Two standalone scripts raise `FileNotFoundError` directly when input data is absent:

- `scripts/sindhorb_analyzer.py` lines 21–22: raises when no `.geojson` is found.
- `scripts/sindhorb_analyzer.py` lines 29–30: raises when both `*_unw_phase.tif` and `*_corr.tif` are not present.
- `standardize_alerts.py` line 12: raises when the multi-spectral dataset file is missing.

These are top-level script entry points; there is no surrounding `try/except`, so callers see the raw `FileNotFoundError` traceback.

### 3. Fault-tolerant optional inputs via `try / except FileNotFoundError`

`scripts/merge_alerts.py` treats missing sensor feeds as warnings, not fatal errors:

- Lines 43–50: wraps radar GeoJSON loading in `try / except FileNotFoundError`, printing `"Warning: radar_alerts.geojson not found. Skipping SAR feed."` and continuing.
- Lines 52–61: same pattern for optical alerts.

This allows the merger to produce a partial output even if one sensor feed is absent.

### 4. Optional dependency fallbacks via `try / except ImportError`

Several scripts guard optional third-party imports:

- `scripts/jhimpir_multispectral_audit.py`: multiple `try / except ImportError` blocks (lines 38–40, 61–64, 84–87) fall back to alternative modules or print warnings.
- `scripts/process_optical.py` lines 17–27: similar pattern.

When an import fails, the code either prints a warning or continues with reduced functionality rather than aborting.

### 5. Broad `except Exception` as a catch-all

Beyond the pydeck block in `app.py`, `scripts/jhimpir_multispectral_audit.py` uses broad `except Exception as e:` blocks (lines 48, 101, 122) that log the caught exception but continue execution. These act as local safety nets around individual processing steps.

## Conventions and Constraints

- **No custom exception types**: The codebase does not define any domain-specific exception classes (no `ClaroError`, `ProcessingError`, etc.). All raised errors are standard-library exceptions (`FileNotFoundError`).
- **No centralized logger**: There is no `logging` module setup, no log levels, no handler configuration. Diagnostics go through `print()` statements (e.g., merge_alerts.py "Loaded X radar/optical alerts", "SUCCESS: Exported...").
- **No panic/recover equivalent**: Python has no `panic`/`recover`; the closest is the broad `except Exception: pass` in `app.py`, which is intentionally silent.
- **No middleware layer**: As a Streamlit single-script app, there is no request/response middleware. Error handling is inline at the point of failure.
- **User-visible vs. internal errors are distinguished only by API choice**: `st.error()` + `st.stop()` is used for user-facing data-missing conditions; `raise FileNotFoundError` is used for script preconditions; `try/except FileNotFoundError` is used for optional inputs.
- **Severity normalization is defensive but not error-driven**: `validate_and_normalize_feature` in `merge_alerts.py` coerces unknown severity values to `"WARNING"` (line 12–14) rather than raising, treating malformed alert data as recoverable.

## Key Files

| File | Role |
|---|---|
| `app.py` | Streamlit UI — uses `st.error` + `st.stop` and a silent `except Exception` |
| `scripts/merge_alerts.py` | Fault-tolerant merger — catches `FileNotFoundError` per feed |
| `scripts/sindhorb_analyzer.py` | Raises `FileNotFoundError` for missing inputs |
| `standardize_alerts.py` | Raises `FileNotFoundError` for missing dataset |
| `scripts/jhimpir_multispectral_audit.py` | Optional-import guards and broad `except Exception` fallbacks |
| `scripts/process_optical.py` | Optional-import guards |

## Summary

Error handling in Claro is pragmatic and localized: the Streamlit UI communicates failures to users through `st.error`, standalone scripts fail fast with `FileNotFoundError` when required inputs are absent, and optional inputs are swallowed with `try/except FileNotFoundError`. There is no shared error taxonomy, no logging framework, and no global error middleware.