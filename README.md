# Phone Care Assistant

A Streamlit app that combines a procedural, interactive 360° smartphone viewer with a Gemini-powered phone-care assistant. The assistant supports English and Malayalam and provides safety-focused troubleshooting guidance.

## Run locally

Requires Python 3.10 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` from `.streamlit/secrets.toml.example`, then add your Gemini API key:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Alternatively, set `GEMINI_API_KEY` in your environment. You can also enter a key in the password field for the current app session. Never commit a real key.

Start the app:

```sh
streamlit run app.py
```

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
- Add `GEMINI_API_KEY` in the Render environment settings.

The 3D viewer loads Three.js r128 from cdnjs and Figtree from Google Fonts, so the browser needs internet access to those services. The viewer includes drag rotation, tilt, zoom, auto-rotation, preset angles, finish choices, and specification tabs.

Displayed device specifications are illustrative sample values and do not describe a specific commercial phone.

## Safety

The assistant provides general information, not a guaranteed diagnosis. Do not open a phone or handle a swollen, leaking, smoking, or overheated battery. Stop charging and seek qualified repair help for serious hardware, electrical, or liquid damage.
