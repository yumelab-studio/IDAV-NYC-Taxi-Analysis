"""Print-ready figure using a single cohort across panels."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parents[1]
t = pd.read_csv(root / "report/tables/10_weekday_fare_duration.csv")
card = t[t.payment_type == 1].set_index("pickup_hour")
ink, muted = "#142F45", "#435F72"
fig, axes = plt.subplots(2, 1, figsize=(10, 6.6), sharex=True)
fig.subplots_adjust(left=.10, right=.95, top=.77, bottom=.19, hspace=.29)
fig.text(.055,.94,"NYC   /   YELLOW TAXI                                      MAY – JUNE 2025     •     RQ3 + RQ4", color="#006E70", weight="bold", fontsize=11)
fig.text(.055,.865,"Similar distances, longer trips and higher fares by 11 am",color=ink,fontsize=18,weight="bold")
fig.text(.055,.815,"Weekday credit card trips  •  Standard rate  •  2 to under 3 miles  •  New York pickup time", color=muted,fontsize=11)
for ax, field, label, color, high in zip(axes, ["minutes","fare_usd"],["Median duration (min)","Median meter fare (USD)"],["#00746F","#AD4A18"],[26,25]):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=muted, pad=8)
    ax.set_ylim(0,high)
    ax.set_yticks([0,10,20])
    ax.set_xlim(-.3,23.3)
    ax.set_xticks([0,3,5,8,11,14,17,20,23], [f"{h:02d}:00" for h in [0,3,5,8,11,14,17,20,23]])
    ax.grid(axis="y",color="#DFE8EB",linewidth=.8)
    ax.set_title(label,loc="left",color=ink,fontsize=11,weight="bold",pad=4)
    ax.plot(card.index,card[field],color=color,lw=2.8)
    for hour in [5,11]:
        y=card.loc[hour,field]
        ax.vlines(hour,0,y,color=color,ls=":",lw=1)
        ax.scatter(hour,y,color=color,s=64,edgecolor="white",zorder=4)
        ax.text(hour,y+2.1,f"{y:.1f} min" if field=="minutes" else f"${y:.2f}",color=color,ha="center",weight="bold",fontsize=11)
fig.text(.055,.07,"05:00   2,147 records  /  2.44 mi median                         11:00   26,624 records  /  2.38 mi median",color=ink,fontsize=10,weight="bold")
fig.text(.055,.027,"NYC TLC  •  Positive fare and total, motion checks passed. Routes can vary across hours.",color=muted,fontsize=9)
fig.savefig(root / "images/10_fare_duration.png",dpi=200)

s = pd.read_csv(root / "report/tables/10_pickup_sensitivity.csv").head(2)
fig, ax = plt.subplots(figsize=(9, 4.7))
fig.subplots_adjust(left=.335,right=.84,top=.66,bottom=.27)
fig.text(.05,.91,"NYC   /   YELLOW TAXI                                  MAY – JUNE 2025     •     RQ2 + RQ5",weight="bold",color="#006E70",fontsize=10)
fig.text(.05,.80,"Which zone leads depends on how we count",weight="bold",color=ink,fontsize=18)
for idx, row in s.iterrows():
    vals = [row.pickups, row.exclude_negative_in_offset_pairs]
    color = ["#AD4A18","#00746F"][idx]
    ax.plot([0,1],vals,marker="o",lw=3,color=color,ms=8)
    for x,y in enumerate(vals):
        dy = (10 if idx==0 else -10) if x==0 else 0
        text = f"{row.Zone}   {y:,}" if x==0 else f"{y:,}"
        ax.annotate(text,(x,y),xytext=(-10 if x==0 else 10,dy),textcoords="offset points",va="center",ha="right" if x==0 else "left",color=color,weight="bold")
ax.set_ylim(352000,384000)
ax.set_xlim(-.02,1.02)
ax.set_xticks([0,1],["All pickup records","Offset pairs screened"])
ax.set_yticks([])
ax.tick_params(length=0,colors=ink)
ax.spines[:].set_visible(False)
fig.text(.05,.10,"The screen omits the negative entry in 135,195 opposite-sign pairs with near-zero net fares.",color=muted,fontsize=10)
fig.text(.05,.045,"NYC TLC  •  Matched on vendor, timestamps, zones and distance. The match cannot prove a unique ride.",color=muted,fontsize=9)
fig.savefig(root / "images/10_zone_sensitivity.png",dpi=180)
