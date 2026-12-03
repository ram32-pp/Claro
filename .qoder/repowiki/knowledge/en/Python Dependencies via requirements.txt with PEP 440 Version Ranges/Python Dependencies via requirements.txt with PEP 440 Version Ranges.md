---
kind: dependency_management
name: Python Dependencies via requirements.txt with PEP 440 Version Ranges
category: dependency_management
scope:
    - '**'
source_files:
    - requirements.txt
    - runtime.txt
---

## Approach

Claro uses the standard Python `requirements.txt` file as its sole dependency manifest. There is no lockfile, no virtual environment committed to source control (`.venv/` is gitignored), and no alternative package manager configuration (`pipenv`, `poetry`, `Pipfile`, `pyproject.toml`, or `setup.py` are absent from the repository).

## Key Files

- `requirements.txt` — declares all third-party packages with minimum version pins using PEP 440 `>=` ranges.
- `runtime.txt` — pinned to `python-3.11`; this is consumed by Heroku-style deployment tooling to select the runtime interpreter.
- `.gitignore` — excludes `.venv/` and `__pycache__/`, so the local virtual environment is not tracked.

## Architecture and Conventions

- **Dependency declaration**: Each line in `requirements.txt` follows `<package> >= <version>` (e.g. `streamlit>=1.35.0`, `geopandas>=0.14.0`). No upper bounds or exact pins are used; versions are specified as lower-bound ranges.
- **Runtime pinning**: The Python interpreter is fixed at `3.11` via `runtime.txt`, while the comment header of `requirements.txt` states a target range of `Python 3.11 / 3.12 / 3.14 LTS` — these two sources are not synchronized programmatically.
- **No vendoring or private registry**: There is no `vendor/` directory, no `--index-url` overrides, no `PIP_INDEX_URL` configuration, and no private PyPI mirror referenced anywhere in the repo.
- **No lockfile**: Dependency resolution is left to the installer (`pip install -r requirements.txt`) at build time; reproducibility across environments is not enforced by a committed lockfile.
- **Deployment context**: `runtime.txt` indicates Heroku-style deployment, where dependencies would be installed via `pip install -r requirements.txt` during the build phase.

## Constraints and Rules

- **Observed convention only** (not enforced by tooling): All third-party dependencies are declared exclusively in `requirements.txt` using PEP 440 minimum-version specifiers; no other package manager files exist in the repository.
- **Interpreter pin**: Deployment targets will use Python 3.11 as dictated by `runtime.txt`.
- **No enforcement mechanism**: There is no CI step, pre-commit hook, or script that validates that `requirements.txt` matches an actual resolved environment or that it stays in sync with `runtime.txt`.