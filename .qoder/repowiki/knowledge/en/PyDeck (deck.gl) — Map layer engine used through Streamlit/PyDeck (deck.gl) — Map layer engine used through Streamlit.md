---
kind: external_dependency
name: PyDeck (deck.gl) — Map layer engine used through Streamlit
slug: pydeck-deckgl
category: external_dependency
category_hints:
    - framework_behavior
scope:
    - '**'
---

### PyDeck / deck.gl
- Stable integration pattern: when using Streamlit's built-in Carto provider (`mapProvider='carto'`), pass `map_style=None` to let Streamlit pick the theme-matched Carto basemap. Passing a raw Mapbox-GL style JSON URL (e.g. `basemaps.cartocdn.com/.../style.json`) serializes with `mapProvider='carto'` but fails to render (black canvas) because the Carto provider cannot consume an arbitrary GL `style.json` without a Mapbox token.
- Layer availability: `TileLayer` (from `@deck.gl/geo-layers`) is not reliably bundled in Streamlit's JS bundle, so relying on it can cause serialization/runtime failures; prefer the built-in Carto basemap path instead of a custom `TileLayer` tile URL.