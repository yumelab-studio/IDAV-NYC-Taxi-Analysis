# NYC Yellow Taxi · Team presentation

[PowerPoint](NYC_Yellow_Taxi.pptx?raw=true) · [Slides for projection](NYC_Yellow_Taxi.pdf) · [Live GUI](https://idav-nyc-yellow-taxi.streamlit.app/) · [Study](../report/IDAV_NYC_Yellow_Taxi.pdf)

![NYC Yellow Taxi presentation with eleven main slides and a Python appendix](preview.jpg)

## Rehearsal

Use Presenter View for the Bosnian notes. Aim for 7 minutes 15 seconds including the demonstration. Reserve the remainder of the ten-minute slot for questions. Each speaker should describe her own contribution in her own words.

| Time | Slides | Speaker | Handoff |
| --- | --- | --- | --- |
| 0:00–1:35 | 1–3 | Tajra | Introduce the data and exclusions. Why might two similar distances have different fares? |
| 1:35–2:55 | 4–5 | Vanesa | Compare hourly demand and duration. Could the trips start in different places? |
| 2:55–4:10 | 6–7 | Lamija | Show how rankings depend on counting rules and direction. Can we hold both endpoints fixed? |
| 4:10–5:35 | 8–9 | Tajra | Explain the 73 matched groups and limited coverage. |
| 5:35–6:30 | 10 | Lamija | Demonstrate the GUI and explain why the same price can trigger different flags. |
| 6:30–7:15 | 11 | Tajra | State the practical takeaway, limits and next study. |

The talk ends with the taxi on slide 11. Slide 12 is a hidden Python appendix for questions. In PowerPoint Slide Show, type 12 and press Enter to open it if asked. The slides use manual advances so each speaker can control the pace.

## Slide 10

[Download the offline GUI demo](GUI.mp4?raw=true). This silent 55-second walkthrough uses an edited sequence of screen captures from the public app with instructions alongside each view. Click the video in PowerPoint Slide Show. Keep the MP4 open in a separate player in case your version of Impress does not play embedded media. The PDF shows the poster and the QR link.

| Seconds | Narration |
| --- | --- |
| 0–11 | Compare weekday fares by card and cash. The later group still pays more. |
| 11–25 | Compare pickup counts, check the leading zone and read the drop-off map. |
| 25–33 | Read the hourly speed scatter and the card tip heatmap. |
| 33–42 | Select Clinton East. Five matched groups remain. |
| 42–51 | Keep the price fixed at $10 per mile. Only the longer distance band triggers a review. |
| 51–55 | Open Evidence for the sensitivity checks. |

## Likely questions

- **Why $4.90 and $6.30?** The first subtracts two pooled medians. The second takes the median of within-group differences and gives each qualifying group one vote.
- **Is the time effect causal?** Street paths and passengers may differ. Only 1,752 of 26,624 later trips qualify. The result describes observed groups.
- **Could one route dominate?** Removing each of the 52 ordered pairs in turn leaves the median fare gap at $6.30. This check addresses dependence on one pair, not selection into matching.
- **Is a flagged ride wrong?** The review threshold depends on distance and payment. A flag warrants inspection. It cannot establish a recording error.
- **Why only card tipping?** The taxi records do not measure cash tips reliably.
