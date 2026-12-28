![NYC Yellow Taxi | Time, fares and pickup patterns in New York City, May and June 2025](images/overview/banner.png)

<p align="center">
  <a href="https://idav-nyc-yellow-taxi.streamlit.app/"><img src="images/overview/launch.svg" alt="Open the public NYC Yellow Taxi GUI" width="360"></a><br>
  <strong>Open the interactive app in your browser</strong><br>
  <sub>Public Streamlit app · No sign-in or installation required</sub>
</p>

<table>
  <tr>
    <td width="150" align="center">
      <a href="report/IDAV_NYC_Yellow_Taxi.pdf"><img src="images/overview/report-cover.png" width="130" alt="Open the NYC Yellow Taxi PDF report"></a>
    </td>
    <td valign="middle">
      <a href="report/IDAV_NYC_Yellow_Taxi.pdf"><img alt="Read the 31-page report" src="images/overview/report.svg"></a>
      <h2><a href="report/IDAV_NYC_Yellow_Taxi.pdf">Project overview · PDF ↗</a></h2>
      <p><strong>Start here for the full study.</strong> The report walks through all five research questions, from data cleaning to the maps, findings and limitations.</p>
      <p><a href="report/IDAV_NYC_Yellow_Taxi.pdf"><strong>Open the 31-page report</strong></a> &nbsp; · &nbsp; <a href="#nyc-yellow-taxi">Explore the README ↓</a></p>
    </td>
  </tr>
</table>

<p align="center">
  <a href="presentation/NYC_Yellow_Taxi.pptx?raw=true"><strong>PowerPoint with speaker notes</strong></a> ·
  <a href="presentation/NYC_Yellow_Taxi.pdf">View slides</a> ·
  <a href="presentation/README.md">GUI demo guide</a> ·
  <a href="report/SUBMISSION.md">Submission guide</a>
</p>

<h1 align="center">NYC Yellow Taxi</h1>

<p align="center">
  <strong>Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data</strong><br>
  University of Sarajevo · Faculty of Electrical Engineering · DSAI<br>
  Introduction to Data Analysis and Visualization · Topic 06
</p>

<p align="center">
  <a href="#run-locally"><img alt="Python 3.12" src="images/overview/python.svg"></a>
  <a href="#dashboard"><img alt="Streamlit dashboard" src="images/overview/app.svg"></a>
  <a href="#data-and-methods"><img alt="NYC TLC data" src="images/overview/data.svg"></a>
  <a href="LICENSE"><img alt="MIT license" src="images/overview/license.svg"></a>
</p>

<p align="center">
  <a href="notebooks/09_integrated_study.ipynb">Open notebook 09</a> ·
  <a href="#dashboard">Dashboard</a> ·
  <a href="#data-and-methods">Methods</a> ·
  <a href="#run-locally">Run locally</a> ·
  <a href="#team">Team</a>
</p>

## Two fares, six hours apart

Imagine a yellow taxi ride of about 2.4 miles on a weekday. How much difference could six hours make?

[![Two illustrated receipts show group medians of 9.72 minutes and $13.50 at 05:00 versus 19.92 minutes and $18.40 at 11:00](images/overview/meter.svg)](report/tables/10_weekday_fare_duration.csv)

The 11 am group traveled a slightly shorter median distance, yet its median ride took **10.2 minutes longer** and cost **$4.90 more**. These receipts summarize two groups of records. No individual passenger or journey appears here.

We took **8,914,805 records** from the NYC Taxi and Limousine Commission (TLC) and studied how time, location and the way trips are recorded shape the answers. One of our findings even changes which zone ranks first.

<details>
<summary><b>How did we make the two groups comparable?</b></summary>

We selected weekday pickups with the standard rate, credit card payment, positive meter fare and total, and a distance of at least 2 but under 3 miles. Both outcomes use the same motion-eligible observations. The fare field excludes tips and extras.

The routes may differ. To see whether payment type alone explains the pattern, we repeated the comparison for cash. The median duration rose from **9.43 to 19.94 minutes**, and the median fare rose from **USD 12.80 to USD 18.40**.

[Read the selection code](src/robustness.py) · [Inspect both payment groups](report/tables/10_weekday_fare_duration.csv)

</details>

