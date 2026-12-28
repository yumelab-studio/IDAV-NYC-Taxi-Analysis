"""Run with python -m streamlit run dashboard/app.py."""
from pathlib import Path
import sys
import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "geography"), str(ROOT / "src")]
import rq1_rq3_figures as time
import rq4_rq5_figures as money
from study import FILES, REFS, PERIOD, TABLES, load_study
from dashboard import show_places, show_routes, show_data
from geography.night_theme import night_chart
from explorer import explore
from zone_analysis import filter_by_pickup_time, summarize_zones


def table(stem):
    return pd.read_csv(TABLES / (stem + ".csv"))


def show(fig):
    night_chart(fig, theme=None, width="stretch")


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


@st.cache_resource(show_spinner="Reading eligible standard-rate trips…", max_entries=1)
def rides(versions):
    from matched_routes import load_rides
    return load_rides()


def compare():
    from matched_routes import select
    st.header("Compare two pickup hours")
    st.caption("Standard rate · positive fare and total · motion checks passed · local pickup time")
    available = all(p.is_file() for p in FILES)
    a,b,c = st.columns([2,1,1])
    payment = a.radio("Payment", ["Credit card","Cash"], horizontal=True, key="compare_payment")
    left = b.selectbox("Hour A", range(24), index=5, format_func=lambda x:f"{x:02}:00")
    right = c.selectbox("Hour B", range(24), index=11, format_func=lambda x:f"{x:02}:00")
    code = 1 if payment == "Credit card" else 2
    if left == right:
        st.info("Pick two different hours to compare.")
        return
    if available:
        zones = table("09_zones").set_index("zone_id").Zone.to_dict()
        labels = {None:"All zones", **{int(k):f"{v} · {k}" for k,v in sorted(zones.items(), key=lambda x:x[1])}}
        a,b = st.columns(2)
        day = a.selectbox("Day type", ["Weekday","Weekend","All days"])
        lo,hi = b.slider("Miles · upper limit excluded",0.0,150.25,(2.0,3.0),.25)
        a,b = st.columns(2)
        pu = a.selectbox("Pickup zone", list(labels), format_func=labels.get)
        do = b.selectbox("Drop-off zone", list(labels), format_func=labels.get)
        data = select(rides(tuple(p.stat().st_mtime_ns for p in FILES)),day,code,lo,hi,pu,do)
        t = data.groupby("hour").agg(records=("fare","size"), miles=("miles","median"),
                                     minutes=("minutes","median"),fare_usd=("fare","median"))
        t.index.name = "pickup_hour"
    else:
        st.info("Preview · weekdays, all zones, 2 ≤ miles < 3. Full filters become available after data setup.")
        t = table("10_weekday_fare_duration")
        t = t[t.payment_type == code].set_index("pickup_hour")
    if t.empty:
        st.warning("No eligible trips. Widen the distance range or clear a zone.")
        return
    for panel,hour in zip(st.columns(2), (left,right)):
        if hour not in t.index:
            panel.info(f"{hour:02}:00 · no eligible records")
            continue
        x = t.loc[hour]
        panel.metric(f"{hour:02}:00 · median time and fare", f"{x.minutes:.2f} min · ${x.fare_usd:.2f}")
        panel.caption(f"{int(x.records):,} records · median {x.miles:.2f} mi")
    if left in t.index and right in t.index:
        diff = t.loc[right]-t.loc[left]
        st.markdown(f"**B − A**  ·  {diff.minutes:+.2f} min  ·  {diff.fare_usd:+.2f} USD  ·  {diff.miles:+.2f} mi")
        if min(t.loc[left,"records"],t.loc[right,"records"])<10:
            st.warning("Fewer than ten records in at least one hour. Treat these medians as exploratory.")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.12)
    series = t.reindex(range(24))
    for row,field,title,color in [(1,"minutes","Minutes","#006E70"),(2,"fare_usd","Fare (USD)","#AD4A18")]:
        fig.add_trace(go.Scatter(x=series.index,y=series[field],name=title,mode="lines+markers",
            line=dict(color=color,width=3),customdata=series.records,
            hovertemplate="%{x}:00 · %{y:.2f} · n=%{customdata:,.0f}<extra></extra>"), row=row,col=1)
        fig.update_yaxes(title_text=title,rangemode="tozero",row=row,col=1)
    for hour in (left,right):
        fig.add_vline(x=hour,line_color="#C69717",line_dash="dot")
    fig.update_layout(height=380,margin=dict(t=12,b=30),showlegend=False,template="plotly_white")
    fig.update_xaxes(dtick=2)
    fig.update_xaxes(title_text="Pickup hour · New York",row=2,col=1)
    show(fig)
    st.caption("Each point is a group median. Gaps indicate empty hours. Zone pairs can contain several street routes.")
    st.download_button("Download hourly comparison", t.round(5).to_csv(), "hourly_comparison.csv")


