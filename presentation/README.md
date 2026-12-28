# NYC Yellow Taxi · Team presentation

[PowerPoint with speaker notes](NYC_Yellow_Taxi.pptx?raw=true) · [Slides for projection](NYC_Yellow_Taxi.pdf) · [Live GUI](https://idav-nyc-yellow-taxi.streamlit.app/) · [Study](../report/IDAV_NYC_Yellow_Taxi.pdf)

## Rehearsal

Use Presenter View for the Bosnian notes. Aim for 6 minutes 55 seconds including the demonstration. Reserve the remainder of the ten-minute slot for questions. Each speaker should describe her own contribution in her own words.

| Time | Slides | Speaker | Handoff |
| --- | --- | --- | --- |
| 0:00–1:15 | 1–2 | Tajra | Introduce the data and exclusions. Why might two similar distances have different fares? |
| 1:15–2:55 | 3–4 | Vanesa | Compare hourly demand and duration. Could the trips start in different places? |
| 2:55–4:25 | 5–6 | Lamija | Show how rankings depend on counting rules and direction. Can we hold both endpoints fixed? |
| 4:25–5:20 | 7 | Tajra | Explain the 73 matched groups and limited coverage. |
| 5:20–6:05 | 8 | Lamija | Demonstrate the GUI and explain why the same price can trigger different flags. |
| 6:05–6:55 | 9 | Tajra | State the practical takeaway, limits and next study. |

## Capture for slide 8

Use the live app in a desktop browser. Wait for **Live map and filters ready**. Rehearse the switches once, then return to Overview. Hide notifications and personal tabs, enter full screen and capture the application in landscape 16:9. Aim for a silent 1920 × 1080 H.264 MP4 at 30 fps. Keep the sidebar visible and move the cursor slowly. Trim loading pauses.

| Clip time | Action | Hold on screen |
| --- | --- | --- |
| 0–8 s | Overview, Credit card | 05:00 and 11:00, $13.50 and $18.40 |
| 8–23 s | RQ2 · Zones and routes → Map endpoint. Move from Pickup to Drop-off and hover over Manhattan. | Keep the legend in frame. If WebGL fails, use the static zones map and switch endpoints. Time filters always refer to pickup. |
| 23–33 s | Matched routes → Origin → Clinton East. Hover over the point at +15.05 min and +$9.10. | Lenox Hill East, band starting at 2.25 miles |
| 33–45 s | RQ5 · Quality → Test a fare per mile. Leave Credit card, 10 USD per mile and 1.5 IQR fixed. Change the distance band from 2–3 to 5–8 miles. | Show Within limits, then Flag for review. Hold the result for two seconds. |

Slide 8 currently uses a screenshot and a live QR link. For offline playback insert the clip from this device over the screenshot, preserve the QR code, set playback to automatic and test in Slide Show mode with Wi-Fi off. Keep the PDF and MP4 alongside the deck as a backup.

## Likely questions

- **Why $4.90 and $6.30?** The first subtracts two pooled medians. The second takes the median of within-group differences and gives each qualifying group one vote.
- **Is the time effect causal?** Street paths and passengers may differ. Only 1,752 of 26,624 later trips qualify. The result describes observed groups.
- **Could one route dominate?** Removing each of the 52 ordered pairs in turn leaves the median fare gap at $6.30. This check addresses dependence on one pair, not selection into matching.
- **Is a flagged ride wrong?** The review threshold depends on distance and payment. A flag warrants inspection. It cannot establish a recording error.
- **Why only card tipping?** The taxi records do not measure cash tips reliably.
