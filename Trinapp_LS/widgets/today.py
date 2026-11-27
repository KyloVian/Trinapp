"""Home widget: today's events from the calendar (spec 3.1). Clicking one opens it in the calendar."""
import re
from datetime import date

import streamlit as st

import data
from utils import CALENDAR_PAGE, page_exists

TITLE = "Today"
PAGE = CALENDAR_PAGE
LINK_LABEL = "Calendar"
CSS = """
[class*="st-key-task_"] button {
    justify-content: flex-start; gap: 14px; min-height: 58px; padding: 12px 16px;
    border-radius: 12px; border: 1px solid rgba(127, 127, 127, .2); background: transparent; text-align: left;
    transition: background .15s, border-color .15s, box-shadow .15s, transform .15s;
}
[class*="st-key-task_"] button > div, [class*="st-key-task_"] button > div > span { flex: 1; justify-content: flex-start; }
[class*="st-key-task_"] button::before {
    content: ""; flex: none; width: 12px; height: 12px; border-radius: 50%; background: var(--task-color);
}
[class*="st-key-task_"] button::after { content: "→"; margin-left: auto; padding-left: 12px; opacity: .35; transition: opacity .15s; }
[class*="st-key-task_"] button:hover {
    background: color-mix(in srgb, var(--task-color) 9%, transparent);
    border-color: color-mix(in srgb, var(--task-color) 45%, transparent);
    box-shadow: 0 6px 16px rgba(0, 0, 0, .07); transform: translateY(-1px); color: inherit;
}
[class*="st-key-task_"] button:hover::after { opacity: .8; }
"""


def md_escape(text):
    """Keep event titles literal inside a Markdown button label."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|~:$<>])", r"\\\1", text)


def render():
    """Render today's events and link each one to its calendar detail view."""
    events = data.events_on(date.today())
    if not events:
        st.html('<p class="tr-empty">Nothing planned today</p>')
        return
    for event in events:
        key = f"task_{event['id']}"
        st.html(f"<style>.st-key-{key} {{ --task-color: {data.safe_color(event['color'])}; }}</style>")
        label = f":gray[{data.time_label(event)}] **{md_escape(event['title'])}**"
        if st.button(label, key=key, width="stretch"):
            # Calendar (3.2) opens on this event: see the contract in data.py.
            st.session_state["calendar_focus"] = event["id"]
            if page_exists(PAGE):
                st.switch_page(PAGE)
            st.toast("The Calendar block (3.2) is not part of this build yet.", icon=":material/calendar_month:")