def matched():
    st.header("Does the fare gap survive route matching?")
    st.write("Weekday card trips · standard rate · 2 ≤ miles < 3 · 11:00 minus 05:00")
    p = table("11_matched_routes")
    st.caption("One dot per directed zone pair and quarter-mile band with at least five records in each hour. Each group has equal weight.")
    name = st.selectbox("Origin", ["All origins", *sorted(p.from_zone.unique())])
    if name != "All origins":
        p = p[p.from_zone == name]
    a,b,c = st.columns(3)
    a.metric("Shared groups", len(p))
    b.metric("Median time gap", f"{p.minutes_change.median():+.2f} min")
    c.metric("Median fare gap", f"{p.fare_change.median():+.2f} USD")
    fig = go.Figure(go.Scatter(x=p.minutes_change,y=p.fare_change,mode="markers",
        marker=dict(size=11,color="#006E70",opacity=.8,line=dict(width=1,color="white")),
        customdata=p[["from_zone","to_zone","lower_miles","n_05","n_11"]],
        hovertemplate="%{customdata[0]} → %{customdata[1]}<br>Band starts at %{customdata[2]} mi<br>n 05 / 11 · %{customdata[3]} / %{customdata[4]}<br>%{x:.2f} min · %{y:.2f} USD<extra></extra>"))
    fig.update_layout(template="plotly_white",height=380,margin=dict(t=10,b=40),
                      xaxis_title="Change in median duration (min)",yaxis_title="Change in median fare (USD)")
    fig.update_xaxes(rangemode="tozero")
    fig.update_yaxes(rangemode="tozero")
    show(fig)
    st.caption("The full comparison retains 619 of 2,147 early and 1,752 of 26,624 later trips. The selected routes are a small subset. Street paths and passengers can differ.")
    st.download_button("Download selected groups",p.to_csv(index=False),"matched_groups.csv")
    with st.expander("Sensitivity to distance width and minimum count · all origins"):
        st.dataframe(table("11_matching_checks"),hide_index=True)


def hour_lens():
    day, slot = st.columns(2)
    group = day.radio("Day type", ["Weekday","Weekend"], horizontal=True)
    hour = slot.slider("Pickup hour",0,23,18)
    def point(source):
        df = table(source)
        return df[(df.day_type==group)&(df.pickup_hour==hour)].iloc[0]
    demand = point("07_trips_by_hour_daytype")
    motion = point("08_speed_duration_by_hour")
    a,b,c = st.columns(3)
    a.metric("Mean pickups per day", f"{demand.mean_trips_per_day:,.0f}")
    b.metric("Median speed",f"{motion.median_speed_mph:.2f} mph")
    c.metric("Median travel time",f"{motion.median_duration_min:.2f} min")
    st.caption(f"{group} at {hour:02}:00 · {int(demand.days)} days · {int(demand.total_trips):,} pickups · {int(motion.trips):,} pass motion checks. Charts below show the full period.")


def tip_lens():
    data = table("04_recorded_card_tip_by_distance_and_hour")
    a,b = st.columns(2)
    band = a.selectbox("Card trip miles · upper edge included",data.distance_bin_miles.unique(), index=5)
    hour = b.slider("Card pickup hour",0,23,6)
    r = data[(data.distance_bin_miles==band)&(data.pickup_hour==hour)].iloc[0]
    if r.eligible_card_trips < 100:
        st.info("Under 100 eligible card records. This cell is masked in the heatmap.")
    else:
        st.metric("Positive card tip share", f"{r.positive_card_tip_share_pct:.2f}%")
        st.caption(f"{int(r.recorded_positive_card_tips):,} of {int(r.eligible_card_trips):,} eligible payments. Charts below show all hours.")


def screen():
    st.subheader("Test a fare per mile")
    d = table("05_iqr_thresholds_by_payment_distance")
    a,b,c = st.columns(3)
    payment = a.selectbox("Method",["Credit card","Cash"])
    band = b.selectbox("Miles · lower edge included",d.distance_bin_miles.unique(),index=2)
    amount = c.number_input("USD per mile",min_value=0.,value=10.,step=.25)
    row = d[(d.payment_method==payment)&(d.distance_bin_miles==band)].iloc[0]
    if not row.classified_with_iqr:
        st.info("Only 447 records. At least 1,000 are needed to estimate limits.")
        return
    factor = st.radio("IQR multiplier",["1.5","3.0"],horizontal=True).replace(".","_")
    lo,hi = row["lower_"+factor],row["upper_"+factor]
    result = "Flag for review" if amount<lo or amount>hi else "Within limits"
    st.write(f"**{result}** · {lo:.4f} to {hi:.4f} USD/mi · {int(row.n_reference):,} reference trips")
    st.caption("The screen uses the saved thresholds. A flag alone does not establish an error.")


