from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
import json

root = Path(__file__).resolve().parent
st.title('Wildfire and fungal observations')
st.caption('Exploratory occurrence records, not estimates of abundance or causal fire effects.')
path = root / 'results/observations.csv'
if not path.exists():
    st.info('Run analysis.py first; see README for the CAL FIRE input.')
    st.stop()
df = pd.read_csv(path)
lo, hi = int(df.year.min()), int(df.year.max())
years = st.sidebar.slider('Observation years', lo, hi, (lo, hi)) if lo < hi else (lo, hi)
groups = st.sidebar.multiselect('Fire history', sorted(df.group.unique()), default=sorted(df.group.unique()))
species = st.sidebar.multiselect('Species (empty = all)', sorted(df.species.unique()))
view = df[df.year.between(*years) & df.group.isin(groups)]
if species:
    view = view[view.species.isin(species)]
st.metric('Occurrence records', len(view))
st.metric('Observed species', view.species.nunique())
fig = px.scatter_map(view, lat='decimalLatitude', lon='decimalLongitude', color='group', hover_name='species', zoom=8, center={'lat':34.25,'lon':-116.95}, map_style='open-street-map')
fire_file = root / 'results/fire_boundaries.geojson'
if fire_file.exists():
    fig.update_layout(map_layers=[dict(sourcetype='geojson', source=json.loads(fire_file.read_text()), type='line', color='orange', line={'width':1})])
st.plotly_chart(fig, use_container_width=True)
summary = view.groupby(['year','group']).agg(records=('key','size'), observed_species=('species','nunique')).reset_index()
st.plotly_chart(px.line(summary, x='year', y='observed_species', color='group', markers=True), use_container_width=True)
st.download_button('Download filtered records', view.to_csv(index=False), 'fungal_observations.csv')
