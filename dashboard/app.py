"""Run with python -m streamlit run dashboard/app.py."""
from pathlib import Path
import sys
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "geography"), str(ROOT / "src")]
import rq1_rq3_figures as time
import rq4_rq5_figures as money
from study import FILES, REFS, PERIOD, TABLES, load_study, day_filter
from dashboard import show_zone_activity, show_routes
from zone_analysis import summarize_zones


def table(stem):
    return pd.read_csv(TABLES / (stem + ".csv"))


def show(fig):
    st.plotly_chart(fig, theme=None, width="stretch")


def chart(stem, plot, note):
    show(plot(table(stem)))
    st.caption(note)


def overview():
    st.header("How much does the pickup hour matter?")
    st.write("Weekdays · standard rate · 2 ≤ miles < 3 · positive fare and total · motion checks passed")
    payment = st.radio("Payment", ["Credit card", "Cash"], horizontal=True)
    t = table("10_weekday_fare_duration")
    t = t[t.payment_type == (1 if payment == "Credit card" else 2)].set_index("pickup_hour")
    for column, hour in zip(st.columns(2), [5, 11]):
        r = t.loc[hour]
        column.metric(f"{hour:02}:00 · median duration and meter fare", f"{r.minutes:.1f} min · ${r.fare_usd:.2f}")
        column.caption(f"{int(r.records):,} records · median distance {r.miles:.2f} miles")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.1)
    for row, key, label, color in [(1, "minutes", "Median minutes", "#006E70"),
                                   (2, "fare_usd", "Median fare (USD)", "#AD4A18")]:
        fig.add_trace(go.Scatter(x=t.index, y=t[key], mode="lines+markers", name=label,
            line=dict(color=color, width=3), customdata=t[["records", "miles"]],
            hovertemplate="%{x}:00 · %{y:.2f}<br>%{customdata[0]:,.0f} records · %{customdata[1]:.2f} mi<extra>%{fullData.name}</extra>"), row=row, col=1)
        fig.update_yaxes(title_text=label, rangemode="tozero", row=row, col=1)
    fig.update_xaxes(dtick=2, range=[-0.25, 23.25])
    fig.update_xaxes(title_text="Pickup hour in New York", row=2, col=1)
    fig.update_layout(height=390, showlegend=False, template="plotly_white", margin=dict(t=15,b=45))
    show(fig)
    st.caption("Both panels use the same eligible records. Routes and passengers may differ by hour. These comparisons cannot isolate a causal effect of traffic.")


@st.cache_resource(show_spinner="Counting pickup and drop-off pairs…")
def study_data(versions):
    return load_study()


def geography():
    st.header("Where do trips begin and end?")
    with st.expander("Why the leading pickup zone changes"):
        st.image(str(ROOT / "images/10_zone_sensitivity.png"), width="stretch")
    st.caption("Full-period comparison. The map below retains all in-period records. No duplicate screen is applied to the map.")
    st.caption("Full period · directed pairs between different mapped zones")
    st.dataframe(table("09_routes")[["pickup_zone", "dropoff_zone", "trips"]].head(5), hide_index=True)
    with st.expander("Airport flows · full period"):
        st.dataframe(table("09_airports"), hide_index=True)
    if not all(p.is_file() for p in FILES + REFS):
        st.info("For the map and filters, use the shared data/v1 folder or run python src/rebuild_local.py from the repository root.")
        return
    names, features, activity = study_data(tuple(p.stat().st_mtime_ns for p in FILES + REFS))
    st.subheader("Explore by pickup time")
    dates = st.date_input("Pickup dates", PERIOD, min_value=PERIOD[0], max_value=PERIOD[1])
    if len(dates) != 2:
        st.info("Select the end date.")
        return
    hours = st.slider("Hours, inclusive", 0, 23, (0, 23))
    group = st.radio("Days", ["All days", "Weekday", "Weekend"], horizontal=True)
    selected = day_filter(activity, group)
    st.caption("Time filters apply to the map and routes below. Both endpoints use pickup time.")
    boroughs = ["All areas", *sorted(names.Borough.unique())]
    endpoint = st.radio("Map endpoint", ["Pickup", "Drop-off"], horizontal=True)
    area = st.selectbox("Map area", boroughs)
    summary = summarize_zones(selected, names, endpoint, dates, hours, None if area == "All areas" else area)
    show_zone_activity(summary, features, endpoint)
    show_routes(selected, names, dates, hours, boroughs)


