"""Dashboard-only palette. Leave paper figures and report exports intact."""
import streamlit as st

GOLD = "#FFCA32"
BLUE = "#65C8FF"
PANEL = "#112743"
TEXT = "#EAF3FF"
GRID = "#2B4563"
SCALE = [[0, "#203D62"], [.42, "#307FBE"], [.75, "#75D0F5"], [1, GOLD]]


def night_chart(fig, **kwargs):
    fig.update_layout(template="plotly_dark", paper_bgcolor=PANEL, plot_bgcolor=PANEL,
                      font_color=TEXT, title_font_color=TEXT,
                      legend_bgcolor="rgba(0,0,0,0)", hoverlabel=dict(bgcolor="#071426", font_color=TEXT))
    for update in (fig.update_xaxes, fig.update_yaxes):
        update(gridcolor=GRID, zerolinecolor=GRID, color=TEXT)
    fig.update_annotations(font_color=TEXT)
    colors = {"#006e70": BLUE, "#187b76": BLUE, "#ad4a18": GOLD}
    for trace in fig.data:
        if trace.type in ("choroplethmap", "scattermap"):
            # Local background layer keeps the map independent of outside tile servers.
            fig.layout.map.style = {"version": 8, "sources": {}, "layers": [
                {"id": "water", "type": "background", "paint": {"background-color": "#08192F"}}]}
            if trace.type == "scattermap":
                trace.line.color = BLUE
                trace.marker.color = [BLUE, GOLD]
            elif trace.showscale is False:
                trace.colorscale = [[0, "#1E3857"], [1, "#1E3857"]]
                trace.marker.line.color = "#486788"
            else:
                trace.colorscale = [[0, "#223D60"], [.05, "#2F6FA8"], [.3, BLUE], [1, GOLD]]
                trace.marker.line.color = "#0B1A2C"
        elif trace.type == "heatmap":
            trace.colorscale = SCALE
        elif trace.type in ("scatter", "scattergl", "bar"):
            for item in [trace.marker, getattr(trace, "line", None)]:
                if item is not None and isinstance(item.color, str):
                    item.color = colors.get(item.color.lower(), item.color)
    st.plotly_chart(fig, **kwargs)
