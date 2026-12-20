# Mobile Phone Technology

A Streamlit product viewer for exploring a conceptual smartphone in an interactive 360-degree Three.js scene.

## Run locally

Requires Python 3.10 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The viewer loads Three.js r128 from cdnjs and Figtree from Google Fonts, so the browser needs internet access to those services.

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

The viewer supports drag rotation, vertical tilt, zoom, auto-rotation, preset angles, and four finishes. Overview, sample specifications, and display and camera information appear below the viewer. Specification values are illustrative examples, not measurements of a specific phone.