st.set_page_config(page_title="NYC Yellow Taxi | May–June 2025", page_icon="🚕", layout="wide")
st.markdown("""<style>
.block-container {padding-top:3.3rem; max-width:1220px}
[data-testid="stMetric"] {border-top:4px solid #FFCA32; padding-top:.35rem}
[data-testid="stSidebar"] h1 {letter-spacing:-.04em; font-size:1.85rem}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#c4dada}
h2 {letter-spacing:-.035em}
</style>""", unsafe_allow_html=True)
st.sidebar.markdown('<div style="background:#ffca32;color:#102b37;display:inline-block;font-weight:800;padding:5px 12px;letter-spacing:2px">NYC &nbsp; / &nbsp; 06</div>', unsafe_allow_html=True)
st.sidebar.title("Yellow Taxi")
st.sidebar.caption("MAY – JUNE 2025   /   61 DAYS")
view = st.sidebar.radio("Explore", ["Overview", "RQ1 · Demand", "RQ2 · Zones and routes",
                        "RQ3 · Speed", "RQ4 · Fares and tips", "RQ5 · Quality"])
st.sidebar.markdown("**8,914,805** source records  \n**8,781,950** retained  \n**8,781,929** within pickup dates")
st.sidebar.caption("NYC TLC Yellow Taxi. RQ4–5 use both source files. Other views restrict pickup dates.")
st.markdown('<div style="font-weight:700;letter-spacing:2px;font-size:.79rem;color:#006E70;border-bottom:1px solid #bdd1d0;padding-bottom:9px">URBAN MOBILITY &nbsp; / &nbsp; NEW YORK CITY &nbsp; + &nbsp; MAY – JUNE 2025</div>', unsafe_allow_html=True)
if view == "Overview":
    overview()
elif view.startswith("RQ1"):
    st.header("Demand peaks at 18:00 on both day types")
    chart("07_trips_by_hour_daytype", time.plot_trips_by_hour, "43 weekdays and 18 weekend days. Each series is averaged per day.")
    chart("07_trips_by_weekday_hour", time.plot_weekday_hour_heatmap, "Recorded pickups measure served demand only.")
    chart("07_daily_trips", time.plot_daily_trips, "Daily totals · holidays marked for context.")
elif view.startswith("RQ2"):
    geography()
elif view.startswith("RQ3"):
    st.header("Speed and duration across the city")
    chart("08_speed_duration_by_hour", time.plot_speed_by_hour, "8,504,206 motion-eligible records. Speed includes waiting.")
    chart("08_duration_2_to_3_miles_by_hour", time.plot_duration_by_hour, "2 ≤ distance < 3 miles, all eligible rates.")
    chart("08_zone_speed_by_period", time.plot_zone_speeds, "15 busiest of 67 zones with at least 1,000 observations in each period.")
    chart("08_hourly_trips_and_speed", time.plot_trips_vs_speed, "Motion-eligible counts. Pearson r = −0.858 overall and −0.474 after subtracting weekday × hour means from both variables.")
elif view.startswith("RQ4"):
    st.header("Metered fares and recorded tips")
    st.caption("Distance bins include the upper endpoint. The final category exceeds 40 miles.")
    chart("04_median_fares_by_distance", money.plot_median_metered_fare, "Positive fares and totals, positive distance. Meter fare excludes extras.")
    chart("04_median_fare_per_mile_by_distance", money.plot_metered_fare_per_mile, "Motion eligible, at least 0.5 miles. The first point contains only trips of exactly 0.5 miles.")
    chart("04_recorded_card_tip_by_distance_and_hour", money.plot_recorded_card_tips_heatmap, "Cash tips are unobserved. Positive-tip share differs from tip size.")
else:
    st.header("Which records deserve a closer look?")
    st.write("132,855 structural exclusions (1.49% of input). Among retained records, 1,133,742 have one or more review flags.")
    chart("05_review_flags_by_month", money.plot_review_flags_by_month, "Denominator here is all retained records in each source month.")
    chart("05_rq5_hour_distance_patterns", money.plot_iqr_outliers_by_hour_distance, "307,723 of 5,762,953 classified records (5.34%). Lower endpoints included. 447 records lack a sufficiently large reference group.")
