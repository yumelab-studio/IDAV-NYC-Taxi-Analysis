# NYC Yellow Taxi Trip Data - Demand over Time, Trip Speed and Duration

IDAV, University of Sarajevo. Report sections for RQ1 and RQ3, draft.

Data period: May and June 2025, shared dataset v1.0. Notebooks: `07_temporal_demand_analysis.ipynb` and `08_speed_and_duration_analysis.ipynb`.

## 1. Data and method

These sections use the cleaned dataset v1.0 without changing it. From 8,781,950 trips, 21 were left out because their pickup date is outside May and June 2025. RQ1 uses the remaining 8,781,929 trips. RQ3 uses the 8,504,206 trips with the flag `eligible_motion`, which have a positive distance, a duration up to 6 hours, a distance up to 150 miles and a speed up to 80 mph.

Demand is the number of recorded trips by pickup time. Averages are calculated per day, because the period has 43 weekdays and only 18 weekend days. Speed is the recorded distance divided by the recorded duration. We use the median for speed and duration, because their distributions are skewed to the right and contain some extreme values.

Weekdays and weekend days are compared with a two-sided pooled-variance t-test at a significance level of 0.05. One observation is one day, not one trip. Trips from the same day are not independent, and with millions of trips every small difference would look significant.

## 2. RQ1 - When does taxi demand peak, and how do weekdays differ from weekends?

![Trips per hour](../../images/07_rq1_figure_01_trips_by_hour.png)

Demand has its peak at 18:00 on both types of days, with about 10,800 trips in that hour on a weekday and 8,800 on a weekend day. The shape of the day is different. On weekdays demand grows quickly between 06:00 and 08:00 and has a clear evening peak. On weekends the morning starts later, the afternoon is flat and there are many more trips after midnight.

![Trips by weekday and hour](../../images/07_rq1_figure_02_weekday_hour_heatmap.png)

Demand grows from Monday to Thursday, and Thursday is the busiest day on average with about 158,000 trips. Monday is the quietest with about 122,000. The five busiest hours of the week are at 17:00 or 18:00 from Tuesday to Thursday.

![Trips per day](../../images/07_rq1_figure_03_daily_trips.png)

An average day has about 144,000 trips. The quietest day was Memorial Day, 26 May, with 97,241 trips, and the busiest was Saturday 17 May with 176,566.

| Average trips per day | Weekday | Weekend day | Difference | 95% interval | p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whole day | 144,708 | 142,194 | 2,513 | -6,772 to 11,799 | 0.59 |
| Night, 00:00-04:59 | 7,406 | 25,422 | -18,016 | -19,771 to -16,260 | < 0.001 |
| Morning, 07:00-09:59 | 17,470 | 9,232 | 8,239 | 6,858 to 9,619 | < 0.001 |
| Evening, 17:00-19:59 | 30,247 | 25,440 | 4,807 | 2,473 to 7,141 | < 0.001 |

The total number of trips is not significantly different between weekdays and weekend days. The difference is in the time of day. Weekend days have 3.4 times more trips at night, while weekdays have almost twice as many in the morning and more in the evening. The night values and the weekday morning values are not normally distributed, so these two tests should be read with caution, but the differences are very large. The conclusions do not change when Memorial Day and Juneteenth are left out.

## 3. RQ3 - How do speed and trip duration change by time of day and zone?

![Median speed by hour](../../images/08_rq3_figure_01_speed_by_hour.png)

On weekdays the median speed falls from about 17 mph at 04:00 to 7.4 mph at 11:00, and stays below 8 mph until 18:00. On weekends it does not go below 9.3 mph. After midnight the situation is opposite, and weekends are slower, in the same hours in which they have many more trips.

![Duration of similar trips](../../images/08_rq3_figure_02_duration_2_to_3_miles.png)

The median duration of all trips changes little during the day, but this hides the effect, because night trips are longer in distance. For trips from 2 to 3 miles the difference is clear. On a weekday such a trip takes 10 minutes at 05:00 and almost 20 minutes at 11:00.

| Daily median, 08:00-18:59 | Weekday | Weekend day | Difference | 95% interval | p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speed, mph | 7.94 | 9.99 | -2.05 | -2.49 to -1.60 | < 0.001 |
| Duration, all trips, minutes | 14.89 | 13.91 | 0.99 | 0.45 to 1.52 | < 0.001 |
| Duration, 2-3 mile trips, minutes | 18.53 | 15.34 | 3.20 | 2.40 to 4.00 | < 0.001 |

![Speed by zone](../../images/08_rq3_figure_03_zone_speed.png)

We compared weekday nights and weekday middays in 67 pickup zones that have at least 1,000 trips in both periods. The speed at midday was lower in all 67 zones, and the typical drop was 47%. The slowest zones at midday are in and around Midtown Manhattan, with about 6 mph. The fastest are JFK and LaGuardia airports, with about 15 mph. When only trips from 1 to 3 miles are used, the typical drop is 44%, so the result does not come only from longer night trips.

![Trips and speed](../../images/08_rq3_figure_04_trips_and_speed.png)

Over the 1,464 hours of the period, the number of motion-eligible trips and their median speed have a Pearson correlation of -0.86 and a Spearman correlation of -0.76. Busier hours are slower. The speed falls until about 6,000 trips per hour and then stays almost the same. This is a connection and not a proof of cause, because both values depend on how active the city is.

## 4. Limitations

- Two months of one year do not show seasonal changes.
- Only yellow taxis are included, without green taxis, Uber and Lyft.
- The data has completed trips only, so it shows served demand.
- 136,169 keys occur twice (vendor, timestamps, zones and distance). The second entries account for 1.55% of rows. In 135,195 pairs the fares have opposite signs and sum to less than one cent in absolute value. These may reflect adjustments. A repeated key cannot establish a unique ride. They stay in v1.0. Without the repeated rows the peak hours and the conclusions of all RQ1 tests are the same.
- Speed includes waiting in traffic, and a trip is connected to its pickup zone although it can pass through several zones.

## Source

[NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), Yellow Taxi, May and June 2025, and the official taxi zone lookup table.
