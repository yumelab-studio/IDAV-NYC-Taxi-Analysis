# Topic 06 · Submission guide

[Open the 31-page report](IDAV_NYC_Yellow_Taxi.pdf) · [Integrated notebook](../notebooks/09_integrated_study.ipynb) · [Dashboard](../README.md#dashboard) · [Full replay](../README.md#reproduce-the-study)

| Pages | Evidence |
| --- | --- |
| 1–3 | Group receipts, questions, exclusions and sample definitions |
| 4–5 | Hourly patterns, calendar, complete weeks and daily tests |
| 6–7 | Endpoint coverage, sensitivity of pickup rankings and airport flows |
| 8–9 | Speed, duration, temporal centering and zone comparisons |
| 10–11 | Fares per mile, boundary checks and observed card tipping |
| 12 | Outlier screening and coverage |
| 13 | Matched zone pairs and interactive exploration |
| 14 | Implications, limitations, team and sources |
| 15–17 | Related studies, methods and Python implementation |
| 18–19 | Matched-route stability and GUI walkthrough |
| 20–30 | Figure gallery and interpretation |
| 31 | Future research and reproduction |

## Delivery by 13 January 2027 at 23:59 Sarajevo time

- Include the [report](IDAV_NYC_Yellow_Taxi.pdf), [PowerPoint](../presentation/NYC_Yellow_Taxi.pptx?raw=true), [slide PDF](../presentation/NYC_Yellow_Taxi.pdf), source code and [live GUI](https://idav-nyc-yellow-taxi.streamlit.app/). A team Drive folder can hold the complete package.
- Record the optional [45-second walkthrough](../presentation/README.md), embed it on slide 8 and keep the MP4 for offline playback. The current deck has a screenshot and live QR code.
- Verify access to the folder and repository for the professor and Medina Kapo. Include the GitHub link if submitting code through GitHub. One team member can email the links to both.
- Rehearse all three contributions together. Allow 7–8 minutes at most for the talk and 10 minutes total with questions. Present the findings and GUI. Implementation details are in the report.
- Test the GUI on the presentation computer. Check the map, hour controls and fare screen. Keep the PDF slides available offline.

## Reproduction

Use [Python 3.12 setup](../README.md#run-locally) and run the [verification checks](../README.md#verification). The summaries work from a clone. Live trip filters and local maps need the May–June 2025 v1 release or a local rebuild. Keep raw data outside Git. The separate geography example from 2024 is outside this study.

The original 26-table replay is documented in [study notes](STUDY_NOTES.md). The [current replay](../src/reproduce.py) targets 32 CSVs including six geographic tables. Checking saved tables alone does not establish a fresh replay.
