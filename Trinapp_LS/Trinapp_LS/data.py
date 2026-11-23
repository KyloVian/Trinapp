"""Data access for Trinapp.

Everything lives in st.session_state for now. When the database (S06) is ready,
only this module has to change: pages go through these functions, never through
st.session_state directly.

Home reads data written by other blocks through this contract:
- st.session_state["settings"]: {"semester_start": date, "semester_end": date} (Settings, 3.6),
  written by save_semester()
- st.session_state["events"]: list of events following the spec's `events` table (Calendar, 3.2):
  {"id", "title", "start", "end", "all_day", "color", "description"}, with ISO 8601 dates
- st.session_state["calendar_focus"]: id of the event clicked on Home, for Calendar to open it
Data access for the Home page: semester dates and events.

Purpose: pages call the functions of this module and never read st.session_state
directly. When the data moves to the database, only this module has to change.

For now everything lives in st.session_state, so it is lost when the page is
reloaded. Home reads data written by the other blocks through this contract:
- "settings": {"semester_start": date, "semester_end": date} (written by Settings)
- "events": list of events with id, title, start, end, all_day, color and
  description, using ISO 8601 dates (written by Calendar)
- "calendar_focus": id of the event clicked on Home, for Calendar to open it

Main functions:
- get_semester(): returns (start, end), or (None, None) if not set in Settings.
- list_events() and events_on(day): all events, or the events of one day
  (all-day first, then by start time).
- semester_progress(start, end, today): returns (elapsed share between 0 and 1,
  days left), or None if the dates are unusable.
- occurs_on(event, day): tells whether an event happens on a given day.
- time_label(event): readable time such as "08:15 - 09:45" or "All day".
- safe_color(value): accepts only #RRGGBB colors, since they go into the page's CSS.
- demo_enabled(): tells whether the "Demo data" switch is on (fake dates and events).

Planned change: store settings and events per user with db.get_user_data and
db.set_user_data, keeping the same function names. This needs the user to be
logged in (auth.require_login).
"""

import re
from datetime import date, datetime, time, timedelta

import streamlit as st

DEFAULT_COLOR = "#2F5D62"
_HEX_COLOR = re.compile(r"#[0-9A-Fa-f]{6}")



def get_semester():
    """Return (start, end) dates, or (None, None) if they were not set in Settings."""
    if demo_enabled():
        today = date.today()
        return today - timedelta(days=45), today + timedelta(days=75)
    return get_saved_semester()


def get_saved_semester():
    """Return the (start, end) dates saved in Settings, ignoring demo mode."""
    settings = st.session_state.get("settings", {})
    return settings.get("semester_start"), settings.get("semester_end")


def save_semester(start, end):
    """Store the semester dates read by the Home progress bar.

    Raises ValueError with a message for the user when the range is unusable.
    """
    if not start or not end:
        raise ValueError("Pick both a start and an end date.")
    if end <= start:
        raise ValueError("The end date must come after the start date.")
    settings = st.session_state.setdefault("settings", {})
    settings["semester_start"], settings["semester_end"] = start, end


def list_events():
    """Return the stored events or sample events when demo mode is enabled."""
    if demo_enabled():
        return _demo_events()
    return st.session_state.get("events", [])


def events_on(day):
    """Events happening on `day`: all-day ones first, then by start time."""
    found = [e for e in list_events() if occurs_on(e, day)]
    return sorted(found, key=lambda e: (not e["all_day"], e["start"]))


def semester_progress(start, end, today):
    """Return (elapsed share between 0 and 1, days left), or None if the dates are unusable.

    Spec formula: (today - start) / (end - start), clamped between 0 and 100 %.
    """
    if not start or not end or end <= start:
        return None
    ratio = (today - start).days / (end - start).days
    return min(max(ratio, 0.0), 1.0), max((end - today).days, 0)


def occurs_on(event, day):
    """Check whether an event overlaps a date, respecting exclusive end dates."""
    start = datetime.fromisoformat(event["start"])
    end = datetime.fromisoformat(event["end"]) if event.get("end") else start
    last = end.date()
    # FullCalendar convention: an end exactly at midnight (all-day events) is exclusive.
    if end.date() > start.date() and end.time() == time.min:
        last -= timedelta(days=1)
    return start.date() <= day <= last


def time_label(event, all_day_label="All day"):
    """Format an event's time range for display in the Home widget."""
    if event["all_day"]:
        return all_day_label
    start = datetime.fromisoformat(event["start"])
    if not event.get("end"):
        return f"{start:%H:%M}"
    return f"{start:%H:%M} – {datetime.fromisoformat(event['end']):%H:%M}"


def safe_color(value):
    """Only plain #RRGGBB colours are allowed, since they are injected into the page's CSS."""
    return value if isinstance(value, str) and _HEX_COLOR.fullmatch(value) else DEFAULT_COLOR


def demo_enabled():
    """Return whether the user has enabled the sample-data mode."""
    return st.session_state.get("demo", False)


def _demo_events():
    """Sample events for today, shown only while "Demo data" is switched on."""
    today = date.today()

    def at(hour, minute=0):
        return datetime.combine(today, time(hour, minute)).isoformat()

    return [
        {"id": "demo-1", "title": "Control systems lab", "start": at(8, 15), "end": at(9, 45),
         "all_day": False, "color": "#2350C8", "description": ""},
        {"id": "demo-2", "title": "Group project meeting", "start": at(13), "end": at(14),
         "all_day": False, "color": "#E4473B", "description": ""},
        {"id": "demo-3", "title": "Exam registration deadline", "start": today.isoformat(), "end": None,
         "all_day": True, "color": "#F6A33B", "description": ""},
    ]

def _demo_grades():
    """Sample grades, shown only while "Demo data" is switched on (all out of 20)."""
    return [
        {"course": "Mathematik",    "grade": 16.2, "weight": 1.0, "semester": 1},
        {"course": "Mechanik",     "grade": 13.2, "weight": 1.0, "semester": 1},
        {"course": "Engineering",     "grade": 13.1,  "weight": 1.0, "semester": 1},
        {"course": "Elektrotechnik",        "grade": 16.8, "weight": 1.0, "semester": 1},
        {"course": "Informatik",        "grade": 16.4, "weight": 1.0, "semester": 1},
        {"course": "Kommunikation",  "grade": 15.2, "weight": 1.0, "semester": 1},
        {"course": "Deutsch",  "grade": 20.0, "weight": 0.0, "semester": 1},
        {"course": "Mathematik 2",  "grade": 16.3,  "weight": 1.0, "semester": 2},
        {"course": "Physik",  "grade": 14.2, "weight": 1.0, "semester": 2},
        {"course": "Mechanik 2",  "grade": 15.9, "weight": 1.0, "semester": 2},
        {"course": "Elektrotechnik 2",  "grade": 18.0, "weight": 1.0, "semester": 2},
        {"course": "Kommunikation 2",      "grade": 18.0, "weight": 1.0, "semester": 2},
        {"course": "Deutsch 2",      "grade": 20.0, "weight": 0.0, "semester": 2},
    ]


def active_grades():
    """Demo grades while sample-data mode is on, otherwise the user's real grades."""
    return _demo_grades() if demo_enabled() else st.session_state.grades