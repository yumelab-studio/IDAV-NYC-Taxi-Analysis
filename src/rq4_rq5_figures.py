"""Reusable Plotly figures for the NYC Taxi RQ4 and RQ5 analysis.

These functions consume the compact full-dataset aggregation tables produced
by notebooks 04 and 05. They never downsample the original trip records and
never alter the published dataset. Every function returns a Plotly Figure,
ready for Streamlit or Dash integration.

Course: Introduction to Data Analysis and Visualization, ETF Sarajevo.
Data source: NYC TLC Yellow Taxi Trip Records, May and June 2025.
"""
from __future__ import annotations

from pathlib import Path
from typing import Union

import numpy as np
import pandas as pd
import plotly.graph_objects as go

Table = Union[pd.DataFrame, str, Path]

RQ4_DISTANCE_BINS = [
    '0-0.5', '0.5-1', '1-2', '2-3', '3-5', '5-8', '8-12', '12-20', '20-40', '40+'
]
RQ5_DISTANCE_BINS = ['0.5-1', '1-2', '2-3', '3-5', '5-8', '8-12', '12-20', '20-40', '40+']
PAYMENT_COLORS = {'Credit card': '#006E70', 'Cash': '#AD4A18'}
MONTH_COLORS = {'2025-05': '#006E70', '2025-06': '#AD4A18'}
FLAGS = [
    ('flag_negative_fare', 'Negative metered fare'),
    ('flag_zero_distance', 'Zero recorded distance'),
    ('flag_negative_total', 'Negative total amount'),
    ('iqr_outlier_1_5', 'Fare/mi: 1.5 x IQR'),
    ('flag_speed_over_80mph', 'Speed > 80 mph'),
    ('flag_duration_over_6h', 'Duration > 6 hours'),
    ('flag_distance_over_150mi', 'Distance > 150 miles'),
    ('flag_card_tip_over_100pct', 'Recorded card tip > 100%'),
]


def _table(source: Table, columns: set[str]) -> pd.DataFrame:
    """Load a summary CSV or DataFrame and verify all required columns."""
    frame = source.copy(deep=True) if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing = sorted(columns.difference(frame.columns))
    if missing:
        raise ValueError(f'Missing columns in aggregated RQ4/RQ5 table: {missing}')
    return frame


def _polish(fig: go.Figure, title: str, xaxis: str, yaxis: str, *, height: int = 540) -> go.Figure:
    fig.update_layout(
        title={'text': title, 'x': 0.02, 'font': {'size': 20, 'color': '#102B37'}},
        font={'family': 'Arial, sans-serif', 'size': 13, 'color': '#102B37'},
        paper_bgcolor='white', plot_bgcolor='white',
        hovermode='closest', height=height,
        margin={'l': 90, 'r': 40, 't': 100, 'b': 95},
        legend={'orientation': 'h', 'y': 1.10, 'x': 0.0},
    )
    fig.update_xaxes(title=xaxis, gridcolor='#E5EAF0', zeroline=False)
    fig.update_yaxes(title=yaxis, gridcolor='#E5EAF0', zeroline=False)
    return fig


