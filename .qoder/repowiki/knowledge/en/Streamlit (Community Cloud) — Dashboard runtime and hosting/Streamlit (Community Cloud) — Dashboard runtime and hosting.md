---
kind: external_dependency
name: Streamlit (Community Cloud) — Dashboard runtime and hosting
slug: streamlit
category: external_dependency
category_hints:
    - vendor_identity
scope:
    - '**'
---

### Streamlit
- Role: UI framework and deployment target for the Claro dashboard (`app.py`).
- Deployment: hosted on Streamlit Community Cloud (the conversation references `https://claro11.streamlit.app/`).
- Stable constraint: `matplotlib` is imported directly by `app.py` and must be declared in `requirements.txt` because it is not a transitive Streamlit dependency — omitting it crashes the cloud deployment at import time.