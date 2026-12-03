---
kind: configuration_system
name: Minimal Streamlit + Env-Var Configuration (No Central Config System)
category: configuration_system
scope:
    - '**'
source_files:
    - .streamlit/config.toml
    - app.py
    - scripts/jhimpir_multispectral_audit.py
    - runtime.txt
    - requirements.txt
---

## What system/approach is used

Claro v5.0 has **no centralized configuration framework**. There is no `config/` directory, no `.env` loader, no YAML/TOML settings file for application behavior, and no feature-flag registry. The only configuration artifacts in the repository are:

1. **Streamlit theme config** — `.streamlit/config.toml`, which sets the dark UI theme colors, fonts, and padding.
2. **Runtime / dependency metadata** — `runtime.txt` pins Python 3.11; `requirements.txt` lists dependencies.
3. **Environment variables read at runtime** — a single use of `os.environ.get(...)` inside `scripts/jhimpir_multispectral_audit.py` for Google Earth Engine project identification.
4. **Hard-coded defaults** — all other "configuration" (sector catalog, data paths, severity thresholds, ROI constants) is embedded directly in `app.py` as Python literals.

## Key files and packages

- `.streamlit/config.toml` — Streamlit theme configuration (`base = "dark"`, primary color `#38bdf8`, background `#0b0f19`, font `Inter`, code font `JetBrains Mono`).
- `app.py` — the Streamlit entry point. Contains the entire sector catalog (`SECTOR_CATALOG`), sidebar controls, ROI constants (`annual_monitoring_m = 1.25`), default coherence values per sector type, and the `resolve_filepath()` fallback resolver.
- `scripts/jhimpir_multispectral_audit.py` — the only place environment variables are consumed: `project_id or os.environ.get("EE_PROJECT") or os.environ.get("GOOGLE_CLOUD_PROJECT")`.
- `runtime.txt` — declares `python-3.11`.
- `requirements.txt` — dependency list (no config-related packages such as `pydantic-settings`, `dynaconf`, `python-dotenv`, or `hydra`).

## Architecture and conventions

- **Configuration lives next to the code that uses it.** There is no shared config module. Each script reads its own inputs inline.
- **Defaults-first, env-var override pattern** is used exactly once: `jhimpir_multispectral_audit.py` accepts an explicit `project_id` argument, then falls back to `EE_PROJECT`, then `GOOGLE_CLOUD_PROJECT`. This is the only documented precedence rule in the repo.
- **File path resolution is local and relative.** `app.py::resolve_filepath()` tries the literal path, then `os.path.basename`, then `data/<basename>`, then a `jhimpir_ipp_asset` → `jhimpir_iip_asset` rename. It returns `None` if nothing exists, and the caller reports a missing dataset error.
- **Data selection is driven by a hard-coded catalog**, not by scanning a directory or reading a manifest. `SECTOR_CATALOG` maps three sector names to fixed `corridor` and `alerts` GeoJSON paths plus a `type` (`utility` or `ipp`).
- **UI/theme configuration is split between two places**: `.streamlit/config.toml` for Streamlit's built-in theme, and an inline CSS string in `app.py` that overrides page title, layout, sidebar colors, button styles, KPI card styling, and typography. Both must be kept in sync manually.
- **No secrets management.** No `.env` file, no secret rotation, no encrypted store. Credentials would have to be injected via the process environment (as shown for `EE_PROJECT` / `GOOGLE_CLOUD_PROJECT`).

## Conventions and constraints

- **Convention observed:** Application behavior flags (sectors, layers, severities, ROI numbers) are defined as Python literals in `app.py` rather than externalized. Changing them requires editing source.
- **Convention observed:** Data paths are resolved through `resolve_filepath()`, which prefers the configured path but silently falls back to `data/<basename>` and a renamed variant. Callers should check for `None` before using the result.
- **Convention observed:** When an environment variable is needed, the pattern is `explicit_arg or os.environ.get("VAR_A") or os.environ.get("VAR_B")`, with the most specific var first.
- **Constraint enforced by Streamlit:** Theme customization is expected to live in `.streamlit/config.toml`; the inline CSS in `app.py` is a secondary override layer.
- **Constraint enforced by the app:** If `resolve_filepath()` returns `None` for alerts, `app.py` calls `st.error(...)` and `st.stop()`, so a missing dataset halts the app rather than crashing later.
- **Constraint enforced by CI/runtime:** `runtime.txt` pins `python-3.11`, so any config/loader package added must remain compatible with that version.
- **Not present:** No schema validation, no required-variable checks, no config migration tooling, no feature flags beyond the hard-coded `SECTOR_CATALOG` keys.