@st.cache_resource(show_spinner="Counting pickup and drop-off pairs…")
def study_data(versions):
    return load_study()


def geography():
    st.header("Where do trips begin and end?")
    rule = st.selectbox("Full-period ranking · counting rule", ["All records","One per key","Remove negative side of offset pairs"])
    key = {"All records":"pickups","One per key":"one_per_key","Remove negative side of offset pairs":"exclude_negative_in_offset_pairs"}[rule]
    ranking = table("10_pickup_sensitivity").nlargest(2,key)
    st.metric("Leading pickup zone · full period",ranking.Zone.iloc[0],f"{ranking[key].iloc[0]-ranking[key].iloc[1]:,} ahead")
    st.caption("Ranking only · compare the ten original leaders. Filters below operate on all records.")
    with st.expander("Why the leading pickup zone changes"):
        st.write("A positive and a negative fare can offset each other. Removing the negative side tests the ranking without claiming that the remaining records are unique rides.")
        st.image(str(ROOT / "images/10_zone_sensitivity.png"), width="stretch")
        st.dataframe(table("10_pickup_sensitivity"), hide_index=True)
    st.caption("Full-period comparison. The map below retains all in-period records. No duplicate screen is applied to the map.")
    st.caption("Full period · directed pairs between different mapped zones")
    st.dataframe(table("09_routes")[["pickup_zone", "dropoff_zone", "trips"]].head(5), hide_index=True)
    with st.expander("Airport flows · full period"):
        st.dataframe(table("09_airports"), hide_index=True)
    if not all(p.is_file() for p in FILES + REFS):
        st.info("See the data status in the sidebar." if os.environ.get("IDAV_BROWSER") else "For the map and filters, use the shared data/v1 folder or run python src/rebuild_local.py from the repository root.")
        for path in sorted((ROOT / "report/figures").glob("09_rq2_figure_*.png")):
            st.image(str(path), width="stretch")
        return
    names, features, activity = study_data(tuple(p.stat().st_mtime_ns for p in FILES + REFS))
    st.subheader("Explore by pickup time", anchor="explorer")
    dates = st.date_input("Pickup dates", PERIOD, min_value=PERIOD[0], max_value=PERIOD[1])
    if len(dates) != 2:
        st.info("Select the end date.")
        return
    hours = st.slider("Hours, inclusive", 0, 23, (0, 23))
    group = st.radio("Days", ["All days", "Weekday", "Weekend"], horizontal=True)
    st.caption("Time filters apply to the map and routes below. Both endpoints use pickup time.")
    boroughs = ["All areas", *sorted(names.Borough.unique())]
    endpoint = st.radio("Map endpoint", ["Pickup", "Drop-off"], horizontal=True)
    area = st.selectbox("Map area", boroughs)
    area = None if area == "All areas" else area
    summary = summarize_zones(activity, names, endpoint, dates, hours, area, group)
    show_places(summary, features, endpoint, area)
    routes = show_routes(activity, names, features, dates, hours, group, endpoint, area)
    window = filter_by_pickup_time(activity.route_counts, dates, hours, group)
    show_data(activity, names, summary, routes, dates, hours, group, endpoint, int(window.trips.sum()), FILES)


st.set_page_config(page_title="NYC Yellow Taxi | May–June 2025", page_icon="🚕", layout="wide")
st.markdown("""<style>
.block-container {padding-top:3.3rem; max-width:1220px}
[data-testid="stMetric"] {background:#142D4B; border-top:3px solid #FFCA32; border-radius:10px; padding:.65rem .9rem}
[data-testid="stSidebar"] h1 {letter-spacing:-.04em; font-size:1.85rem}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#BDD3ED}
[data-testid="stPlotlyChart"] {border-radius:12px; overflow:hidden}
[data-testid="stCaptionContainer"] p {color:#BBD0E9}
[data-testid="stSidebar"] h1 {color:#FFCA32}
h2 {letter-spacing:-.035em}
</style>""", unsafe_allow_html=True)
st.sidebar.markdown('<div style="background:#ffca32;color:#102b37;display:inline-block;font-weight:800;padding:5px 12px;letter-spacing:2px">NYC &nbsp; / &nbsp; 06</div>', unsafe_allow_html=True)
st.sidebar.title("Yellow Taxi")
st.sidebar.caption("MAY – JUNE 2025   /   61 DAYS")

