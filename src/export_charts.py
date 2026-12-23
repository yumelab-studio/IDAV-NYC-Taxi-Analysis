"""Rebuild the chart gallery from committed CSV summaries.

Install Playwright and Chromium for the optional PNG export. The dashboard
itself only requires the root requirements file.
"""
from pathlib import Path
import os
import plotly.io as pio
from plotly.offline import get_plotlyjs
from playwright.sync_api import sync_playwright

import rq1_rq3_figures as time
import rq4_rq5_figures as money

ROOT = Path(__file__).resolve().parents[1]
CHARTS = [
    ('07_trips_by_hour_daytype', '07_rq1_figure_01_trips_by_hour', time.plot_trips_by_hour),
    ('07_trips_by_weekday_hour', '07_rq1_figure_02_weekday_hour_heatmap', time.plot_weekday_hour_heatmap),
    ('07_daily_trips', '07_rq1_figure_03_daily_trips', time.plot_daily_trips),
    ('08_speed_duration_by_hour', '08_rq3_figure_01_speed_by_hour', time.plot_speed_by_hour),
    ('08_duration_2_to_3_miles_by_hour', '08_rq3_figure_02_duration_2_to_3_miles', time.plot_duration_by_hour),
    ('08_zone_speed_by_period', '08_rq3_figure_03_zone_speed', time.plot_zone_speeds),
    ('08_hourly_trips_and_speed', '08_rq3_figure_04_trips_and_speed', time.plot_trips_vs_speed),
    ('04_median_fares_by_distance', '04_rq4_figure_01_median_metered_fare', money.plot_median_metered_fare),
    ('04_median_fare_per_mile_by_distance', '04_rq4_figure_02_fare_per_mile', money.plot_metered_fare_per_mile),
    ('04_recorded_card_tip_by_distance_and_hour', '04_rq4_figure_03_recorded_card_tips_heatmap', money.plot_recorded_card_tips_heatmap),
    ('05_review_flags_by_month', '05_rq5_figure_01_review_flags_by_month', money.plot_review_flags_by_month),
    ('05_rq5_hour_distance_patterns', '05_rq5_figure_02_outliers_by_hour_distance', money.plot_iqr_outliers_by_hour_distance),
]


def export():
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
        page = browser.new_page(viewport={'width': 1120, 'height': 760}, device_scale_factor=1.35)
        page.set_content('<body style="margin:0"><div id="chart"></div></body>')
        page.add_script_tag(content=get_plotlyjs())
        for source, stem, plot in CHARTS:
            fig = plot(ROOT / 'report/tables' / (source + '.csv'))
            if stem.startswith(('04_', '05_')):
                fig.write_html(ROOT / 'report/figures' / (stem + '.html'),
                               include_plotlyjs='cdn', div_id='chart-' + stem)
            page.evaluate("""async json => {
                const node = document.getElementById('chart');
                Plotly.purge(node);
                node.style.height = JSON.parse(json).layout.height + 'px';
                await Plotly.newPlot(node, JSON.parse(json), {staticPlot: true});
            }""", pio.to_json(fig))
            page.locator('#chart').screenshot(path=ROOT / 'images' / (stem + '.png'))
        browser.close()


if __name__ == '__main__':
    export()
