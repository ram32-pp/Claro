---
kind: external_dependency
name: CARTO basemap — Theme-matched dark basemap served by Streamlit
slug: carto-basemap
category: external_dependency
category_hints:
    - client_constraint
scope:
    - '**'
---

### CARTO basemap
- Role: Basemap provider used by Streamlit's DeckGL chart when `map_style=None`.
- Stable constraint: with `.streamlit/config.toml` setting `base = "dark"`, `map_style=None` renders the Carto dark basemap automatically — no API key required. This is the supported, key-free way to get a dark basemap in Streamlit; do not substitute a raw GL-style JSON URL into the same provider.