def _distance_lines(source: Table, field: str, title: str, yaxis: str,
                    min_n: int = 100) -> go.Figure:
    required = {'payment_type','distance_bin_miles','n',f'median_{field}',f'q25_{field}',f'q75_{field}'}
    frame = _table(source, required)
    fig = go.Figure()
    display_bins = {'40+': '>40'}
    if field == 'metered_usd_per_mile':
        display_bins['0-0.5'] = '0.5 only'
    labels = [display_bins.get(key, key) for key in RQ4_DISTANCE_BINS]
    for payment in ('Credit card', 'Cash'):
        group = frame.loc[
            frame['payment_type'].eq(payment) &
            frame['distance_bin_miles'].isin(RQ4_DISTANCE_BINS) &
            frame['n'].ge(min_n)
        ].copy()
        order = {name: i for i, name in enumerate(RQ4_DISTANCE_BINS)}
        group['order'] = group['distance_bin_miles'].map(order)
        group.sort_values('order', inplace=True)
        if group.empty:
            continue
        fig.add_trace(go.Scatter(
            x=group['distance_bin_miles'].replace(display_bins), y=group[f'median_{field}'],
            customdata=group[[f'q25_{field}', f'q75_{field}', 'n']].to_numpy(),
            mode='lines+markers', name=payment,
            line={'color': PAYMENT_COLORS[payment], 'width': 3, 'dash': 'solid' if payment == 'Credit card' else 'dash'},
            marker={'size': 8},
            hovertemplate=(
                '%{fullData.name}<br>Distance: %{x} mi<br>Median: $%{y:.2f}'
                '<br>Q1-Q3: $%{customdata[0]:.2f} - $%{customdata[1]:.2f}'
                '<br>n=%{customdata[2]:,}<extra></extra>'
            ),
        ))
    _polish(fig, title, 'Recorded trip distance (miles, binned)', yaxis)
    fig.update_xaxes(type='category', categoryorder='array', categoryarray=labels)
    fig.update_layout(hovermode='x unified')
    return fig


def plot_median_metered_fare(source: Table, min_n: int = 100) -> go.Figure:
    """RQ4.1: median positive metered fare by distance, card vs cash."""
    return _distance_lines(source, 'metered_fare_usd',
        'RQ4.1 | Median metered fare by distance and payment type',
        'Median metered fare (USD)', min_n)


def plot_metered_fare_per_mile(source: Table, min_n: int = 100) -> go.Figure:
    """RQ4.2: median positive USD/mile by distance, card vs cash."""
    return _distance_lines(source, 'metered_usd_per_mile',
        'RQ4.2 | Metered fare per mile by distance and payment type',
        'Median metered fare per mile (USD/mi)', min_n)


def plot_recorded_card_tips_heatmap(source: Table, min_cell_n: int = 100) -> go.Figure:
    """RQ4.3: share with recorded positive CARD tip, not cash tipping behavior."""
    frame = _table(source, {'distance_bin_miles','pickup_hour','eligible_card_trips','positive_card_tip_share_pct'})
    z = np.full((len(RQ4_DISTANCE_BINS), 24), np.nan)
    n = np.zeros((len(RQ4_DISTANCE_BINS), 24), dtype=int)
    for r in frame.itertuples(index=False):
        b, h = str(r.distance_bin_miles), int(r.pickup_hour)
        if b in RQ4_DISTANCE_BINS and 0 <= h < 24:
            i = RQ4_DISTANCE_BINS.index(b)
            count = int(r.eligible_card_trips)
            n[i, h] = count
            if count >= min_cell_n:
                z[i, h] = float(r.positive_card_tip_share_pct)
    fig = go.Figure(go.Heatmap(
        x=list(range(24)), y=[*RQ4_DISTANCE_BINS[:-1], '>40'], z=z, customdata=n,
        zmin=60, zmax=100, xgap=1, ygap=1,
        colorscale=[[0,'#ECF4F4'],[0.5,'#8EC5C3'],[1,'#005456']],
        colorbar={'title':'Positive tips (%)'}, hoverongaps=False,
        hovertemplate=(
            'Distance: %{y} mi<br>Pickup hour: %{x}:00<br>'
            'Positive recorded tip: %{z:.1f}%<br>'
            'Eligible card trips: %{customdata:,}<extra></extra>'
        ),
    ))
    _polish(fig, 'RQ4.3 | Recorded positive card tips by hour and distance',
            'Pickup hour (0-23)', 'Trip distance (miles)', height=540)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(dtick=2, showgrid=False)
    fig.update_yaxes(type='category', autorange='reversed', showgrid=False)
    return fig


