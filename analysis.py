from pathlib import Path
import requests
import pandas as pd
import geopandas as gpd

# Study area: San Bernardino Mountains, approximate bounding box
bounds = (-117.45, 33.95, -116.45, 34.55)
start_year, end_year = 2000, 2025
max_records = 9000
root = Path(__file__).resolve().parent
(root / 'data').mkdir(exist_ok=True)
(root / 'results').mkdir(exist_ok=True)
west, south, east, north = bounds
geometry = f'POLYGON(({west} {south},{east} {south},{east} {north},{west} {north},{west} {south}))'

# GBIF kingdom key 5 = Fungi; retain occurrence identifiers for provenance.
rows = []
for offset in range(0, max_records, 300):
    response = requests.get('https://api.gbif.org/v1/occurrence/search', params={
        'taxonKey': 5, 'geometry': geometry, 'year': f'{start_year},{end_year}',
        'hasCoordinate': 'true', 'hasGeospatialIssue': 'false',
        'limit': 300, 'offset': offset}, timeout=90)
    response.raise_for_status()
    page = response.json()
    rows.extend(page['results'])
    if page.get('endOfRecords') or not page['results']:
        break
if not rows:
    raise RuntimeError('GBIF returned no observations.')
columns = ['key', 'species', 'year', 'decimalLatitude', 'decimalLongitude', 'datasetKey', 'license']
raw = pd.DataFrame(rows).reindex(columns=columns)
raw.to_csv(root / 'data/gbif_occurrences.csv', index=False)
obs = raw.dropna(subset=['species', 'year', 'decimalLatitude', 'decimalLongitude']).drop_duplicates('key').copy()
obs['year'] = obs['year'].astype(int)
# Download the official CAL FIRE historical perimeter layer separately.
fire_path = root / 'data/fire_perimeters.geojson'
if not fire_path.exists():
    raise FileNotFoundError('Add CAL FIRE fire_perimeters.geojson to data/; see README.')
fires = gpd.read_file(fire_path).to_crs(4326)
year_col = next((c for c in fires.columns if c.upper() in ['YEAR_', 'YEAR', 'FIRE_YEAR']), None)
if year_col is None:
    raise ValueError('No fire year column found; inspect the perimeter dataset.')
fires['fire_year'] = pd.to_numeric(fires[year_col], errors='coerce')
fires = fires.dropna(subset=['fire_year']).cx[west:east, south:north].copy()
fires = fires[fires.fire_year <= end_year]
points = gpd.GeoDataFrame(obs, geometry=gpd.points_from_xy(obs.decimalLongitude, obs.decimalLatitude), crs=4326)
joined = gpd.sjoin(points, fires[['fire_year', 'geometry']], how='left', predicate='intersects')
# Classify by most recent mapped fire at or before observation year.
prior = joined[joined.fire_year <= joined.year].groupby('key').fire_year.max()
obs['last_fire_year'] = obs.key.map(prior)
obs['years_since_fire'] = obs.year - obs.last_fire_year
obs['group'] = obs.last_fire_year.notna().map({True: 'Mapped prior fire', False: 'No mapped prior fire'})
obs.to_csv(root / 'results/observations.csv', index=False)
obs.groupby(['year', 'group']).agg(records=('key','size'), observed_species=('species','nunique')).reset_index().to_csv(root / 'results/annual_summary.csv', index=False)
fires[['fire_year','geometry']].to_file(root / 'results/fire_boundaries.geojson', driver='GeoJSON')
print(f'Saved {len(obs)} observations. GBIF retrieval capped at {max_records}.')
