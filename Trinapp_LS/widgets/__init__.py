"""Home widgets: every card on the Home page is one module of this folder.

A widget module defines:
    TITLE       card title (required)
    render()    draws the card content (required)
    PAGE        page opened by the link in the card header (optional, hidden while the file is missing)
    LINK_LABEL  text of that link (optional, default "Open")
    CSS         extra CSS for this widget only (optional)

To add a widget, create a module with TITLE and render(), then add its name to LAYOUT in app.py.
"""
import html
import importlib
import pkgutil

import streamlit as st

from utils import page_exists

CARD_STYLE = """
<style>
[class*="st-key-card_"] {
    border-radius: 18px; padding: 22px 24px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, .04), 0 10px 28px rgba(0, 0, 0, .06);
}
.tr-card-title { margin: 0; font-size: .78rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; opacity: .55; }
.tr-empty { margin: 6px 0 0; font-size: 1.05rem; opacity: .75; }
</style>
"""


def available():
    """Names of the widgets that can be used in a layout (files starting with "_" are not widgets)."""
    return sorted(m.name for m in pkgutil.iter_modules(__path__) if not m.name.startswith("_"))


def render_layout(layout):
    """Draw the Home grid. Each row is a list of widget names, or (name, relative width) pairs."""
    st.html(CARD_STYLE)
    for row in layout:
        cells = [cell if isinstance(cell, tuple) else (cell, 1) for cell in row]
        # wrap=False: desktop app, columns never stack like on a phone.
        columns = st.columns([width for _, width in cells], gap="medium", wrap=False)
        for column, (name, _) in zip(columns, cells):
            with column:
                render_card(name)


def render_card(name):
    """Load one widget module and render it inside a standard Home card."""
    try:
        # Imported on every run so that edits to a widget file show up without restarting the app.
        module = importlib.import_module(f"{__name__}.{name}")
    except ModuleNotFoundError as error:
        if error.name != f"{__name__}.{name}":
            raise
        st.error(f"Unknown Home widget “{name}”. Available widgets: {', '.join(available())}.")
        return
    if getattr(module, "CSS", ""):
        st.html(f"<style>{module.CSS}</style>")
    with st.container(border=True, key=f"card_{name}", height="stretch"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.html(f'<p class="tr-card-title">{html.escape(module.TITLE)}</p>', width="content")
            # No link while the target block is not part of the app yet.
            if getattr(module, "PAGE", None) and page_exists(module.PAGE):
                st.page_link(
                    module.PAGE,
                    label=getattr(module, "LINK_LABEL", "Open"),
                    icon=":material/arrow_forward:",
                    icon_position="right",
                )
        module.render()
