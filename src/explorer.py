"""Streamlit views backed entirely by the published study tables."""
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from evidence import TABLES, omit_pairs, weekly_effect
from geography.night_theme import night_chart


def explore():
    st.header('How sensitive are the results?')
    mode = st.radio('Analysis', ['Route stability', 'Complete weeks', 'Daily tests', 'Source tables'])
    if mode == 'Route stability':
        data = omit_pairs(pd.read_csv(TABLES / '11_matched_routes.csv'))
        st.write('Each point removes one directed pair, including every distance band for that pair. The other groups keep equal weight.')
        key = st.radio('Median gap', ['Minutes', 'USD'], horizontal=True).lower()
        y = data[key]
        st.metric('Range across 52 exclusions', f'{y.min():.4f} to {y.max():.4f} {key.upper() if key=="usd" else key}')
        fig = go.Figure(go.Scatter(x=list(range(1,len(data)+1)), y=y, mode='markers',
            marker=dict(color='#FFCA32',size=10), customdata=data[['origin','destination','removed']],
            hovertemplate='%{customdata[0]} → %{customdata[1]}<br>Groups omitted: %{customdata[2]}<br>Gap: %{y:.4f}<extra></extra>'))
        fig.update_layout(xaxis_title='Omitted pair, ordered by zone IDs',yaxis_title='Median gap ('+key.upper()+')',height=390)
        if y.max()-y.min() < .01:
            fig.update_yaxes(range=[0,float(y.max())*1.2])
        night_chart(fig, theme=None, width='stretch')
        st.caption('11:00 minus 05:00. This range measures sensitivity to a single pair. It is not a confidence interval.')
        stem = 'pair_exclusions'
    elif mode == 'Complete weeks':
        values = weekly_effect(pd.read_csv(TABLES / '07_daily_trips.csv'))
        data = values.rename('weekday_minus_weekend').reset_index()
        st.write('Mean daily pickups on weekdays minus weekends, Monday through Sunday. Only complete weeks enter.')
        fig = go.Figure(go.Bar(x=values.index.strftime('%d %b'),y=values,
            marker_color=['#FFCA32' if v>0 else '#65C8FF' for v in values],
            hovertemplate='%{x} · %{y:+,.1f} pickups/day<extra></extra>'))
        fig.update_layout(xaxis_title='Week starting in 2025',yaxis_title='Difference in daily pickups')
        night_chart(fig,theme=None,width='stretch')
        st.caption('Weekdays led in three weeks and weekends in five. Partial weeks remain in the 61-day analysis.')
        stem = 'complete_weeks'
    elif mode == 'Daily tests':
        data = pd.read_csv(TABLES / '10_welch.csv')
        st.write('Weekday minus weekend means of daily counts, or daily medians for motion. Welch intervals are pointwise. Bonferroni adjusts seven p-values.')
        st.caption('Night 00–04, morning 07–09, evening 17–19. Motion 08–18 inclusive. Units are pickups, mph or minutes.')
        stem = '10_welch'
    else:
        names = sorted(p.stem for p in TABLES.glob('*.csv'))
        stem = st.selectbox('Published table',names)
        data = pd.read_csv(TABLES / (stem+'.csv'))
        st.caption(f'{len(data):,} rows. These are full study results, independent of filters in other views.')
    st.dataframe(data,hide_index=True,width='stretch')
    st.download_button('Download table',data.to_csv(index=False),stem+'.csv',mime='text/csv')
