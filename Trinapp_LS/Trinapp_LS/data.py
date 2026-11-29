"""Data access for Trinapp.

Everything lives in st.session_state for now. When the database (S06) is ready,
only this module has to change: pages go through these functions, never through
st.session_state directly.

Session state contract:
- "settings": {"semester_start": date, "semester_end": date} (written by save_semester)
- "stats_config": {"year_start", "year_end", "total_semesters", "done_semesters", "configured"}
- "grades": list of {"course": str, "grade": float, "weight": float, "semester": int}
- "events": list of {"id", "title", "start", "end", "all_day", "color", "description"} (ISO 8601)
- "calendar_focus": id of the event clicked on Home, for Calendar to open it
- "demo": bool (whether sample-data mode is active)

Planned change: store user data with db.get_user_data and db.set_user_data,
keeping the same function names (requires auth.require_login).
"""

import re
from datetime import date, datetime, time, timedelta

import streamlit as st

DEFAULT_COLOR = "#2F5D62"
_HEX_COLOR = re.compile(r"#[0-9A-Fa-f]{6}")


# ── Demo Mode ────────────────────────────────────────────────────────────────

def demo_enabled() -> bool:
    """Return whether the user has enabled sample-data mode."""
    return bool(st.session_state.get("demo", False))


# ── Semester & Curriculum Configuration ──────────────────────────────────────

def get_semester():
    """Return (start, end) dates, or (None, None) if not set in Settings."""
    if demo_enabled():
        today = date.today()
        return today - timedelta(days=45), today + timedelta(days=75)
    return get_saved_semester()


def get_saved_semester():
    """Return the (start, end) dates saved in Settings, ignoring demo mode."""
    settings = st.session_state.get("settings", {})
    return settings.get("semester_start"), settings.get("semester_end")


def save_semester(start, end):
    """Store the semester dates read by the Home and Statistics progress bars.

    Raises ValueError with a message for the user when the range is unusable.
    """
    if not start or not end:
        raise ValueError("Pick both a start and an end date.")
    if end <= start:
        raise ValueError("The end date must come after the start date.")
    settings = st.session_state.setdefault("settings", {})
    settings["semester_start"], settings["semester_end"] = start, end


def default_stats_config() -> dict:
    """Return default academic year and curriculum values."""
    today = date.today()
    ay = today.year if today.month >= 9 else today.year - 1
    saved_start, saved_end = get_saved_semester()
    return {
        "sem_start": saved_start or date(ay, 9, 1),
        "sem_end": saved_end or date(ay + 1, 1, 31),
        "year_start": date(ay, 9, 1),
        "year_end": date(ay + 1, 6, 30),
        "total_semesters": 6,
        "done_semesters": 0,
        "configured": False,
    }


def get_stats_config() -> dict:
    """Return merged curriculum/statistics configuration with defaults."""
    merged = default_stats_config()
    merged.update(st.session_state.get("stats_config", {}))
    # Always keep semester dates aligned with the shared semester source
    sem_start, sem_end = get_semester()
    if sem_start and sem_end:
        merged["sem_start"] = sem_start
        merged["sem_end"] = sem_end
    return merged


def save_stats_config(
    sem_start: date,
    sem_end: date,
    year_start: date,
    year_end: date,
    total_semesters: int,
    done_semesters: int,
):
    """Validate and store semester, academic year, and curriculum progress."""
    save_semester(sem_start, sem_end)
    if not year_start or not year_end or year_end <= year_start:
        raise ValueError("The academic year end date must come after the start date.")
    if total_semesters < 1:
        raise ValueError("Total semesters must be at least 1.")
    if not (0 <= done_semesters <= total_semesters):
        raise ValueError("Completed semesters must be between 0 and total semesters.")

    st.session_state["stats_config"] = {
        "sem_start": sem_start,
        "sem_end": sem_end,
        "year_start": year_start,
        "year_end": year_end,
        "total_semesters": int(total_semesters),
        "done_semesters": int(done_semesters),
        "configured": True,
    }


