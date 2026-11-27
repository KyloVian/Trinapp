"""Calendar page and reusable FullCalendar component for Trinapp LS.

The component keeps its editable state in Streamlit's session state and can
optionally synchronize changes through callbacks supplied by the host app.
"""

from copy import deepcopy
from datetime import datetime, time, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo
import logging

import streamlit as st
from streamlit_calendar import calendar

TIME_ZONE = ZoneInfo("Europe/Paris")  # Convert incoming UTC dates to the local calendar time zone.


def parse_date(value):
    """Convert an ISO date or timestamp to Paris time, preserving date-only values."""
    date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return date.astimezone(TIME_ZONE).replace(tzinfo=None) if date.tzinfo else date


def build_event(original, title, start, end, all_day, color, description):
    """Validate event fields and prepare a FullCalendar event with an exclusive end."""
    if not title.strip():
        raise ValueError("Enter a title for your event.")
    if end <= start:
        raise ValueError("The end must be after the start.")
    return {
        **original,  # Preserve fields added by the rest of the project.
        "id": original.get("id") or str(uuid4()), "title": title.strip(),
        "start": start.date().isoformat() if all_day else start.isoformat(),
        "end": end.date().isoformat() if all_day else end.isoformat(),
        "allDay": all_day, "color": color, "backgroundColor": color,
        "borderColor": color, "textColor": "#FFFFFF",
        "extendedProps": {**original.get("extendedProps", {}), "description": description.strip()},
    }


