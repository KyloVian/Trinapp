"""Settings page (spec 3.6): semester dates used by the Home progress bar."""

import streamlit as st

import data
from utils import setup
from widgets import CARD_STYLE, semester

STYLE = """
<style>
.tr-hint { margin: 2px 0 6px; font-size: .95rem; opacity: .65; }
</style>
"""

setup("Settings")
st.html(CARD_STYLE)
st.html(f"<style>{semester.CSS}</style>")
st.html(STYLE)
st.title("Settings")

if data.demo_enabled():
    st.info(
        "Demo data is on, so Home shows sample dates instead of yours. "
        "Turn it off in the menu to use the dates saved here.",
        icon=":material/info:",
    )

start, end = data.get_saved_semester()
form_col, preview_col = st.columns([3, 2], gap="medium")

# --------------------------------------------------------------------------
# Semester dates
# --------------------------------------------------------------------------

with form_col, st.container(border=True, key="card_semester_dates", height="stretch"):
    st.html('<p class="tr-card-title">Semester dates</p>')
    st.html('<p class="tr-hint">The progress bar on Home runs from the first to the last day of the semester.</p>')
    with st.form("semester_dates", border=False):
        start_col, end_col = st.columns(2, gap="medium")
        new_start = start_col.date_input("Start date", value=start, format="DD/MM/YYYY")
        new_end = end_col.date_input("End date", value=end, format="DD/MM/YYYY")
        submitted = st.form_submit_button("Save dates", type="primary", icon=":material/check:")
    if submitted:
        try:
            data.save_semester(new_start, new_end)
        except ValueError as error:
            st.error(str(error), icon=":material/error:")
        else:
            start, end = new_start, new_end
            st.toast("Semester dates saved", icon=":material/check_circle:")

# --------------------------------------------------------------------------
# Preview: the same bar as on Home, drawn from the saved dates
# --------------------------------------------------------------------------

with preview_col, st.container(border=True, key="card_semester_preview", height="stretch"):
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.html('<p class="tr-card-title">Semester progress</p>', width="content")
        st.page_link("app.py", label="Home", icon=":material/arrow_forward:", icon_position="right")
    semester.draw(start, end, empty_text="Save your semester dates to see the progress bar.")