# ── Events & Calendar ────────────────────────────────────────────────────────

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
    """Return (elapsed share between 0 and 1, days left), or None if dates are unusable.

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
    """Only plain #RRGGBB colours are allowed, since they are injected into CSS."""
    if isinstance(value, str):
        cleaned = value.strip()
        if _HEX_COLOR.fullmatch(cleaned):
            return cleaned
    return DEFAULT_COLOR


def _demo_events():
    """Sample events for today, shown only while 'Demo data' is switched on."""
    today = date.today()

    def at(hour, minute=0):
        return datetime.combine(today, time(hour, minute)).isoformat()

    return [
        {
            "id": "demo-1",
            "title": "Control systems lab",
            "start": at(8, 15),
            "end": at(9, 45),
            "all_day": False,
            "color": "#2350C8",
            "description": "",
        },
        {
            "id": "demo-2",
            "title": "Group project meeting",
            "start": at(13),
            "end": at(14),
            "all_day": False,
            "color": "#E4473B",
            "description": "",
        },
        {
            "id": "demo-3",
            "title": "Exam registration deadline",
            "start": today.isoformat(),
            "end": None,
            "all_day": True,
            "color": "#F6A33B",
            "description": "",
        },
    ]


# ── Grades ───────────────────────────────────────────────────────────────────

def _demo_grades():
    """Sample grades, shown only while 'Demo data' is switched on (all out of 20)."""
    return [
        {"course": "Mathematik",       "grade": 16.2, "weight": 1.0, "semester": 1},
        {"course": "Mechanik",         "grade": 13.2, "weight": 1.0, "semester": 1},
        {"course": "Engineering",      "grade": 13.1, "weight": 1.0, "semester": 1},
        {"course": "Elektrotechnik",   "grade": 16.8, "weight": 1.0, "semester": 1},
        {"course": "Informatik",       "grade": 16.4, "weight": 1.0, "semester": 1},
        {"course": "Kommunikation",    "grade": 15.2, "weight": 1.0, "semester": 1},
        {"course": "Deutsch",          "grade": 20.0, "weight": 0.0, "semester": 1},
        {"course": "Mathematik 2",     "grade": 16.3, "weight": 1.0, "semester": 2},
        {"course": "Physik",           "grade": 14.2, "weight": 1.0, "semester": 2},
        {"course": "Mechanik 2",       "grade": 15.9, "weight": 1.0, "semester": 2},
        {"course": "Elektrotechnik 2", "grade": 18.0, "weight": 1.0, "semester": 2},
        {"course": "Kommunikation 2",  "grade": 18.0, "weight": 1.0, "semester": 2},
        {"course": "Deutsch 2",        "grade": 20.0, "weight": 0.0, "semester": 2},
    ]


def active_grades() -> list[dict]:
    """Return demo grades while sample-data mode is on, otherwise the user's real grades."""
    if demo_enabled():
        return _demo_grades()
    return st.session_state.setdefault("grades", [])


def add_grade(course: str, grade: float, weight: float = 1.0, semester_num: int = 1):
    """Append a validated grade entry to session_state."""
    name = course.strip()
    if not name:
        raise ValueError("Enter the course name.")
    if not (0.0 <= grade <= 20.0):
        raise ValueError("Grade must be between 0 and 20.")
    if weight < 0.0:
        raise ValueError("Weight cannot be negative.")
    if semester_num < 1:
        raise ValueError("Semester must be at least 1.")

    grades = st.session_state.setdefault("grades", [])
    grades.append({
        "course": name,
        "grade": float(grade),
        "weight": float(weight),
        "semester": int(semester_num),
    })


def delete_grade(index: int):
    """Remove a grade by index from the user's stored grades."""
    grades = st.session_state.setdefault("grades", [])
    if 0 <= index < len(grades):
        grades.pop(index)