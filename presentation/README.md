# NYC Yellow Taxi · Team presentation

[PowerPoint](NYC_Yellow_Taxi.pptx?raw=true) · [Slides for projection](NYC_Yellow_Taxi.pdf) · [Live GUI](https://idav-nyc-yellow-taxi.streamlit.app/) · [Study](../report/IDAV_NYC_Yellow_Taxi.pdf)

![NYC Yellow Taxi presentation with thirteen main slides and a Python appendix](preview.jpg)

## Present offline

[Download Present.html](Present.html?raw=true) and open it in Chrome or Edge. It contains all slides and the video. Press **F** for fullscreen. Advance with the arrow keys or Space. Press **End** for questions or **P** for the Python appendix. The video on slide 11 starts muted and has playback controls. Use the PowerPoint file for speaker notes and editable charts. The PowerPoint transitions use Morph with a fade fallback.

## Rehearsal

Allow 7 minutes 25 seconds including the demo. Leave the rest of the ten-minute slot for questions.

| Time | Slides | Speaker | Story |
| --- | --- | --- | --- |
| 0:00–1:05 | 1–3 | Tajra | What would a rider budget for a later trip? The initial $4.90 difference may reflect different routes. |
| 1:05–1:45 | 4 | Tajra | Which records support a time comparison? |
| 1:45–3:05 | 5–6 | Vanesa | Pickup counts cannot tell us how long a ride took. Compare durations within one distance range. |
| 3:05–4:20 | 7–8 | Lamija | Explain why direction matters and how Python joins comparable trips. Focus on the logic. |
| 4:20–5:45 | 9–10 | Tajra | Work through one route, then show what holds across all 73 groups. |
| 5:45–6:40 | 11 | Lamija | Show how to explore the findings. |
| 6:40–7:25 | 12–13 | Tajra | Return to the passenger, explain limited coverage and invite questions. |

Slide 14 is a hidden Python appendix. Use it only for questions.

## Slide 11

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
