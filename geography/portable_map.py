"""Render filtered taxi zones on the server for browsers without WebGL."""
from io import BytesIO
from threading import Lock

import geopandas as gpd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

_LOCK = Lock()


def render_map(features, zones=None, routes=None):
    if (zones is None) == (routes is None):
        raise ValueError('Supply exactly one of zones or routes')
    with _LOCK:
        g = gpd.GeoDataFrame.from_features(features, crs=4326).to_crs(2263).set_index('zone_id')
        fig = Figure(figsize=(10, 6), facecolor='#112743', layout='constrained')
        ax = fig.subplots()
        ax.axis('off')
        if zones is not None:
            counts = zones.set_index('zone_id').trips
            selected = g.loc[counts.index].assign(trips=counts)
            colors = LinearSegmentedColormap.from_list('taxi', [
                (0, '#223D60'), (.05, '#2F6FA8'), (.3, '#65C8FF'), (1, '#FFCA32')])
            norm = Normalize(0, max(1, counts.max()))
            selected.plot(column='trips', ax=ax, cmap=colors, norm=norm, edgecolor='#7795AF', linewidth=.35)
            bar = fig.colorbar(ax.collections[0], ax=ax, shrink=.72, format=StrMethodFormatter('{x:,.0f}'))
            bar.ax.tick_params(colors='white')
            bar.set_label('Trips', color='white')
        else:
            g.plot(ax=ax, color='#1E3857', edgecolor='#486788', linewidth=.4)
            centers = g.centroid
            top = routes.head(10)
            points = centers.loc[list(top.pickup_zone_id) + list(top.dropoff_zone_id)]
            for row in top.itertuples():
                a, b = centers[row.pickup_zone_id], centers[row.dropoff_zone_id]
                if a.equals(b):
                    ax.scatter(a.x, a.y, s=120, facecolors='none', edgecolors='#FFCA32')
                else:
                    ax.annotate('', xy=(b.x,b.y), xytext=(a.x,a.y),
                                arrowprops=dict(arrowstyle='-|>', color='#FFCA32',
                                lw=1+2*row.trips/top.trips.max(), connectionstyle='arc3,rad=.14'))
                ax.scatter(a.x, a.y, s=18, color='#65C8FF')
            x, y, u, v = points.total_bounds
            pad = max(1500, .12 * max(u-x, v-y))
            ax.set(xlim=(x-pad,u+pad), ylim=(y-pad,v+pad))
        out = BytesIO()
        fig.savefig(out, format='png', dpi=130)
        return out.getvalue()
