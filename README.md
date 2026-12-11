# RoadSafe — Capstone 1 prototype
Lawrence C. Resomadero | Agusan del Sur State University

All bundled data are fictional. Coordinates are metric schematic positions, not GPS. Do not publish confidential real records. See README.txt for dataset semantics.

## Run locally
Python 3.11 or 3.12 recommended.
`python -m pip install -r requirements.txt`
`python -m streamlit run app.py`

## Deploy
Create a GitHub repository named roadsafe. Upload the extracted files (not the ZIP itself), including app.py, analytics.py, requirements.txt and three CSVs. The optional .streamlit/config.toml sets the theme. Commit to main. Sign in at https://share.streamlit.io/ and connect GitHub. Choose Create app, select the repository, branch main, main file app.py, and deploy. The platform assigns the live URL. Official guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Limitations
DBSCAN identifies spatial concentrations, not causation or exposure-adjusted risk. Inventory-based priority flags are demonstration rules. Uploaded coordinates must share a metric CRS. The app has no authentication layer; use only synthetic or approved public data on a public deployment. No real geographic basemap is used with fictional coordinates.
