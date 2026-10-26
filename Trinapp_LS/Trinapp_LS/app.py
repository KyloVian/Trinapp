"""Trinapp Home page, including its header and configurable widget layout."""

import base64
from datetime import date
from pathlib import Path

import streamlit as st

from utils import setup
from widgets import render_layout

# Home layout: one line per row, one entry per card. An entry is a widget name (a file
# in widgets/) or (name, relative width). To add a block, see widgets/_template.py.
LAYOUT = [
    [("semester", 3), ("today", 2)],
]

LOGO = Path(__file__).parent / "assets" / "logo.png"
STYLE = """
<style>
.stMainBlockContainer { max-width: 1400px; }
.tr-header { display: flex; align-items: center; gap: 20px; margin: 4px 0 10px; }
/* The logo's left edge is white: a ring and a soft shadow keep the circle visible on a white page. */
.tr-header img {
    width: 84px; height: 84px; border-radius: 50%;
    box-shadow: 0 0 0 1px rgba(0, 0, 0, .12), 0 8px 22px rgba(0, 0, 0, .16);
}
.tr-header h1 { font-size: 3rem; font-weight: 800; letter-spacing: -.03em; line-height: 1.05; margin: 0; padding: 0; }
.tr-header p { margin: 4px 0 0; font-size: 1.05rem; opacity: .6; }
</style>
"""


@st.cache_data
def logo_data_uri():
    """Return the logo image as a cached base64 data URI for the page header."""
    return "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()


setup("Home")
today = date.today()
st.html(STYLE)
st.html(f"""
<div class="tr-header">
  <img src="{logo_data_uri()}" alt="Trinapp logo">
  <div><h1>Trinapp</h1><p>{today:%A} {today.day} {today:%B %Y}</p></div>
</div>
""")
render_layout(LAYOUT)