def browser_status():
    """Refresh the page once when the atomic data release becomes available."""
    ready = all(p.is_file() for p in FILES + REFS)
    if ready:
        st.sidebar.success("Live map and filters ready")
    elif (ROOT / "data/v1").exists():
        st.sidebar.warning("Incomplete v1 folder. Use a fresh codespace for the full map.")
    else:
        @st.fragment(run_every=5)
        def check_release():
            if all(p.is_file() for p in FILES + REFS):
                st.rerun()
            state = Path("/tmp/idav-status")
            if state.exists() and state.read_text().strip() == "failed":
                st.warning("Data setup failed. Summaries remain available. Check /tmp/idav-data.log and restart the codespace to retry.")
            else:
                st.info("Preparing the map and trip filters. Explore the charts now. This page refreshes when ready.")
        with st.sidebar:
            check_release()


if os.environ.get("IDAV_BROWSER") == "1":
    browser_status()
view = st.sidebar.radio("Explore", ["Overview", "Compare hours", "Matched routes", "RQ1 · Demand", "RQ2 · Zones and routes",
                        "RQ3 · Speed", "RQ4 · Fares and tips", "RQ5 · Quality", "Evidence"])
st.sidebar.markdown("**8,914,805** source records  \n**8,781,950** retained  \n**8,781,929** within pickup dates")
st.sidebar.caption("NYC TLC Yellow Taxi. RQ4–5 use both source files. Other views restrict pickup dates.")
st.markdown('<div style="font-weight:700;letter-spacing:2px;font-size:.79rem;color:#FFCA32;border-bottom:1px solid #344F70;padding-bottom:9px">URBAN MOBILITY &nbsp; / &nbsp; NEW YORK CITY &nbsp; + &nbsp; MAY – JUNE 2025</div>', unsafe_allow_html=True)
if view == "Evidence":
    explore()
elif view == "Overview":
    overview()
elif view == "Compare hours":
    compare()
elif view == "Matched routes":
    matched()
elif view.startswith("RQ1"):
    st.header("Demand peaks at 18:00 on both day types")
    hour_lens()
    chart("07_trips_by_hour_daytype", time.plot_trips_by_hour, "43 weekdays and 18 weekend days. Each series is averaged per day.")
    chart("07_trips_by_weekday_hour", time.plot_weekday_hour_heatmap, "Recorded pickups measure served demand only.")
    chart("07_daily_trips", time.plot_daily_trips, "Daily totals · holidays marked for context.")
elif view.startswith("RQ2"):
    geography()
elif view.startswith("RQ3"):
    st.header("Speed and duration across the city")
    hour_lens()
    chart("08_speed_duration_by_hour", time.plot_speed_by_hour, "8,504,206 motion-eligible records. Speed includes waiting.")
    chart("08_duration_2_to_3_miles_by_hour", time.plot_duration_by_hour, "2 ≤ distance < 3 miles, all eligible rates.")
    chart("08_zone_speed_by_period", time.plot_zone_speeds, "15 busiest of 67 zones with at least 1,000 observations in each period.")
    chart("08_hourly_trips_and_speed", time.plot_trips_vs_speed, "Motion-eligible counts. Pearson r = −0.858 overall and −0.474 after subtracting weekday × hour means from both variables.")
elif view.startswith("RQ4"):
    st.header("Metered fares and recorded tips")
    st.caption("Distance bins include the upper endpoint. The final category exceeds 40 miles.")
    tip_lens()
    chart("04_median_fares_by_distance", money.plot_median_metered_fare, "Positive fares and totals, positive distance. Meter fare excludes extras.")
    chart("04_median_fare_per_mile_by_distance", money.plot_metered_fare_per_mile, "Motion eligible, at least 0.5 miles. The first point contains only trips of exactly 0.5 miles.")
    chart("04_recorded_card_tip_by_distance_and_hour", money.plot_recorded_card_tips_heatmap, "Cash tips are unobserved. Positive-tip share differs from tip size.")
else:
    st.header("Which records deserve a closer look?")
    st.write("132,855 structural exclusions (1.49% of input). Among retained records, 1,133,742 have one or more review flags.")
    screen()
    chart("05_review_flags_by_month", money.plot_review_flags_by_month, "Denominator here is all retained records in each source month.")
    chart("05_rq5_hour_distance_patterns", money.plot_iqr_outliers_by_hour_distance, "307,723 of 5,762,953 classified records (5.34%). Lower endpoints included. 447 records lack a sufficiently large reference group.")