def plot_review_flags_by_month(source: Table) -> go.Figure:
    """RQ5.1: flags per month as percentage of retained trips, not exclusions."""
    frame = _table(source, {'month','flag','flagged_rows','flagged_pct_candidate'})
    fig = go.Figure()
    for month in ('2025-05','2025-06'):
        series = frame.loc[frame['month'].eq(month)].set_index('flag')
        not_found = [k for k,_ in FLAGS if k not in series.index]
        if not_found:
            raise ValueError(f'RQ5 flag table missing {month}: {not_found}')
        fig.add_trace(go.Bar(
            name='May 2025' if month=='2025-05' else 'June 2025',
            y=[label for _,label in FLAGS],
            x=[float(series.loc[k,'flagged_pct_candidate']) for k,_ in FLAGS],
            customdata=[int(series.loc[k,'flagged_rows']) for k,_ in FLAGS],
            orientation='h', marker_color=MONTH_COLORS[month],
            hovertemplate='%{y}<br>%{x:.3f}% of retained trips<br>%{customdata:,} trips<extra>%{fullData.name}</extra>',
        ))
    _polish(fig, 'RQ5.1 | Retained trip quality flags by month',
            'Share of retained trips (%)', '', height=620)
    fig.update_layout(barmode='group', margin={'l':220,'r':35,'t':100,'b':105},
                      annotations=[dict(
                          x=0,y=-0.17,xref='paper',yref='paper',showarrow=False,
                          text='Flags may overlap and are not structural exclusions.',
                          xanchor='left',font={'size':11,'color':'#68768A'},
                      )])
    fig.update_yaxes(autorange='reversed')
    return fig


def plot_iqr_outliers_by_hour_distance(source: Table, min_cell_n: int = 100) -> go.Figure:
    """RQ5.2: 1.5x IQR flagged share; eligible card/cash trips only."""
    frame = _table(source, {'pickup_hour','distance_bin_miles','eligible_iqr_rows','outlier_1_5_pct'})
    z = np.full((len(RQ5_DISTANCE_BINS),24), np.nan)
    n = np.zeros((len(RQ5_DISTANCE_BINS),24), dtype=int)
    for r in frame.itertuples(index=False):
        b,h = str(r.distance_bin_miles),int(r.pickup_hour)
        if b in RQ5_DISTANCE_BINS and 0 <= h < 24:
            i=RQ5_DISTANCE_BINS.index(b)
            count=int(r.eligible_iqr_rows)
            n[i,h]=count
            if count>=min_cell_n:
                z[i,h]=float(r.outlier_1_5_pct)
    fig=go.Figure(go.Heatmap(
        x=list(range(24)),y=RQ5_DISTANCE_BINS,z=z,customdata=n,
        zmin=0, zmax=16, xgap=1, ygap=1,
        colorscale=[[0,'#ECF4F4'],[0.5,'#8EC5C3'],[1,'#005456']],colorbar={'title':'Outliers (%)'},hoverongaps=False,
        hovertemplate='Hour: %{x}:00<br>Distance: %{y} mi<br>Outliers: %{z:.2f}%<br>Eligible trips: %{customdata:,}<extra></extra>',
    ))
    _polish(fig, 'RQ5.2 | Fare-per-mile outliers by hour and distance',
            'Pickup hour (NYC local)', 'Trip distance (miles)', height=540)
    fig.update_xaxes(dtick=2, showgrid=False)
    fig.update_yaxes(type='category', autorange='reversed', showgrid=False)
    fig.update_layout(annotations=[dict(
        x=0,y=-0.19,xref='paper',yref='paper',showarrow=False,
        text=f'1.5 × IQR by payment and distance. Blank cells have fewer than {min_cell_n} records.',
        xanchor='left',font={'size':11,'color':'#68768A'},
    )])
    return fig


__all__ = [
    'plot_median_metered_fare', 'plot_metered_fare_per_mile',
    'plot_recorded_card_tips_heatmap', 'plot_review_flags_by_month',
    'plot_iqr_outliers_by_hour_distance',
]
