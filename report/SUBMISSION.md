# Submission plan | Topic 06

Working plan based on the team brief. Check the final instructor notice before submission.

## Checks before the live presentation

- [ ] Tajra — compare the shared v1 manifest against the two files used for the live demo. Keep the raw, retained, date-filtered and metric-specific counts distinct. Show the repeated-key sensitivity result next to the map. Confirm the final team names and actual contributions.
- [ ] Geography lead — check the two 2025 endpoint maps and the directed pair ranking. Try one date, a weekend, a morning window, a borough and a filter returning zero routes. Save full-period screenshots with visible scale, dates and units. Mark 2024 as a separate demo.
- [ ] Time lead — check the day-level comparison, holiday exclusion and motion-only correlation. Use one consistent test label per table. Explain the distinction between per-trip medians and averages of daily medians.
- [ ] All — test the integrated notebook and dashboard on the presentation machine, verify the exact files required for submission, and rehearse each other's sections.

## Report outline | [14-page PDF](IDAV_NYC_Yellow_Taxi.pdf)

Each figure needs an informative title, units, source, eligible count, one finding and one caveat. Use readable print exports rather than browser screenshots of code. Keep supporting diagnostics in the repository.

| Page | Purpose | Evidence |
|---|---|---|
| 1 | Research problem and main result | Similar-distance fares and duration, 05:00 vs 11:00 |
| 2 | Five research questions, data and scope | TLC sources, May–June 2025, schema and unit of observation |
| 3 | Cleaning choices and problems encountered | Raw → retained → dated records, separate cohort denominators |
| 4 | RQ1 daily profile | Weekday/weekend curves and peak hour |
| 5 | RQ1 weekly pattern | Heatmap, holidays and daily test with interval |
| 6 | RQ2 origins and destinations | Two maps, coverage and a shared scale if comparing colors |
| 7 | RQ2 flows | Directional pairs, airport table and pickup rank reversal |
| 8 | RQ3 | Hourly speed and comparable-distance duration |
| 9 | RQ3 sensitivity | Zone comparison and pooled vs centered correlation |
| 10 | RQ4 | Meter fare and fare per mile, explain bin edges |
| 11 | RQ4 | Card tip heatmap, distinguish prevalence and size |
| 12 | RQ5 | Overlapping flags and classified IQR rates, two thresholds |
| 13 | Dashboard, limitations and conclusions | Explain a filter example and what could change each conclusion |
| 14 | Sources, reproducibility and credits | TLC links, software, team roles and repository revision |

## Suggested live sequence

1. Ask whether a two-mile ride always costs the same. Show the overview, then switch payment method.
2. Compare the evening peak with the hour of slowest travel. Explain the distance restriction.
3. Open the map, switch endpoints and filter weekends. Restore the full period before discussing JFK.
4. Show how adjustment pairs change the top zone. Explain why the primary data remain unchanged.
5. Close with three limits — served demand only, cash tips missing, no causal inference.

## Questions for individual defense

- Why compare days instead of millions of independent trips? Trips share day-level conditions. Even days may be dependent.
- Why does 5.34% differ from the monthly bars? The IQR denominator is restricted to classified records.
- How can the midnight weekend pattern coexist with similar daily totals? Daily sums hide when trips occur.
- Why keep negative amounts? They may encode adjustments. We preserve them for review and use positive-charge masks for pricing.
- Why is the fastest hour different from the busiest? Speed, trip length and pickup volume measure different things.
