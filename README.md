# Wildfire and fungal biodiversity

An exploratory Python and Streamlit project examining documented fungal occurrences and mapped fire history in the San Bernardino Mountains, California.

## Run locally

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Obtain the historical fire perimeter dataset from CAL FIRE FRAP (https://www.fire.ca.gov/what-we-do/fire-resource-assessment-program). Export the perimeter layer as GeoJSON in QGIS or download a GeoJSON export from the official data portal. Save it as `data/fire_perimeters.geojson`. It must contain polygon geometries, a CRS, and a fire year field (`YEAR_`, `YEAR`, or `FIRE_YEAR`).
3. Run `python analysis.py` to retrieve GBIF records and spatially join them with mapped fire perimeters.
4. Run `python -m streamlit run app.py` to open the dashboard.

## Methods

The script requests georeferenced fungal records from the GBIF occurrence API (https://www.gbif.org/developer/occurrence), removes missing species/coordinates and duplicate occurrence IDs, and identifies the most recent mapped fire in or before each observation year. The dashboard filters records by species, year and mapped prior fire history, displays a map and annual observed species counts, and exports filtered records.

## Limitations

The study bounding box is approximate. Retrieval is capped at 9,000 records, not a complete or random sample. Occurrence counts and observed species richness depend on sampling effort and identification quality. Same-year fires may have occurred after an observation; annual dates do not establish temporal order within a year. No mapped prior fire does not establish that a site never burned. Fire perimeter coverage, spatial uncertainty and repeated sampling can affect results. This is not a causal analysis or a controlled pre/post study.

## Provenance and status

GBIF record IDs, dataset keys and licenses are retained in the raw output. Review individual dataset licenses before redistributing occurrence records; obtain a GBIF download DOI for formal research citation. Cite the exact CAL FIRE perimeter release used. Code was developed with AI assistance as an educational project. Live data retrieval and full dashboard execution have not yet been verified; no empirical results are supplied.
