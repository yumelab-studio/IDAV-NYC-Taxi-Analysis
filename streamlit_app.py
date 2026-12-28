"""Hosted entry point. Use the same dashboard and verified inputs as Codespaces."""
import os
from pathlib import Path
import runpy
import subprocess
import sys
from threading import Thread

import streamlit as st

ROOT = Path(__file__).resolve().parent


@st.cache_resource(show_spinner=False)
def prepare_data():
    if (ROOT / "data/v1").exists():
        return None
    Path("/tmp/idav-status").write_text("preparing")

    def rebuild():
        try:
            subprocess.run([sys.executable, "src/rebuild_local.py"], cwd=ROOT, check=True)
        except (OSError, subprocess.CalledProcessError):
            Path("/tmp/idav-status").write_text("failed")

    worker = Thread(target=rebuild, daemon=True)
    worker.start()
    return worker


prepare_data()
os.environ["IDAV_BROWSER"] = "1"
runpy.run_path(str(ROOT / "dashboard/app.py"), run_name="__main__")