**Would the gap survive matching the pickup and drop-off zones?** [See the 73 comparisons](#matched-routes) · [Reproduce all nine notebooks](#reproduce-the-study)

## Explore the study

<p align="center"><a href="#demand"><img width="19%" src="images/overview/stop1.svg" alt="1. Demand"></a><a href="#zones"><img width="19%" src="images/overview/stop2.svg" alt="2. Zones"></a><a href="#speed"><img width="19%" src="images/overview/stop3.svg" alt="3. Speed"></a><a href="#fares"><img width="19%" src="images/overview/stop4.svg" alt="4. Fares"></a><a href="#quality"><img width="19%" src="images/overview/stop5.svg" alt="5. Quality"></a></p>

| Research question | Short answer | Report |
| --- | --- | ---: |
| [01 · When do people take taxis?](#demand) | Both day types peak at 18:00. Their midnight volumes differ sharply. | 4–5 |
| [02 · Which zones lead?](#zones) | JFK ranks first in pickup records. A check for possible fare reversals changes that ranking. | 6–7 |
| [03 · When does travel slow down?](#speed) | Weekday median speed bottoms out seven hours before peak pickup volume. | 8–9 |
| [04 · How do fares and tips vary?](#fares) | The median price per mile falls through 40 miles. Cash tips are unobserved. | 10–11 |
| [05 · Which records deserve review?](#quality) | 1.49% failed structural checks. A separate price screen flagged 5.34% of classified records. | 12 |

## Dashboard

[![Live Streamlit overview with the two payment choices and aligned time and fare charts](images/overview/live.jpg)](https://idav-nyc-yellow-taxi.streamlit.app/)

**[Launch in browser](https://idav-nyc-yellow-taxi.streamlit.app/)** · **[Launch on your computer](#run-locally)** · [Dashboard code](dashboard/app.py) · [Full chart gallery](images/README.md)

### Compare hours and matched routes

[![Two selectable hours, payment method, day type, distance slider and endpoint selectors](images/overview/hours.jpg)](images/overview/hours.jpg)

**Compare hours** lets you choose two hours and download the hourly medians. Without local trip files, it uses the published weekday, standard-rate cohort from 2 to under 3 miles. With v1, select day type, distance and either endpoint. A blank hour means no eligible observations. Sparse cells get a warning.

**Matched routes** asks a narrower question. The two hours stay fixed, and you can pick an origin to see which comparable groups remain. [Read the result](#matched-routes) or [open the screen preview](images/overview/routes.jpg).

**Evidence** lets you inspect the 32 source tables, compare complete weeks and review the daily tests. One check removes each of the 52 directed zone pairs in turn, including all distance bands for that pair. The median fare difference stays at **+$6.30** across all 52 runs. That stability applies to the matched sample only. [Python calculation](src/evidence.py)

### Try the analysis yourself

| In the app | Action | What to look for |
| --- | --- | --- |
| Overview | Switch from credit card to cash. | Does the 11 am fare still exceed the 5 am fare? |
| RQ1 | Set the hour to midnight and 08:00, then switch day type. | The higher line switches from weekends to weekdays. |
| RQ2 | Switch the ranking rule, then try the endpoint map. | The full-period ranking responds to the rule. Time filters apply to the map and routes. |
| RQ3 | Compare the speed and duration curves. | Shorter distances during the day can hide slower travel. |
| RQ4 | Hover over the first fare-per-mile point. | The distance floor leaves only records of exactly half a mile in that bin. |
| RQ5 | Try 10 USD per mile on card, first at 2–3 miles and then at 5–8. | Only the second group flags the fare at 1.5 IQR. |

<details>
<summary>Map challenge · Can you reproduce the weekend morning count?</summary>

In **RQ2**, select May 1 through June 30, choose **Weekend**, set the hour range to **08–09** inclusive, select **Drop-off** and leave the area at **All areas**.

The dashboard should report **129,160 mapped drop-offs** for trips that started between 08:00 and 09:59. A trip may finish later. Time filters use the pickup timestamp for both endpoints.

The map and the route list below it follow these controls. The reference tables above them stay fixed. The map requires the [v1 files](#run-locally).

</details>

---

## Demand

**RQ1 · When does taxi demand peak, and how do weekdays differ from weekends?**

### One peak, two very different mornings

[![Mean weekday and weekend pickups by hour with a common 18:00 peak](images/07_rq1_figure_01_trips_by_hour.png)](images/07_rq1_figure_01_trips_by_hour.png)

At midnight, weekends average **2.46 times** as many pickups as weekdays. By 08:00, weekdays have more than twice the weekend volume. The two curves climb to a shared peak at 18:00.

| New York pickup hour | Average weekday | Average weekend day |
| --- | ---: | ---: |
| 00:00 | 3,416 | 8,410 |
| 08:00 | 6,350 | 2,915 |
| 11:00 | 6,513 | 6,433 |
| 18:00 | 10,805 | 8,834 |

There were 43 weekdays and 18 weekend days. We divided each hourly total by the number of days of its type. A Saturday 00:15 pickup belongs to Saturday, even if the passenger thinks of it as Friday night.

The full-period daily average hides changes in direction. In the [eight complete Monday–Sunday weeks](report/tables/11_full_weeks.csv), weekdays averaged more trips in three weeks and weekends led in five. We left the two partial weeks out of this check only. This descriptive check does not make consecutive days independent.

### The busiest hour of the week

[![Average pickup counts for each day of the week and hour](images/07_rq1_figure_02_weekday_hour_heatmap.png)](images/07_rq1_figure_02_weekday_hour_heatmap.png)

**Thursday at 18:00** leads the 168 weekly slots. Across nine Thursdays, the mean was 11,991 pickups. Wednesday at 18:00 followed with 11,866. All five busiest slots fell on Tuesday, Wednesday or Thursday at 17:00 or 18:00.

### Every day in the study

[![Calendar heatmap of May and June 2025 highlighting the highest and lowest daily pickup counts](images/overview/calendar.svg)](report/tables/07_daily_trips.csv)

The busiest date was **Saturday, May 17**, with 176,566 records. Just nine days later, **Monday, May 26**, had the fewest at 97,241. That was Memorial Day. The calendar makes the timing clear, but one holiday cannot establish a holiday effect.

[![Daily pickup totals with Memorial Day and Juneteenth marked](images/07_rq1_figure_03_daily_trips.png)](images/07_rq1_figure_03_daily_trips.png)

<details>
<summary><b>Statistical check · If the curves differ so much, why is the daily gap uncertain?</b></summary>

A large weekend advantage after midnight offsets much of the weekday advantage later in the day. The average weekday had 144,708 pickups and the average weekend day had 142,194. Differences below are calculated before rounding.

| Pickup window | Weekday minus weekend | Pointwise 95% interval | Adjusted p |
| --- | ---: | ---: | ---: |
| Full day | +2,513 | −6,974 to +12,001 | 1.000 |
| 00:00–04:59 | −18,016 | −19,797 to −16,234 | <0.001 |
| 07:00–09:59 | +8,239 | +7,239 to +9,239 | <0.001 |
| 17:00–19:59 | +4,807 | +2,520 to +7,093 | 0.0010 |

Each observation is one day. The sensitivity analysis used two-sided Welch tests with Bonferroni adjustment across four demand and three motion comparisons. The full-day interval includes zero. The other three intervals stay on one side of zero.

The original pooled tests reached the same four decisions after removing Memorial Day and Juneteenth. The sample still covers only 61 days, and observations on nearby dates may be related.

[Original tests](report/tables/07_rq1_ttests.csv) · [Welch checks](report/tables/10_welch.csv)

</details>

[Notebook 07](notebooks/07_temporal_demand_analysis.ipynb) · [Hourly averages](report/tables/07_trips_by_hour_daytype.csv) · [Weekly grid](report/tables/07_trips_by_weekday_hour.csv) · [Back to the study](#explore-the-study)

---

## Zones

**RQ2 · Where do trips begin and end, and which routes carry the most records?**

[![Pickups and drop-offs across 263 taxi zones with common color breaks](images/09_zone_counts.png)](images/09_zone_counts.png)

The five leading origins account for **19.50% of mapped pickups**. JFK dominates the southeast of the pickup map, while several small Manhattan zones carry similar volumes. Both panels use the same scale. The counts measure activity across each zone, regardless of its area.

| Pickup rank | Zone | Pickups | Drop-offs |
| ---: | --- | ---: | ---: |
| 1 | JFK Airport | 379,165 | 90,861 |
| 2 | Upper East Side South | 378,147 | 344,853 |
| 3 | Midtown Center | 357,315 | 305,463 |
| 4 | Upper East Side North | 330,365 | 342,739 |
| 5 | Times Sq/Theatre District | 263,536 | 263,992 |

### Follow the direction of travel

The busiest directed pair connects **Upper East Side South to Upper East Side North**. It accounts for 52,832 records, compared with 45,094 going the other way. The third-ranked pair runs from Midtown Center to Upper East Side South, with 25,499 records.

[![JFK and LaGuardia trips to Manhattan compared with the reverse direction](images/overview/airports.svg)](report/tables/09_airports.csv)

From JFK, the recorded Yellow Taxi flow toward Manhattan is about **3.25 times** the reverse flow. At LaGuardia, the ratio is **2.28**. These comparisons pool every Manhattan zone. They cannot tell us whether a traveler returned by train, by another car service or at all.

**Explore the routes** · In the dashboard’s RQ2 section, choose a pickup area and a destination to see the ten busiest connections and the borough heatmap. Lines join zone centers. The records do not show the streets taken. Use **Data & downloads** to check map coverage and export the filtered results.

[Geography guide](geography/README.md) · [RQ2 notebook](geography/geographic_analysis.ipynb) · [Geographic report](report/IDAV_geographic_analysis_report.md) · [Presentation notes in Bosnian](report/C_PREZENTACIJA_BILJESKE.md)

### Would JFK still win if we counted adjustments differently?

The gap between the first two pickup zones is just **1,018 records**. We found 136,169 pairs with matching vendor, pickup and drop-off timestamps, both zone IDs and distance. In 135,195 pairs the fares have opposite signs and sum to less than one cent in absolute value.

[![JFK and Upper East Side South change positions after screening possible offsets](images/10_zone_sensitivity.png)](images/10_zone_sensitivity.png)

| How we count pickups | JFK Airport | Upper East Side South | Lead |
| --- | ---: | ---: | --- |
| Keep all records | 379,165 | 378,147 | JFK by 1,018 |
| Keep one per repeated key | 356,763 | 373,195 | UES South by 16,432 |
| Omit only the negative entry in offset pairs | 356,780 | 373,226 | UES South by 16,446 |

**The leading zone changes under both checks.** The evening peak survives the one-per-key check. Without a unique ride identifier, we cannot prove every matched pair represents the same ride. We therefore preserve the original records and show how each decision affects the result.

<details>
<summary>Where do the unmapped and within-zone trips go?</summary>

A valid pickup can still appear on the pickup map when the destination is unknown. A directed route needs two mapped endpoints.

| Counting rule | Records |
| --- | ---: |
| In-period records | 8,781,929 |
| Mapped pickups | 8,763,761 |
| Mapped drop-offs | 8,724,168 |
| At least one endpoint unmapped | 66,025 |
| Both endpoints mapped to the same zone | 387,597 |
| Both endpoints mapped to different zones | 8,328,307 |

The route total is 8,781,929 − 66,025 − 387,597. Adding the two separate missing-endpoint counts would double-count trips where both endpoints lack a polygon. The live map rescales when filtered, so use the fixed-scale pair above to compare colors across endpoints.

</details>

[Zone counts](report/tables/09_zones.csv) · [Top ten routes](report/tables/09_routes.csv) · [Ranking checks](report/tables/10_pickup_sensitivity.csv) · [Geography code](geography/study.py) · [Back to the study](#explore-the-study)

---

## Speed

**RQ3 · How do speed and travel time change with pickup hour and location?**

[![Weekday mean pickups peak at 18:00 while median speed reaches its minimum at 11:00](images/overview/clock.svg)](report/tables/08_speed_duration_by_hour.csv)

The slowest weekday hour starts at **11:00**, with a median speed of 7.435 mph. The busiest hour starts at **18:00**, when the median speed is 8.122 mph. On weekends the lowest median speed occurs at 17:00.

[![Median hourly speed on weekdays and weekends](images/08_rq3_figure_01_speed_by_hour.png)](images/08_rq3_figure_01_speed_by_hour.png)

### Why trip length matters

At 04:00 on weekdays the median distance was 3.90 miles. At 11:00 it was 1.70 miles. A slower trip can still end quickly if the passenger travels a shorter distance.

[![Median duration for trips of at least two and under three miles](images/08_rq3_figure_02_duration_2_to_3_miles.png)](images/08_rq3_figure_02_duration_2_to_3_miles.png)

When we restrict the distance to **2 ≤ miles < 3**, weekday median duration rises from 10.00 minutes at 05:00 to 19.73 at 11:00. This comparison includes all motion-eligible rates and payment types. The opening receipts focus on the narrower standard-rate card group.

### Does the slowdown appear outside Midtown?

[![Night and midday speeds in the fifteen busiest qualifying pickup zones](images/08_rq3_figure_03_zone_speed.png)](images/08_rq3_figure_03_zone_speed.png)

We required at least 1,000 records in both the night and midday windows. **All 67 qualifying pickup zones** had lower weekday median speed at midday. The median decline across zones was 46.8%.

| Pickup zone | Night, 00:00–05:59 | Midday, 11:00–17:59 |
| --- | ---: | ---: |
| Midtown Center | 13.09 mph | 5.90 mph |
| Upper East Side South | 13.43 mph | 6.69 mph |
| LaGuardia Airport | 28.30 mph | 14.76 mph |
| JFK Airport | 30.84 mph | 15.41 mph |

Repeating the comparison for trips from 1 to under 3 miles, with a minimum of 500 records per window, left 46 zones. The median decline was still 44.1%. A taxi can cross several zones, so the speed describes the whole trip starting in each zone.

### How much of the relationship follows the clock?

[![Median speed versus motion-eligible pickup count for every hour in the study](images/08_rq3_figure_04_trips_and_speed.png)](images/08_rq3_figure_04_trips_and_speed.png)

Each dot represents one date and hour. The correlation is strongly negative across all 1,464 hours. But comparing a quiet Sunday at dawn with a crowded Thursday evening mixes two differences at once.

[![Three scatter plots with Pearson correlations of minus 0.858, minus 0.721 and minus 0.474](images/overview/centering.png)](report/tables/08_hourly_trips_and_speed.csv)

| Comparison | What each dot measures | Pearson r |
| --- | --- | ---: |
| All hours | Observed count and speed | −0.858 |
| Same clock hour | Differences from the usual values at that hour | −0.721 |
| Same weekday and hour | Differences from the usual values for that weekly slot | −0.474 |

For the right panel, take a Thursday at 18:00. Subtract the average across all Thursdays at 18:00 from its pickup count. Do the same for speed. Busier-than-usual hours still tend to be slower than usual. Conditions shared by nearby hours and changes in route mix remain possible explanations.

<details>
<summary><b>Recreate all three correlations in a few lines of Python</b></summary>

Run from the project root. This example uses the small hourly table only.

```python
import pandas as pd

hours = pd.read_csv(
    "report/tables/08_hourly_trips_and_speed.csv", parse_dates=["date"]
)
values = hours[["trips", "median_speed_mph"]]
clock = hours["pickup_hour"]
weekday = hours["date"].dt.dayofweek

def pearson(frame):
    return round(frame["trips"].corr(frame["median_speed_mph"]), 3)

print(pearson(values))
print(pearson(values - values.groupby(clock).transform("mean")))
print(pearson(values - values.groupby([weekday, clock]).transform("mean")))
```

Each count here includes only motion-eligible records. The RQ1 profile uses the larger in-period population.

</details>

[Notebook 08](notebooks/08_speed_and_duration_analysis.ipynb) · [Hourly speeds](report/tables/08_speed_duration_by_hour.csv) · [Zone data](report/tables/08_zone_speed_by_period.csv) · [Back to the study](#explore-the-study)

---

## Fares

**RQ4 · What do distance, pickup time and payment method tell us about fares and tips?**

### The meter at every hour

[![Duration and meter fare across a weekday for standard-rate card trips of two to under three miles](images/10_fare_duration.png)](images/10_fare_duration.png)

The two receipts at the top are points on these curves. At 18:00, when pickups peak, the same card cohort has a median duration of 17.47 minutes and a median fare of $17.00. Both are below their 11:00 values.

### Matched routes

The 05:00 and 11:00 receipts could describe trips in different parts of New York. We returned to the same standard-rate weekday card sample and grouped rides by **pickup zone, drop-off zone and quarter-mile band**. The direction matters. Each band includes its lower edge. We required at least five records at each hour and mapped endpoints.

[![All 73 matched groups are above zero for both time and fare differences](images/11_matched_routes.png)](report/tables/11_matched_routes.csv)

For example, from **Clinton East to Lenox Hill East**, trips of 2.25 to under 2.50 miles took a median 12.75 minutes at 05:00 and 27.80 at 11:00. Median meter fares were $14.90 and $24.00. There were 14 early and eight later records.

| What is being compared? | Early records | Later records | Time gap | Fare gap |
| --- | ---: | ---: | ---: | ---: |
| Difference between the two overall medians | 2,147 | 26,624 | +10.20 min | +$4.90 |
| Median of 73 within-group differences | 619 | 1,752 | +10.82 min | +$6.30 |

**All 73 groups across 52 directed zone pairs** had higher medians for both outcomes at 11:00. Each group gets one vote, so a busy route cannot dominate just by volume. Only 28.8% of the early trips and 6.6% of the later trips qualified. Matching changes both the population and weighting. The difference between $6.30 and $4.90 cannot be interpreted as a causal adjustment.

<details>
<summary><b>Would another matching rule change the conclusion?</b></summary>

| Band in miles | Minimum per hour | Shared groups | Median time gap | Median fare gap |
| ---: | ---: | ---: | ---: | ---: |
| 0.125 | 5 | 36 | +10.33 min | +$5.78 |
| 0.25 | 3 | 180 | +10.78 min | +$6.30 |
| 0.25 | 5 | 73 | +10.82 min | +$6.30 |
| 0.25 | 10 | 12 | +12.83 min | +$7.53 |
| 0.50 | 5 | 96 | +10.73 min | +$5.95 |

All five specifications retain positive median differences. Some individual comparisons change direction under wider bands or lower minimum counts. A zone pair cannot identify the exact street path, weather or passenger mix.

</details>

[Group medians](report/tables/11_matched_routes.csv) · [Sensitivity table](report/tables/11_matching_checks.csv) · [Selection and matching code](src/matched_routes.py)

### A typical fare and a typical mile

[![Median metered fare by distance for cash and credit card payments](images/04_rq4_figure_01_median_metered_fare.png)](images/04_rq4_figure_01_median_metered_fare.png)

The distance groups show where card and cash medians coincide. For trips over 2 miles and up to 3 miles, the median is **$16.30** for both, even though there are 814,261 card records and 94,152 cash records. In the 12–20 mile band both medians reach $70.

[Meter fare table](report/tables/04_median_fares_by_distance.csv) · [Interactive chart](report/figures/04_rq4_figure_01_median_metered_fare.html)

[![Median metered dollars per mile by payment and distance](images/04_rq4_figure_02_fare_per_mile.png)](images/04_rq4_figure_02_fare_per_mile.png)

The median meter fare can rise while the median price per mile falls. Fixed fare components are spread over more miles on longer trips. The last group breaks the downward pattern and has only 2,263 observations.

| Distance group | Card per mile | Cash per mile |
| --- | ---: | ---: |
| Exactly 0.5 miles | $11.60 | $11.60 |
| Above 1 through 2 miles | $7.84 | $7.96 |
| Above 2 through 3 miles | $6.71 | $6.72 |
| Above 20 through 40 miles | $3.47 | $3.74 |
| Over 40 miles | $5.39 | $5.53 |

[Price-per-mile table](report/tables/04_median_fare_per_mile_by_distance.csv) · [Interactive chart](report/figures/04_rq4_figure_02_fare_per_mile.html)

<details>
<summary>Why is the first point exactly half a mile? And what happens at 2.00 miles?</summary>

The price-per-mile sample excludes distances below half a mile. The first RQ4 interval ends at 0.5 miles and includes that endpoint. Only trips of exactly half a mile survive in that first bin.

RQ4 groups distances using an inclusive upper edge. For the joint analysis we matched RQ3 with an inclusive lower edge. In the in-period positive card and cash fare comparison, moving the edge changes the number of records from 908,409 to 931,273. Both payment medians remain $16.30.

The original RQ4 table includes both entire source files. This explains why the in-period boundary check also differs slightly from the full table.

</details>

### How often is a tip recorded?

[![Percentage of eligible card trips with a positive recorded tip by hour and distance](images/04_rq4_figure_03_recorded_card_tips_heatmap.png)](images/04_rq4_figure_03_recorded_card_tips_heatmap.png)

**4,943,107 of 5,283,623 eligible card records** have a positive tip. That gives an overall share of 93.56%. A striking exception appears at 06:00 in the group above 5 through 8 miles. Only 2,294 of 3,390 records show a positive tip, or 67.67%.

Two different questions use the same tip field.

| Question | Calculation | Example |
| --- | --- | --- |
| How often? | Positive recorded tips divided by eligible card records | 93.56% overall |
| How much? | Tip divided by total before the tip, expressed as a percentage | Median 20% for trips above 2 through 3 miles |

For the second measure we require a positive pre-tip total and summarize rates between 0% and 100%. The heatmap leaves out cells with fewer than 100 eligible observations.

> [!IMPORTANT]
> The TLC tip field does not capture cash tips. A zero on a cash record tells us nothing about what the passenger handed the driver.

[Notebook 04](notebooks/04_fares_costs_and_tipping_analysis.ipynb) · [Tip frequency](report/tables/04_recorded_card_tip_by_distance_and_hour.csv) · [Tip size](report/tables/04_recorded_card_tip_rate_by_distance.csv) · [Interactive heatmap](report/figures/04_rq4_figure_03_recorded_card_tips_heatmap.html) · [Back to the study](#explore-the-study)

---

## Quality

**RQ5 · Which records are structurally invalid, and which prices look unusual among comparable trips?**

### Three percentages with three different meanings

| Check | Records | Denominator | Share |
| --- | ---: | ---: | ---: |
| Excluded for nonpositive duration | 132,855 | 8,914,805 source records | **1.49%** |
| At least one review flag | 1,133,742 | 8,781,950 retained records | **12.91%** |
| Outside 1.5 IQR fences | 307,723 | 5,762,953 classified prices | **5.34%** |

A zero-distance record can support a pickup count but cannot yield a price per mile. A negative fare can be useful evidence of a possible adjustment. Keeping these cases visible made the [pickup ranking check](#would-jfk-still-win-if-we-counted-adjustments-differently) possible.

[![Review flags as a percentage of all retained records in each source month](images/05_rq5_figure_01_review_flags_by_month.png)](images/05_rq5_figure_01_review_flags_by_month.png)

The monthly bars use all retained records in each file. Flags overlap. For example, one transaction could have both a negative fare and a negative total. We count it once when reporting the share with any flag.

[Monthly counts](report/tables/05_review_flags_by_month.csv) · [Interactive chart](report/figures/05_rq5_figure_01_review_flags_by_month.html)

### Would a fare of $10 per mile trigger a flag?

[![A number line shows lower and upper screening fences of $3.40 and $10.33 for card trips from two to under three miles](images/overview/fences.svg)](report/tables/05_iqr_thresholds_by_payment_distance.csv)

<details>
<summary><b>Reveal the answer for two different distances</b></summary>

**It depends on the comparison group.** For card trips from 2 to under 3 miles, $10 falls just inside the upper fence of $10.33. For card trips from 5 to under 8 miles, the upper fence is $6.87. The same $10 per mile now triggers a flag.

We pool May and June and calculate quartiles separately for each payment method and distance interval. The interquartile range is the difference between the 75th and 25th percentiles.

| Step | Value for the illustrated group |
| --- | ---: |
| First quartile, Q1 | $6.00 |
| Third quartile, Q3 | $7.73 |
| IQR = Q3 − Q1 | $1.73 |
| Lower fence = max(0, Q1 − 1.5 × IQR) | $3.40 |
| Upper fence = Q3 + 1.5 × IQR | $10.33 |

The calculations use unrounded quartiles. Each group needs at least 1,000 records. This leaves 447 cash trips of 40 miles or more without an established threshold. Those observations remain unclassified.

</details>

### Where do flags concentrate?

[![Percentage of classified fares outside the 1.5 IQR fences by pickup hour and distance](images/05_rq5_figure_02_outliers_by_hour_distance.png)](images/05_rq5_figure_02_outliers_by_hour_distance.png)

At 15:00, **3,958 of 25,124** classified records in the 12 to under 20 mile group fell outside the fences. That is 15.75%. This concentration suggests a place to investigate rate codes or route mix before calling records errors.

| Source month | Classified | Beyond 1.5 IQR | Share | Beyond 3 IQR | Share |
| --- | ---: | ---: | ---: | ---: | ---: |
| May | 3,014,327 | 171,869 | 5.70% | 47,454 | 1.57% |
| June | 2,748,626 | 135,854 | 4.94% | 39,804 | 1.45% |
| **Both** | **5,762,953** | **307,723** | **5.34%** | **87,258** | **1.51%** |

The 87,258 records beyond the wider fences are already included in the 307,723. The May–June difference describes these two source files. It does not establish a seasonal trend.

[Notebook 05](notebooks/05_invalid_trips_and_outlier_analysis.ipynb) · [Thresholds](report/tables/05_iqr_thresholds_by_payment_distance.csv) · [Hourly breakdown](report/tables/05_rq5_hour_distance_patterns.csv) · [Interactive heatmap](report/figures/05_rq5_figure_02_outliers_by_hour_distance.html) · [Back to the study](#explore-the-study)

---

## What holds up?

| Finding | What we changed | What happened |
| --- | --- | --- |
| Both day types peak at 18:00 | Keep one record per repeated key | Peak unchanged |
| JFK leads pickups | Screen likely adjustments | Upper East Side South takes first place |
| Daytime trips are slower | Restrict distance to 1 to under 3 miles | Median decline across qualifying zones remains 44.1% |
| Busier hours are slower | Compare the same weekday and hour | Correlation weakens from −0.858 to −0.474 |
| Card and cash median fares match in the 2–3 mile band | Change which boundary is included | Both medians remain $16.30 |
| Prices outside the usual range | Widen fences from 1.5 to 3 IQR | Flagged share falls from 5.34% to 1.51% |

We can say more confidently **when** the evening pickup peak occurs than **which zone** leads in unique rides. Counting decisions matter most when the gap between competitors is small.

### What could someone do with these results?

- **Passengers** can compare typical travel times for their planned hour and distance. The meter fare excludes extras and tips.
- **Dispatchers** could test weekend overnight staffing separately from weekday morning coverage. Served trips alone cannot tell us how many requests went unanswered.
- **City analysts** could investigate the zones with persistent midday slowdowns using independent street-speed measurements before recommending a traffic intervention.

### Limits and next questions

- **Coverage.** These records capture served Yellow Taxi trips. Requests that never became rides and trips by other services are missing.
- **Time.** Two months cannot represent a full year. A seasonal comparison would need the same windows across several years.
- **Location.** The data give endpoints. The matched groups hold both zones constant. A future study could use street-level routes or compare the same pairs across seasons.
- **Measurement.** Waiting is part of elapsed time. Cash tips are missing. A repeated key is evidence worth checking, but it cannot identify a unique ride with certainty.

---

## Data and methods

[NYC TLC trip records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) · [Yellow Taxi dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf) · [Zone lookup](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) · [Boundaries](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip)

| Source month | Input | Excluded | Retained |
| --- | ---: | ---: | ---: |
| May 2025 | 4,591,845 | 64,272 | 4,527,573 |
| June 2025 | 4,322,960 | 68,583 | 4,254,377 |
| **Total** | **8,914,805** | **132,855** | **8,781,950** |

All structural exclusions in these files involved nonpositive duration. RQ1 and RQ2 exclude 21 out-of-period pickups. RQ3 restricts the sample further to 8,504,206 motion-eligible records. Financial and quality summaries use the source months and metric-specific filters. The joint comparison at the top uses [2, 3) miles. The original RQ4 table uses (2, 3] miles.


### From a raw record to a plotted result

Both monthly Parquet files contain 20 fields with matching data types, including `cbd_congestion_fee`. We process 75,000 rows at a time and retain the source month and row number. The cleaning log assigns each exclusion to the first failed rule.

| Stage | Decision | Output |
| --- | --- | --- |
| 01 · Inventory | Check field names, types and completeness | Source audit |
| 02 · Structural checks | Screen missing timestamps, nonpositive duration, missing distance and negative distance in order | 8,781,950 retained records |
| 03 · Time window | Keep local pickups from May 1 through June 30 | 8,781,929 demand and geography records |
| 04 · Motion | Require positive distance, at most 150 miles, 360 minutes and 80 mph | 8,504,206 eligible records |
| 05 · Prices | Return to the source months and select positive card or cash fares and totals with positive distance | 6,018,643 eligible records |
| 06 · Price per mile | Apply motion checks and a half-mile floor | 5,763,400 reference observations |

These samples overlap. The price analysis starts again from the two retained files. It does not inherit the 21 calendar exclusions.

<details>
<summary><b>Feature definitions and units</b></summary>

| Measure | Definition | Unit |
| --- | --- | --- |
| Duration | Drop-off timestamp minus pickup timestamp | Minutes |
| Speed | Recorded distance divided by elapsed hours | Miles per hour |
| Average hourly demand | Pickup count divided by days of that type | Records per day in that hour |
| Fare per mile | Metered fare divided by recorded distance | USD per mile |
| Recorded tip rate | 100 × tip / (total − tip) | Percent |
| Directed flow | Count of records from one mapped zone to another | Records |
| Change in speed | 100 × (midday median / night median − 1) | Percent |

[Review the cleaning rules](src/data_cleaning.py) · [Read the versioned handoff](report/TEAM_DATASET_HANDOFF_v1.md)

</details>

### Notebook guide

| Notebook | Main question |
| --- | --- |
| [01 · Collection and audit](notebooks/01_data_collection_and_quality_audit.ipynb) | Which source files and fields are available? |
| [02 · Validation](notebooks/02_data_cleaning_and_validation.ipynb) | Which issues require exclusion and which require a flag? |
| [03 · Full cleaning](notebooks/03_full_dataset_cleaning_and_release_prep.ipynb) | What remains after the rules run on both months? |
| [04 · Prices and tips](notebooks/04_fares_costs_and_tipping_analysis.ipynb) | How do payment, distance and time relate to the fare? |
| [05 · Outliers](notebooks/05_invalid_trips_and_outlier_analysis.ipynb) | Which fares stand out within comparable groups? |
| [06 · Data release](notebooks/06_shared_dataset_release_and_handoff.ipynb) | How can the team use the same verified data? |
| [07 · Demand](notebooks/07_temporal_demand_analysis.ipynb) | When do pickups peak? |
| [08 · Motion](notebooks/08_speed_and_duration_analysis.ipynb) | How do speed and duration change? |
| **[09 · Integrated study](notebooks/09_integrated_study.ipynb)** | **Start here for all five questions, including 2025 geography.** |
| [Taxi zones and routes](geography/geographic_analysis.ipynb) | How do pickup and drop-off rankings, route counts and borough flows change across May and June 2025? |

### Verification

The original study replay executed notebooks 01–09 and compared the 26 integrated study tables with freshly generated results. Numeric values agreed within absolute tolerance 1e−8. The replay used four locally cached TLC inputs with verified SHA-256 fingerprints. This checks the analysis independently of the original Drive Parquet encoding.

[Read the verification notes](report/STUDY_NOTES.md) · [Review the repeated-key check](src/zone_sensitivity.py) · [Inspect the daily comparisons](src/robustness.py)

---
## Browser setup

[Open the live dashboard](https://idav-nyc-yellow-taxi.streamlit.app/) in a browser. No installation or GitHub account is required. If Streamlit has put the app to sleep, wake it and allow time for startup. The overview loads first. Wait for the ready message before exploring the interactive map or custom trip filters.

## Run locally

Use **Python 3.12** from the project root. On Windows, open PowerShell in the folder containing this README. These commands use a virtual environment without changing the PowerShell execution policy.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

<details>
<summary>macOS and Linux</summary>

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run dashboard/app.py
```

</details>

The overview, summary plots and route tables work from a clean clone. For the interactive map and time filters use **one** of these options, then relaunch the app.

- **Team copy.** Copy the entire shared Drive folder `IDAV_NYC_Taxi_Analysis/shared_data/v1/` into `data/v1/`. Keep the nested `data/`, `reference/` and `docs/` folders. [File names and manifest](report/TEAM_DATASET_HANDOFF_v1.md).
- **Local rebuild.** In a fresh clone without `data/v1/`, run `.\.venv\Scripts\python.exe src/rebuild_local.py` on Windows or `.venv/bin/python src/rebuild_local.py` on macOS/Linux. This downloads about 150 MB of public inputs, verifies source fingerprints and refuses to replace an existing v1 directory.

### Verification

With the environment active, run these checks from the project root.

```bash
python tests/test_matches.py
python tests/test_evidence.py
python -m unittest geography.test_geography -v
python tests/dashboard_smoke.py
```

These checks use saved results and test fixtures. The GUI smoke test covers all nine views in summary mode. Full geographic checks need the reference files. A browser without WebGL can use the static Matplotlib map when local trip data are available. The full replay below separately rebuilds the analysis from source records.

### Standalone geography dashboard

For a view focused on taxi zones and routes, use the same May–June 2025 team copy and follow the [geography setup guide](geography/README.md#setup). Activate the virtual environment and run these commands from the project root.

```bash
python -m pip install -r requirements.txt -r geography/requirements.txt
python -m streamlit run geography/dashboard.py
```

Use **Zones & maps**, **Routes & flows** and **Data & downloads** to move between the maps, top-ten rankings, borough flows and CSV downloads. Pickup date, hour and day type apply to both endpoints. **Reset view** restores the full period. The January–February 2024 example requires `--demo` and is excluded from the study.

Run `python -m geography.project_analysis --png` with the team release manifest to regenerate the [geographic report](report/IDAV_geographic_analysis_report.md), six detailed tables and four figures. Add `--html` only if you also need standalone Plotly files. Run `python -m unittest geography.test_geography -v` to check the analysis and controls.

### Reproduce the study

**Full replay from TLC inputs** · After installing the requirements, close Streamlit or open a second terminal at the repository root.

```powershell
.\.venv\Scripts\python.exe src/reproduce.py
```

On macOS or Linux use `.venv/bin/python src/reproduce.py`. The [runner](src/reproduce.py) builds a separate `data/reproduction/` directory. It checks the four source hashes, runs copies of 01–08, regenerates geography, sensitivity and matching tables, checks 32 reference CSVs (26 integrated study tables and six detailed geography tables), then executes 09. Executed notebooks go in `data/reproduction/notebooks/`. The fresh dashboard runs with `python -m streamlit run data/reproduction/dashboard/app.py` in an active environment. It uses its own v1 data.

- Allow several GB of RAM and disk space. Use a new destination for another run, for example `--out data/replay2`. The runner refuses to overwrite an existing directory.
- For offline inputs, add `--raw-dir PATH` pointing to one folder containing the two original Parquet files, the lookup CSV and the zipped polygons, with their original names. The optional dictionary stays linked online.
- Copies execute from the replay root using fresh IPython processes. The runner skips package installs and Drive transfers, and validates newly encoded candidate files against the fresh 03 manifest. Original Drive hashes stay in the source notebooks.
- From an active environment run `python tests/test_matches.py` for matching checks and `python tests/dashboard_smoke.py` for app interactions. Full map tests require v1 at the app root.

**Quick notebook tour** · With the environment active, launch Jupyter from the repository root.

```bash
python -m jupyter notebook notebooks/09_integrated_study.ipynb
```

The default tour uses the committed summaries. Set `FULL = True` for the geographic and sensitivity calculations. This reads the full dataset and regenerates selected tables and figures. The original 04–08 summaries remain inputs.

<details>
<summary><b>Folder layout for the full map and time filters</b></summary>

| Path relative to the project root | Contents |
| --- | --- |
| `data/v1/data/yellow_taxi_core_v1_2025-05.parquet` | May retained records |
| `data/v1/data/yellow_taxi_core_v1_2025-06.parquet` | June retained records |
| `data/v1/reference/taxi_zone_lookup.csv` | Official zone names and boroughs |
| `data/v1/reference/taxi_zones.zip` | Official boundaries, kept zipped |
| `data/v1/docs/release_manifest_v1.json` | Team release checksums, available with the Drive copy |

The [local builder](src/rebuild_local.py) writes a local reconstruction marker. Keep the original release and the local reconstruction separate.

</details>

<details>
<summary><b>How to view the interactive HTML charts</b></summary>

Open the downloaded HTML files from [report/figures](report/figures/) in a browser. The five fare and outlier charts load Plotly over the internet. For the four `09_rq2_figure_*` geography charts, keep [plotly.min.js](report/figures/plotly.min.js) in the same folder for offline use. The embedded PNGs above work directly on GitHub.

For an offline demonstration, prepare the project environment and local data first. Keep a copy of the [PDF](report/IDAV_NYC_Yellow_Taxi.pdf) with the presentation materials.

[Chart export instructions](images/README.md#rebuild-the-charts) · [Reusable plotting functions](report/README_RQ4_RQ5_REUSABLE_FIGURES.md)

</details>

### Repository guide

| Location | What to open |
| --- | --- |
| [Notebooks](notebooks/) | Start with [09](notebooks/09_integrated_study.ipynb). Its default tour reads summaries. FULL rebuilds the geographic and sensitivity outputs and still uses earlier tables. |
| [Dashboard](dashboard/app.py) | The May–June 2025 Streamlit entry point for all five questions. |
| [Geography](geography/study.py) | Study maps and directed routes. Open the [standalone geography dashboard](#standalone-geography-dashboard) for a focused view of May–June 2025. |
| [Source code](src/) | Shared cleaning, local reconstruction, charts and statistical checks. |
| [Figures](images/README.md) | Static charts, interactive HTML and export commands. |
| [Report](report/) | [PDF](report/IDAV_NYC_Yellow_Taxi.pdf), [summary tables](report/tables/), [team checklist](report/SUBMISSION.md) and [historical drafts](report/archive/). |

The local rebuild can produce different Parquet bytes from the original Drive release. Notebooks 04–06 verify the original candidate files. Keep large datasets outside Git and version changes to the cleaning rules separately.

## Team

**University of Sarajevo · Faculty of Electrical Engineering · DSAI**<br>
Introduction to Data Analysis and Visualization · Topic 06 · Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

| Contributor | Focus |
| --- | --- |
| Tajra Halilović | Data acquisition, quality checks, dataset release, fares, tips and outliers |
| Lamija Imširović | Geographic analysis, taxi zone maps, directed routes and map controls |
| Vanesa Ibrulj | Demand, speed, duration, daily comparisons and temporal visualizations |

---

<p align="center">
  <b>NYC Yellow Taxi · May and June 2025</b><br>
  <a href="#explore-the-study">Explore the five questions</a> ·
  <a href="report/IDAV_NYC_Yellow_Taxi.pdf">Report</a> ·
  <a href="notebooks/09_integrated_study.ipynb">Notebook</a> ·
  <a href="LICENSE">MIT license</a>
</p>