def render_calendar(events=None, save_events=None, user_id="session", key="calendar",
                       focus_event=None, sync=False, read_only=False):
    """Render the calendar and return a copy of this user's events.

    Args:
        events: Initial FullCalendar events, loaded on the first call.
        save_events: Optional callback that receives the updated list after a change.
        user_id: User identifier provided by the host app; this component
            does not implement authentication.
        key: Unique key when multiple calendars are displayed in one app.
        focus_event: Event identifier to open when navigating from another page.
        sync: Reload shared events when another component has changed them.
        read_only: Disable editing controls and show event details only.
    """
    # Give each calendar/user pair independent state and widget keys.
    prefix = f"calendar:{key!r}:{user_id!r}"
    state = st.session_state.setdefault(prefix, {
        "events": deepcopy(events or []), "revision": 0, "view": {},
    })
    # Discard stale drafts when this calendar receives newer shared data.
    if sync and events is not None and state["events"] != events:
        state["events"] = deepcopy(events)
        state.pop("draft", None)
        state.pop("confirm_delete", None)
        state["revision"] += 1
    # Open an event in the day view when another page requests focus.
    if focus_event is not None:
        target = next((e for e in state["events"] if str(e["id"]) == str(focus_event)), None)
        if target:
            state["draft"] = deepcopy(target)
            state["view"] = {"initialView": "timeGridDay", "initialDate": parse_date(target["start"]).date().isoformat()}
            state["revision"] += 1
        else:
            st.warning("This event is no longer available in the calendar.")

    def close():
        # Also close the form when it is dismissed with Escape or the close button.
        state.pop("draft", None)
        state.pop("confirm_delete", None)
        state["revision"] += 1  # Allow the same calendar slot to be selected again.

    def persist(updated_events):
        """Persist changes first, then update the local session state."""
        try:
            if save_events is not None:
                save_events(deepcopy(updated_events))  # The host app owns the underlying storage.
        except Exception:
            logging.getLogger(__name__).exception("Calendar save failed")
            st.error("Saving failed. Your changes have not been applied.")
            return False
        state["events"] = updated_events  # Update the session only after persistence succeeds.
        return True

    @st.dialog("Event", width="large", on_dismiss=close)
    def edit_event():
        """Show the selected event form or its read-only details."""
        e = state["draft"]
        start = parse_date(e["start"])
        initial_all_day = e.get("allDay", False)
        duration = timedelta(days=1) if initial_all_day else timedelta(hours=1)
        end = parse_date(e["end"]) if e.get("end") else start + duration
        last_day = (end - timedelta(days=1)).date() if initial_all_day else end.date()
        # A new revision prevents Streamlit from reusing stale widget values.
        fields = f"{prefix}:form:{state['revision']}"
        if read_only:
            st.subheader(e.get("title", "Event"))
            st.write("All day" if initial_all_day else f"{start:%d/%m/%Y %H:%M} – {end:%d/%m/%Y %H:%M}")
            st.write(e.get("extendedProps", {}).get("description", ""))
            st.info("Demo data is read-only. Turn off Demo data to edit your calendar.")
            if st.button("Close", key=f"{fields}:close"):
                close()
                st.rerun()
            return
        st.caption("Edit this event" if e.get("id") else "Add a new event to your calendar")
        title = st.text_input("Title", value=e.get("title", ""), placeholder="e.g. Python revision", key=f"{fields}:title")
        all_day = st.toggle("All day", value=initial_all_day, key=f"{fields}:all_day")
        left, right = st.columns(2)
        start_date = left.date_input("Start date", value=start.date(), format="DD/MM/YYYY", key=f"{fields}:start_date")
        end_date = right.date_input("End date", value=last_day, format="DD/MM/YYYY", key=f"{fields}:end_date")
        if not all_day:  # Hide time inputs for all-day events.
            start_time = left.time_input("Start time", value=time(9) if initial_all_day else start.time(), step=900, key=f"{fields}:start_time")
            end_time = right.time_input("End time", value=time(10) if initial_all_day else end.time(), step=900, key=f"{fields}:end_time")
        else:
            start_time = end_time = time.min
            st.caption("Start and end dates are included.")
        color = st.color_picker("Event color", value=e.get("backgroundColor") or e.get("color") or "#357565", key=f"{fields}:color")
        description = st.text_area("Description", value=e.get("extendedProps", {}).get("description", ""), placeholder="Location, link or useful details…", height=90, key=f"{fields}:description")
        st.divider()
        save_column, cancel_column, delete_column = st.columns([2, 1, 1])
        if save_column.button("Save", type="primary", use_container_width=True, key=f"{fields}:save_column"):
            try:
                if start_date is None or end_date is None or start_time is None or end_time is None:
                    raise ValueError("Enter the event dates and times.")
                new_event = build_event(
                    e, title, datetime.combine(start_date, start_time),
                    datetime.combine(end_date, end_time) + (timedelta(days=1) if all_day else timedelta()),
                    all_day, color, description,
                )
            except ValueError as error:
                st.warning(str(error))
            else:
                updated_events = [item for item in state["events"] if item["id"] != new_event["id"]] + [new_event]
                if persist(updated_events):
                    close()
                    st.rerun()  # Close the dialog and refresh the calendar.
        if cancel_column.button("Cancel", use_container_width=True, key=f"{fields}:cancel_column"):
            close()
            st.rerun()
        if e.get("id") and delete_column.button("Delete", use_container_width=True, key=f"{fields}:delete_column"):
            state["confirm_delete"] = True
        if state.get("confirm_delete"):
            st.warning("Permanently delete this event?")
            confirm_column, keep_column = st.columns(2)
            if confirm_column.button("Yes, delete", type="primary", key=f"{fields}:confirm_column"):
                if persist([item for item in state["events"] if item["id"] != e["id"]]):
                    close()
                    st.rerun()
            if keep_column.button("Keep event", key=f"{fields}:keep_column"):
                state.pop("confirm_delete", None)
                st.rerun(scope="fragment")

    title, add_column = st.columns([3, 1])
    title.title("Calendar")
    title.caption("Your days, at a glance.")
    if add_column.button("＋ New event", type="primary", use_container_width=True, disabled=read_only, key=f"{prefix}:add_column"):
        event_start = (datetime.now(TIME_ZONE) + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0, tzinfo=None)
        state["draft"] = {"start": event_start.isoformat(), "allDay": False}
        state.pop("confirm_delete", None)
    if read_only:
        st.info("Demo data is read-only. Turn off Demo data to edit your calendar.")
    else:
        st.caption("Click to create · Select a time range · Drag an event to move it")
    options = {
        "locale": "en", "firstDay": 1, "timeZone": "local", "initialView": "dayGridMonth",
        "buttonText": {"today": "Today", "month": "Month", "week": "Week", "day": "Day", "list": "List"},
        "buttonHints": {"prev": "Previous period", "next": "Next period", "today": "Go to today"},
        "allDayText": "All day", "noEventsText": "No events in this period.",
        "headerToolbar": {"left": "prev,next today", "center": "title", "right": "dayGridMonth,timeGridWeek,timeGridDay,listWeek"},
        "editable": not read_only, "selectable": not read_only, "selectMirror": True, "eventResizableFromStart": True,
        "dayMaxEvents": 3, "moreLinkText": "more", "nowIndicator": True,
        "height": 650, "expandRows": True, "fixedWeekCount": False,
        "slotMinTime": "00:00:00", "slotMaxTime": "24:00:00", "scrollTime": "08:00:00",
        "slotDuration": "00:30:00", "snapDuration": "00:15:00",
        "eventTimeFormat": {"hour": "2-digit", "minute": "2-digit", "hour12": False},
        "slotLabelFormat": {"hour": "2-digit", "minute": "2-digit", "hour12": False},
        **state["view"],
    }
    # Read-only calendars only need event selection; editable ones handle all mutations.
    action = calendar(events=state["events"], options=options,
                      callbacks=["eventClick"] if read_only else ["dateClick", "select", "eventClick", "eventChange"], key=f"{prefix}:{state['revision']}")
    if action.get("callback"):
        callback_type = action["callback"]
        payload = action[callback_type]
        view = payload.get("view", {})
        if view.get("type") and view.get("currentStart"):
            state["view"] = {"initialView": view["type"], "initialDate": parse_date(view["currentStart"]).date().isoformat()}
        state.pop("confirm_delete", None)
        if callback_type in ("dateClick", "select"):
            event_start = parse_date(payload.get("date") or payload["start"])
            state["draft"] = {"start": event_start.isoformat(), "allDay": payload["allDay"]}
            if callback_type == "select":
                state["draft"]["end"] = parse_date(payload["end"]).isoformat()
        elif callback_type == "eventClick":
            selected = payload["event"]
            original = next((item for item in state["events"] if item["id"] == selected["id"]), {})
            # Merge the rendered event with the original so host-specific fields survive.
            state["draft"] = deepcopy({**original, **selected})
        elif callback_type == "eventChange":
            updated_event = payload["event"]
            updated_events = [{**item, **updated_event} if item["id"] == updated_event["id"] else item for item in state["events"]]
            if not persist(updated_events):
                state["error"] = "The move could not be saved. The event has been restored to its original position."
            state.pop("draft", None)
        state["revision"] += 1  # Consume the callback so it is not replayed on the next click.
        st.rerun()
    if state.get("error"):
        st.error(state.pop("error"))
    if "draft" in state:
        edit_event()
    return deepcopy(state["events"])  # Prevent the host app from mutating session state.


