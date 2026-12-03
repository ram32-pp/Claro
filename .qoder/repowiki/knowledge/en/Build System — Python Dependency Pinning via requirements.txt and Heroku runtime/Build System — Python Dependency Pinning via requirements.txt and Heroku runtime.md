---
kind: build_system
name: Build System — Python Dependency Pinning via requirements.txt and Heroku runtime.txt
category: build_system
scope:
    - '**'
source_files:
    - requirements.txt
    - runtime.txt
    - .gitignore
    - .streamlit/config.toml
---

## What system/approach is used

The repository has no Makefile, Dockerfile, CI pipeline, or shell build scripts. Build and packaging are reduced to two plain-text manifests:

- `requirements.txt` — declares the Python dependency graph for the Streamlit app and its processing scripts.
- `runtime.txt` — pins the CPython interpreter version for the hosting platform (Heroku).

There is no virtualenv bootstrapping script, no `setup.py`/`pyproject.toml`, no container image definition, and no CI configuration under `.github/`. The only environment artifact present in the tree is a local `.venv/` directory (gitignored), indicating developers create their own venvs manually.

## Key files and packages

- `requirements.txt` — lists 12 top-level dependencies with minimum-version constraints (`>=`). Target interpreters are documented in the file header as Python 3.11 / 3.12 / 3.14 LTS.
- `runtime.txt` — single entry `python-3.11`, which is the concrete interpreter version selected by the host platform.
- `.streamlit/config.toml` — Streamlit runtime configuration (not a build tool, but part of the deployment surface).
- `.gitignore` — excludes `.venv/`, `__pycache__/`, and other generated artifacts from version control.

## Architecture and conventions

- **Interpreter pinning**: `runtime.txt` fixes Python 3.11 at deploy time, while `requirements.txt` documents a broader supported range (3.11–3.14). This means the deployed runtime is narrower than the documented support window.
- **Dependency resolution**: flat `pip install -r requirements.txt` style; no resolver lock file (no `requirements.lock`, `Pipfile.lock`, `poetry.lock`, etc.). Versions are expressed as lower bounds only.
- **No packaging metadata**: there is no `setup.py`, `pyproject.toml`, or package manifest, so the repo is consumed as a script bundle rather than an installable distribution.
- **No containerization or CI**: no `Dockerfile`, no GitHub Actions/GitLab CI/YAML, no `Makefile`, no `build.sh`. Reproducibility relies on the pinned `runtime.txt` and the `>=` constraints in `requirements.txt`.
- **Local dev workflow implied by `.gitignore`**: developers are expected to create a virtualenv (`.venv/`) and install dependencies into it; that venv is not committed.

## Conventions and constraints

- **Constraint observed**: `runtime.txt` contains exactly one line, `python-3.11`, which selects the interpreter for the hosting platform. (Source: `runtime.txt`)
- **Constraint observed**: `requirements.txt` uses `>=` minimum-version specifiers for every dependency and documents target interpreters 3.11 / 3.12 / 3.14 LTS in its header comment. (Source: `requirements.txt`)
- **Convention observed**: all Python source lives at the repository root (`app.py`, `standardize_alerts.py`, `test_app.py`, `verify_10_of_10.py`) plus a `scripts/` subdirectory for standalone processors; there is no `src/` layout.
- **Convention observed**: generated caches (`__pycache__/`) and local virtual environments (`.venv/`) are excluded from version control via `.gitignore`.
- **Not present**: no automated test runner invocation, no lint/typecheck step, no release/tagging convention, no cross-compilation targets, and no artifact upload mechanism were found in this repository.