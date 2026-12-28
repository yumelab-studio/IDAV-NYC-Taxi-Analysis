#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
# A second editor connection must not start another server or rebuild.
if [ "${1:-}" != "serve" ]; then
    nohup flock -n /tmp/idav-dashboard.lock bash "$0" serve </dev/null >>/tmp/idav-dashboard.log 2>&1 &
    echo "NYC Yellow Taxi · open port 8501 once Streamlit starts"
    exit 0
fi
export IDAV_BROWSER=1
if [ ! -d data/v1 ]; then
    echo preparing >/tmp/idav-status
    (python src/rebuild_local.py >/tmp/idav-data.log 2>&1 || echo failed >/tmp/idav-status) &
fi
exec python -m streamlit run dashboard/app.py --server.headless=true --server.address=0.0.0.0 --server.port=8501 --browser.gatherUsageStats=false
