"""Plotly figures for RQ1 (demand over time) and RQ3 (speed and duration).

The functions read the small summary tables made by notebooks 07 and 08
(report/tables/07_*.csv and 08_*.csv), not the millions of trip rows.
Every function returns a Plotly Figure, so the same charts can be used in
the notebooks, in the report and in the Streamlit dashboard.

Course: Introduction to Data Analysis and Visualization, ETF Sarajevo.
Data source: NYC TLC Yellow Taxi Trip Records, May and June 2025.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
DAY_COLORS = {'Weekday': '#006E70', 'Weekend': '#AD4A18'}
PERIOD_COLORS = {'Night': '#006E70', 'Midday': '#AD4A18'}
TEXT = '#102B37'
GRID = '#E5EAF0'


def _table(source, columns):
    """Read a summary table (path or DataFrame) and check its columns."""
    table = source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing = [c for c in columns if c not in table.columns]
    if missing:
        raise ValueError(f'Missing columns: {missing}')
    return table


def _polish(fig, title, xaxis, yaxis, height=520):
    """Same look as the RQ4 and RQ5 figures."""
    fig.update_layout(
        title={'text': title, 'x': 0.02, 'font': {'size': 20, 'color': TEXT}},
        font={'family': 'Arial, sans-serif', 'size': 13, 'color': TEXT},
        paper_bgcolor='white', plot_bgcolor='white', height=height,
        margin={'l': 80, 'r': 40, 't': 100, 'b': 75},
        legend={'orientation': 'h', 'y': 1.10, 'x': 0.0},
    )
    fig.update_xaxes(title=xaxis, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(title=yaxis, gridcolor=GRID, zeroline=False)
    return fig


def _hour_lines(table, column, hover, title, yaxis):
    """One line for weekdays and one for weekends over the 24 pickup hours."""
    fig = go.Figure()
    for day_type in ['Weekday', 'Weekend']:
        part = table[table['day_type'] == day_type].sort_values('pickup_hour')
        fig.add_trace(go.Scatter(
            x=part['pickup_hour'], y=part[column], name=day_type,
            mode='lines+markers', line={'color': DAY_COLORS[day_type], 'width': 2.5, 'dash': 'solid' if day_type == 'Weekday' else 'dash'},
            marker={'size': 7}, hovertemplate=hover,
        ))
    _polish(fig, title, 'Pickup hour (0-23)', yaxis)
    fig.update_layout(hovermode='x unified')
    fig.update_xaxes(dtick=2, range=[-0.5, 23.5])
    fig.update_yaxes(rangemode='tozero')
    return fig


def plot_trips_by_hour(source):
    """RQ1.1: average number of trips per hour, weekdays and weekends."""
    table = _table(source, ['day_type', 'pickup_hour', 'mean_trips_per_day'])
    return _hour_lines(table, 'mean_trips_per_day', '%{y:,.0f} trips',
                       'RQ1.1 | Average trips per hour, weekdays and weekends',
                       'Average trips per day in that hour')


def plot_weekday_hour_heatmap(source):
    """RQ1.2: average number of trips for every weekday and hour."""
    table = _table(source, ['weekday', 'pickup_hour', 'mean_trips_per_day'])
    grid = table.pivot(index='weekday', columns='pickup_hour',
                       values='mean_trips_per_day').reindex(WEEKDAYS)
    fig = go.Figure(go.Heatmap(
        x=grid.columns, y=grid.index, z=grid.values, xgap=1, ygap=1,
        colorscale=[[0, '#ECF4F4'], [0.5, '#8EC5C3'], [1, '#005456']],
        colorbar={'title': 'Trips per hour'},
        hovertemplate='%{y}, %{x}:00<br>%{z:,.0f} trips on average<extra></extra>',
    ))
    _polish(fig, 'RQ1.2 | Average trips by day of the week and hour', 'Pickup hour (0-23)', '')
    fig.update_xaxes(dtick=2, showgrid=False)
    fig.update_yaxes(autorange='reversed', showgrid=False)
    return fig


def plot_daily_trips(source):
    """RQ1.3: trips per day, with the two federal holidays marked."""
    table = _table(source, ['date', 'day_type', 'weekday', 'holiday', 'trips'])
    table['holiday'] = table['holiday'].fillna('')
    fig = go.Figure()
    for day_type in ['Weekday', 'Weekend']:
        part = table[table['day_type'] == day_type]
        fig.add_trace(go.Bar(
            x=part['date'], y=part['trips'], name=day_type, customdata=part['weekday'],
            marker_color=DAY_COLORS[day_type],
            hovertemplate='%{customdata} %{x|%d %b}<br>%{y:,} trips<extra></extra>',
        ))
    label_y = table['trips'].max() * 1.07
    for row in table[table['holiday'] != ''].itertuples():
        fig.add_shape(type='line', x0=row.date, x1=row.date, y0=row.trips, y1=label_y,
                      line={'color': TEXT, 'width': 1})
        fig.add_annotation(x=row.date, y=label_y, text=row.holiday, showarrow=False, yshift=10)
    _polish(fig, 'RQ1.3 | Trips per day in May and June 2025', 'Pickup date', 'Trips per day')
    fig.update_xaxes(type='date', tickformat='%d %b', showgrid=False)
    fig.update_layout(bargap=0.2)
    return fig


def plot_speed_by_hour(source):
    """RQ3.1: median trip speed per hour, weekdays and weekends."""
    table = _table(source, ['day_type', 'pickup_hour', 'median_speed_mph'])
    return _hour_lines(table, 'median_speed_mph', '%{y:.1f} mph',
                       'RQ3.1 | Median trip speed by pickup hour', 'Median speed (mph)')


def plot_duration_by_hour(source):
    """RQ3.2: median duration of trips of 2 to 3 miles per hour."""
    table = _table(source, ['day_type', 'pickup_hour', 'median_duration_min'])
    return _hour_lines(table, 'median_duration_min', '%{y:.1f} min',
                       'RQ3.2 | Median duration by pickup hour, 2 to under 3 miles',
                       'Median duration (minutes)')


def plot_zone_speeds(source, zones=15):
    """RQ3.3: weekday night and midday speed in the busiest pickup zones."""
    table = _table(source, ['zone', 'trips', 'night_speed_mph', 'midday_speed_mph'])
    table = table.nlargest(zones, 'trips').sort_values('midday_speed_mph', ascending=False)
    fig = go.Figure()
    for row in table.itertuples():
        fig.add_shape(type='line', x0=row.midday_speed_mph, x1=row.night_speed_mph,
                      y0=row.zone, y1=row.zone, layer='below',
                      line={'color': '#C5CEDA', 'width': 2})
    for period, column in [('Midday', 'midday_speed_mph'), ('Night', 'night_speed_mph')]:
        hours = '11:00-17:59' if period == 'Midday' else '00:00-05:59'
        fig.add_trace(go.Scatter(
            x=table[column], y=table['zone'], mode='markers', name=f'{period} ({hours})',
            marker={'size': 12, 'color': PERIOD_COLORS[period]},
            hovertemplate='%{y}<br>' + period + ': %{x:.1f} mph<extra></extra>',
        ))
    _polish(fig, f'RQ3.3 | Weekday speed in the {zones} busiest pickup zones',
            'Median speed (mph)', '', height=620)
    fig.update_xaxes(rangemode='tozero')
    fig.update_yaxes(automargin=True)
    return fig


def plot_trips_vs_speed(source):
    """RQ3.4: every hour of the two months, number of trips against speed."""
    table = _table(source, ['date', 'pickup_hour', 'day_type', 'trips', 'median_speed_mph'])
    fig = go.Figure()
    for day_type in ['Weekday', 'Weekend']:
        part = table[table['day_type'] == day_type]
        fig.add_trace(go.Scatter(
            x=part['trips'], y=part['median_speed_mph'], mode='markers', name=day_type,
            customdata=part[['date', 'pickup_hour']],
            marker={'size': 6, 'opacity': 0.5, 'color': DAY_COLORS[day_type]},
            hovertemplate='%{customdata[0]}, %{customdata[1]}:00<br>%{x:,} trips'
                          '<br>%{y:.1f} mph<extra></extra>',
        ))
    _polish(fig, 'RQ3.4 | Trips in an hour and median speed in that hour',
            'Trips in the hour', 'Median speed (mph)')
    fig.update_yaxes(rangemode='tozero')
    return fig
