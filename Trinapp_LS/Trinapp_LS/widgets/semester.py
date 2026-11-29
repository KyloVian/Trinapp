"""Home widget: semester progress bar (spec 3.1)."""

from datetime import date

import streamlit as st

import data
from utils import GRADES_PAGE

TITLE = "Semester progress"
PAGE = GRADES_PAGE
LINK_LABEL = "Grades & Progress"
EMPTY_TEXT = "Set your semester start and end dates in Grades & Progress to follow your progress."
CSS = """
.tr-progress-top { display: flex; align-items: baseline; justify-content: space-between; margin-top: 6px; }
.tr-percent { font-size: 3rem; font-weight: 800; letter-spacing: -.03em; line-height: 1; }
.tr-status { font-size: 1.05rem; opacity: .7; }
.tr-track { height: 14px; margin: 18px 0 10px; border-radius: 999px; background: rgba(127, 127, 127, .16); overflow: hidden; }
/* The gradient spans the whole track, so its colours appear as the semester goes by. */
.tr-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #2350C8, #E4473B 55%, #F6A33B) left / 100% 100% no-repeat; }
.tr-dates { display: flex; justify-content: space-between; font-size: .85rem; opacity: .55; }
"""


def short_date(day):
    """Format a date compactly for the progress widget."""
    return f"{day.day} {day:%b %Y}"


def render():
    """Render the progress of the semester saved in Grades & Progress (or of the demo semester)."""
    draw(*data.get_semester())


def draw(start, end, empty_text=EMPTY_TEXT):
    """Render progress between two dates, its status and the date range.

    Also used by the Grades & Progress page to preview the saved dates.
    """
    today = date.today()
    progress = data.semester_progress(start, end, today)
    if progress is None:
        st.html(f'<p class="tr-empty">{empty_text}</p>')
        return
    ratio, days_left = progress
    if today < start:
        status = f"Starts on {short_date(start)}"
    elif today > end:
        status = "Semester finished"
    else:
        status = f"{days_left} day{'' if days_left == 1 else 's'} left"
    percent = round(ratio * 100)
    fill_size = f"{100 / ratio:.2f}%" if ratio else "100%"
    st.html(f"""
    <div class="tr-progress-top"><span class="tr-percent">{percent}%</span><span class="tr-status">{status}</span></div>
    <div class="tr-track" role="progressbar" aria-label="Semester progress"
         aria-valuemin="0" aria-valuemax="100" aria-valuenow="{percent}">
      <div class="tr-fill" style="width: {ratio * 100:.2f}%; background-size: {fill_size} 100%"></div>
    </div>
    <div class="tr-dates"><span>{short_date(start)}</span><span>{short_date(end)}</span></div>
    """)