# Connect the calendar to the shared data contract without changing Home or data.py.
import data
from utils import setup


def get_calendar_events():
    """Convert shared event records to the field names expected by FullCalendar."""
    return [
        {**e, "allDay": e["all_day"], "extendedProps": {"description": e.get("description", "")}}
        for e in data.list_events()
    ]


def save_calendar_events(updated_events):
    """Store FullCalendar events using the seven fields expected by Trinapp LS."""
    if data.demo_enabled():
        raise ValueError("Demo data is read-only.")
    st.session_state["events"] = [{
        "id": e["id"], "title": e["title"],
        "start": parse_date(e["start"]).date().isoformat() if e["allDay"] else parse_date(e["start"]).isoformat(),
        "end": ((parse_date(e["end"]).date().isoformat() if e["allDay"] else parse_date(e["end"]).isoformat()) if e.get("end") else None),
        "all_day": e["allDay"],
        "color": data.safe_color(e.get("backgroundColor") or e.get("color")),
        "description": e.get("extendedProps", {}).get("description", ""),
    } for e in updated_events]


setup("Calendar")
render_calendar(
    events=get_calendar_events(),
    save_events=save_calendar_events,
    key="trinapp-demo" if data.demo_enabled() else "trinapp",
    focus_event=st.session_state.pop("calendar_focus", None),
    sync=True,
    read_only=data.demo_enabled(),
)
