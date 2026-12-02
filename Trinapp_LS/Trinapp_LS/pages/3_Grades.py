# Streamlit page for tracking academic grades, curriculum progress, and study hours.
# - Grades tab: converts scores across French (/20), Swiss (/6), and German (/6) scales
#   via CONVERSION_TABLE, and manages course grades (grade, weight, semester) via
#   data.py when demo mode is disabled.
# - Statistics tab: renders semester/year/curriculum progress bars, computes weighted
#   averages against PASS_THRESHOLD (10.0) with bar and radar charts, and aggregates
#   timed calendar events from data.list_events() into weekly/daily study hours.
# - Configure tab: persists semester/academic year date ranges and semester counts via
#   data.save_stats_config().
# State stays in session_state via data.py rather than writing shared Trinapp LS files.

from datetime import date
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Import data-layer helpers for grade persistence, demo mode, calendar events, and configuration
from data import (
    active_grades,
    add_grade,
    delete_grade,
    demo_enabled,
    get_stats_config,
    list_events,
    save_stats_config,
)
# Import page initialization utility and shared UI widgets/styles
from utils import setup
from widgets import CARD_STYLE, semester

# Custom inline CSS for muted hint captions inside configuration cards
STYLE = """<style>
.tr-hint { margin: 2px 0 6px; font-size: .95rem; opacity: .65; }
</style>"""

# Initialize Streamlit page title, layout, and shared navigation/header state
setup("Grades & Stats")

# Local UI state only for the grade converter readout
st.session_state.setdefault("conv_result", None)

# Render page title and inject global card, semester widget, and local CSS styles
st.title("Grades & Statistics")
st.html(CARD_STYLE)
st.html(f"<style>{semester.CSS}</style>")
st.html(STYLE)

# Minimum passing grade on the French /20 scale and canonical weekday ordering for charts
PASS_THRESHOLD = 10.0
DAYS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# --- Conversion table (best -> worst) ----------------------------------------
# Each row is an equivalence point: (French /20, Swiss /6, German /6)
# Swiss: 6.0 = best, 1.0 = worst | German: 1.0 = best, 5.0 = worst
CONVERSION_TABLE = [
    # (FR,   CH,  DE)
    (0.0, 1.0, 5.0), (0.1, 1.1, 4.9), (0.2, 1.1, 4.9), (0.3, 1.1, 4.9), (0.4, 1.1, 4.9),
    (0.5, 1.2, 4.9), (0.6, 1.2, 4.9), (0.7, 1.2, 4.9), (0.8, 1.2, 4.9), (0.9, 1.3, 4.9),
    (1.0, 1.3, 4.9), (1.1, 1.3, 4.9), (1.2, 1.4, 4.9), (1.3, 1.4, 4.9), (1.4, 1.4, 4.9),
    (1.5, 1.5, 4.9), (1.6, 1.5, 4.8), (1.7, 1.5, 4.8), (1.8, 1.5, 4.8), (1.9, 1.6, 4.8),
    (2.0, 1.6, 4.8), (2.1, 1.6, 4.8), (2.2, 1.7, 4.8), (2.3, 1.7, 4.8), (2.4, 1.7, 4.8),
    (2.5, 1.8, 4.8), (2.6, 1.8, 4.7), (2.7, 1.8, 4.7), (2.8, 1.8, 4.7), (2.9, 1.9, 4.7),
    (3.0, 1.9, 4.7), (3.1, 1.9, 4.7), (3.2, 2.0, 4.7), (3.3, 2.0, 4.7), (3.4, 2.0, 4.7),
    (3.5, 2.1, 4.7), (3.6, 2.1, 4.6), (3.7, 2.1, 4.6), (3.8, 2.1, 4.6), (3.9, 2.2, 4.6),
    (4.0, 2.2, 4.6), (4.1, 2.2, 4.6), (4.2, 2.3, 4.6), (4.3, 2.3, 4.6), (4.4, 2.3, 4.6),
    (4.5, 2.4, 4.6), (4.6, 2.4, 4.5), (4.7, 2.4, 4.5), (4.8, 2.4, 4.5), (4.9, 2.5, 4.5),
    (5.0, 2.5, 4.5), (5.1, 2.5, 4.5), (5.2, 2.6, 4.5), (5.3, 2.6, 4.5), (5.4, 2.6, 4.5),
    (5.5, 2.7, 4.5), (5.6, 2.7, 4.4), (5.7, 2.7, 4.4), (5.8, 2.7, 4.4), (5.9, 2.8, 4.4),
    (6.0, 2.8, 4.4), (6.1, 2.8, 4.4), (6.2, 2.9, 4.4), (6.3, 2.9, 4.4), (6.4, 2.9, 4.4),
    (6.5, 3.0, 4.4), (6.6, 3.0, 4.3), (6.7, 3.0, 4.3), (6.8, 3.0, 4.3), (6.9, 3.1, 4.3),
    (7.0, 3.1, 4.3), (7.1, 3.1, 4.3), (7.2, 3.2, 4.3), (7.3, 3.2, 4.3), (7.4, 3.2, 4.3),
    (7.5, 3.3, 4.3), (7.6, 3.3, 4.2), (7.7, 3.3, 4.2), (7.8, 3.3, 4.2), (7.9, 3.4, 4.2),
    (8.0, 3.4, 4.2), (8.1, 3.4, 4.2), (8.2, 3.5, 4.2), (8.3, 3.5, 4.2), (8.4, 3.5, 4.2),
    (8.5, 3.6, 4.2), (8.6, 3.6, 4.1), (8.7, 3.6, 4.1), (8.8, 3.6, 4.1), (8.9, 3.7, 4.1),
    (9.0, 3.7, 4.1), (9.1, 3.7, 4.1), (9.2, 3.8, 4.1), (9.3, 3.8, 4.1), (9.4, 3.8, 4.1),
    (9.5, 3.9, 4.1), (9.6, 3.9, 4.1), (9.7, 3.9, 4.1), (9.8, 3.9, 4.1), (9.9, 3.9, 4.1),
    (10.0, 4.0, 4.0), (10.1, 4.1, 3.9), (10.2, 4.1, 3.9), (10.3, 4.1, 3.9), (10.4, 4.1, 3.9),
    (10.5, 4.1, 3.9), (10.6, 4.1, 3.8), (10.7, 4.1, 3.8), (10.8, 4.2, 3.8), (10.9, 4.2, 3.7),
    (11.0, 4.2, 3.7), (11.1, 4.2, 3.7), (11.2, 4.2, 3.6), (11.3, 4.3, 3.6), (11.4, 4.3, 3.6),
    (11.5, 4.3, 3.6), (11.6, 4.3, 3.5), (11.7, 4.3, 3.5), (11.8, 4.4, 3.5), (11.9, 4.4, 3.4),
    (12.0, 4.4, 3.4), (12.1, 4.4, 3.4), (12.2, 4.4, 3.3), (12.3, 4.5, 3.3), (12.4, 4.5, 3.3),
    (12.5, 4.5, 3.3), (12.6, 4.5, 3.2), (12.7, 4.5, 3.2), (12.8, 4.6, 3.2), (12.9, 4.6, 3.1),
    (13.0, 4.6, 3.1), (13.1, 4.6, 3.1), (13.2, 4.6, 3.0), (13.3, 4.7, 3.0), (13.4, 4.7, 3.0),
    (13.5, 4.7, 3.0), (13.6, 4.7, 2.9), (13.7, 4.7, 2.9), (13.8, 4.8, 2.9), (13.9, 4.8, 2.8),
    (14.0, 4.8, 2.8), (14.1, 4.8, 2.8), (14.2, 4.8, 2.7), (14.3, 4.9, 2.7), (14.4, 4.9, 2.7),
    (14.5, 4.9, 2.7), (14.6, 4.9, 2.6), (14.7, 4.9, 2.6), (14.8, 5.0, 2.6), (14.9, 5.0, 2.5),
    (15.0, 5.0, 2.5), (15.1, 5.0, 2.5), (15.2, 5.0, 2.4), (15.3, 5.1, 2.4), (15.4, 5.1, 2.4),
    (15.5, 5.1, 2.4), (15.6, 5.1, 2.3), (15.7, 5.1, 2.3), (15.8, 5.2, 2.3), (15.9, 5.2, 2.2),
    (16.0, 5.2, 2.2), (16.1, 5.2, 2.2), (16.2, 5.2, 2.1), (16.3, 5.3, 2.1), (16.4, 5.3, 2.1),
    (16.5, 5.3, 2.1), (16.6, 5.3, 2.0), (16.7, 5.3, 2.0), (16.8, 5.4, 2.0), (16.9, 5.4, 1.9),
    (17.0, 5.4, 1.9), (17.1, 5.4, 1.9), (17.2, 5.4, 1.8), (17.3, 5.5, 1.8), (17.4, 5.5, 1.8),
    (17.5, 5.5, 1.8), (17.6, 5.5, 1.7), (17.7, 5.5, 1.7), (17.8, 5.6, 1.7), (17.9, 5.6, 1.6),
    (18.0, 5.6, 1.6), (18.1, 5.6, 1.6), (18.2, 5.6, 1.5), (18.3, 5.7, 1.5), (18.4, 5.7, 1.5),
    (18.5, 5.7, 1.5), (18.6, 5.7, 1.4), (18.7, 5.7, 1.4), (18.8, 5.8, 1.4), (18.9, 5.8, 1.3),
    (19.0, 5.8, 1.3), (19.1, 5.8, 1.3), (19.2, 5.8, 1.2), (19.3, 5.9, 1.2), (19.4, 5.9, 1.2),
    (19.5, 5.9, 1.2), (19.6, 5.9, 1.1), (19.7, 5.9, 1.1), (19.8, 5.9, 1.1), (19.9, 5.9, 1.1),
    (20.0, 6.0, 1.0),
]

# Metadata mapping each supported grading system to its tuple index and valid numeric bounds
SYSTEMS = {
    "French (/20)": {"idx": 0, "lo": 0.0, "hi": 20.0},
    "Swiss (/6)": {"idx": 1, "lo": 1.0, "hi": 6.0},
    "German (/5)": {"idx": 2, "lo": 1.0, "hi": 5.0},
}


def convert_grade(system: str, value: float):
    """Return every table row matching the grade (closest value, rounded to 0.1)."""
    col = SYSTEMS[system]["idx"]
    value = round(value, 1)
    # Find the minimum distance to any entry in the target column
    closest = min(abs(r[col] - value) for r in CONVERSION_TABLE)
    # Return all rows tied at that minimum distance (with floating-point tolerance)
    return [r for r in CONVERSION_TABLE if abs(r[col] - value) <= closest + 1e-9]


def fmt_range(values, spec):
    """Format a list of equivalent grades as a single value or a 'min–max' range."""
    lo, hi = min(values), max(values)
    return f"{lo:{spec}}" if lo == hi else f"{lo:{spec}}–{hi:{spec}}"


def compute_duration_hours(event: dict) -> float:
    """Calculate event duration in hours from start/end ISO strings, defaulting to 1.0 h."""
    start_str = event.get("start")
    end_str = event.get("end")
    # Only compute duration for timed ISO-8601 timestamps containing a time separator ('T')
    if start_str and end_str and "T" in start_str and "T" in end_str:
        try:
            t0 = pd.to_datetime(start_str)
            t1 = pd.to_datetime(end_str)
            hours = (t1 - t0).total_seconds() / 3600.0
            if hours > 0:
                return round(hours, 2)
        except Exception:
            # Fall back to the 1.0 h default if parsing fails
            pass
    return 1.0


# Create the three primary navigation tabs for the page
tab_grades, tab_stats, tab_configure = st.tabs(["Grades", "Statistics", "Configure"])

# ==============================================================================
# TAB 1 — GRADES
# ==============================================================================
with tab_grades:
    st.markdown("### Grades converter")
    st.caption("Converts between French (/20), Swiss (/6), and German (/6) grades using a conversion table.")

    # Input row: grading scale selector, grade text box, and aligned Convert button
    conv_col1, conv_col2, conv_col3 = st.columns([2, 2, 1])
    with conv_col1:
        source_system = st.selectbox("Grading system", list(SYSTEMS.keys()), key="converter_system")
    with conv_col2:
        raw_input = st.text_input("Grade", placeholder="Grade to convert", key="converter_input")
    with conv_col3:
        # Vertical spacers align the button with the adjacent input fields
        st.write("")
        st.write("")
        convert_btn = st.button("Convert", use_container_width=True)

    # Validate and convert the input score when the user clicks Convert
    if convert_btn and raw_input.strip():
        sys_cfg = SYSTEMS[source_system]
        try:
            # Support both dot and comma decimal separators
            value = float(raw_input.strip().replace(",", "."))
            if not (sys_cfg["lo"] <= value <= sys_cfg["hi"]):
                raise ValueError
            rows = convert_grade(source_system, value)
            fr_vals = [r[0] for r in rows]
            # Compute midpoint French /20 equivalent when converting from Swiss or German scales
            grade20 = (
                value
                if source_system == "French (/20)"
                else round((min(fr_vals) + max(fr_vals)) / 2, 2)
            )
            st.session_state.conv_result = {
                "label": f"{raw_input.strip()} ({source_system})",
                "fr": fmt_range(fr_vals, ".1f"),
                "ch": fmt_range([r[1] for r in rows], ".1f"),
                "de": fmt_range([r[2] for r in rows], ".1f"),
                "grade20": grade20,
            }
        except ValueError:
            # Clear stale conversion results and display scale bounds on invalid input
            st.session_state.conv_result = None
            st.error(
                f"Invalid grade. {source_system} accepts values from {sys_cfg['lo']:g} to {sys_cfg['hi']:g}."
            )

    # Display the latest valid conversion result banner
    res = st.session_state.conv_result
    if res:
        st.success(
            f"{res['label']}  →  "
            f"**FR {res['fr']} / 20**  or  "
            f"**CH {res['ch']}**  or  "
            f"**DE {res['de']}**"
        )

    # --- Add / manage grades --------------------------------------------------
    current_grades = active_grades()
    # Expand automatically if no grades have been entered yet
    with st.expander("Add / manage grades", expanded=not current_grades):
        if demo_enabled():
            # Prevent mutating grades while sample demo data is active
            st.info("Demo data is on. Switch it off in the menu to add or delete your own grades.")
        else:
            # Form to add a new course grade entry
            with st.form("grade_form", clear_on_submit=True):
                gc1, gc2, gc3, gc4 = st.columns([3, 1, 1, 1])
                g_course = gc1.text_input("Course", placeholder="Course name")
                g_grade = gc2.number_input("Grade (/20)", min_value=0.0, max_value=20.0, step=0.25, value=10.0)
                g_weight = gc3.number_input("Weight", min_value=0.0, max_value=5.0, step=0.5, value=1.0)
                g_sem = gc4.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
                if st.form_submit_button("Add grade"):
                    try:
                        add_grade(g_course, float(g_grade), float(g_weight), int(g_sem))
                    except ValueError as err:
                        st.warning(str(err))
                    else:
                        st.rerun()

        # Render existing grades as rows with optional delete buttons in live mode
        for i, g in enumerate(current_grades):
            row = st.columns([4, 1, 1, 1, 0.5])
            row[0].write(g["course"])
            row[1].write(f"{g['grade']}/20")
            row[2].write(f"x{g['weight']}")
            row[3].write(f"Sem. {g['semester']}")
            if not demo_enabled() and row[4].button("X", key=f"del_grade_{i}"):
                delete_grade(i)
                st.rerun()


# ==============================================================================
# TAB 2 — STATISTICS
# ==============================================================================
with tab_stats:
    st.subheader("Academic Statistics")

    # Load saved academic timeline and curriculum settings
    stats_cfg = get_stats_config()
    sem_start = stats_cfg["sem_start"]
    sem_end = stats_cfg["sem_end"]
    year_start = stats_cfg["year_start"]
    year_end = stats_cfg["year_end"]
    total_semesters = int(stats_cfg["total_semesters"])
    done_semesters = int(stats_cfg["done_semesters"])

    # --- Section A: Semester, Year & Curriculum Progress ----------------------
    st.markdown("### Timeline & Curriculum Progress")

    prog_col1, prog_col2 = st.columns(2, gap="medium")
    # Left card: reusable semester progress widget with a shortcut back to Home
    with prog_col1, st.container(border=True, key="card_semester_preview"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.html('<p class="tr-card-title">Semester progress</p>', width="content")
            st.page_link("app.py", label="Home", icon=":material/arrow_forward:", icon_position="right")
        semester.draw(sem_start, sem_end, empty_text="Configure your semester dates to see the progress bar.")

    # Right card: elapsed academic year percentage and completed curriculum semesters
    with prog_col2, st.container(border=True, key="card_curriculum_preview"):
        st.html('<p class="tr-card-title">Academic Year & Curriculum</p>')
        year_days = max(1, (year_end - year_start).days)
        year_elapsed = min(max(0, (date.today() - year_start).days), year_days)
        year_pct = round((year_elapsed / year_days) * 100, 1)
        st.caption(f"Academic year: {year_pct}% ({year_start:%d/%m/%Y} – {year_end:%d/%m/%Y})")
        st.progress(year_elapsed / year_days)

        curr_ratio = min(done_semesters / max(1, total_semesters), 1.0)
        st.caption(f"Curriculum: {done_semesters} / {total_semesters} semesters completed ({round(curr_ratio * 100, 1)}%)")
        st.progress(curr_ratio)

    st.divider()

    # --- Section B: Grades and Averages ---------------------------------------
    st.markdown("### Grades and Averages")
    grades = active_grades()
    if grades:
        df_g = pd.DataFrame(grades)

        def weighted_avg(df):
            """Calculate the mean grade after applying each course's weight."""
            total_w = df["weight"].sum()
            return round((df["grade"] * df["weight"]).sum() / total_w, 2) if total_w else 0.0

        # Derive current semester and academic year (2 semesters per academic year)
        cur_sem = done_semesters + 1
        cur_year = (cur_sem + 1) // 2  # semesters 1-2 -> year 1, 3-4 -> year 2...
        df_cur_sem = df_g[df_g["semester"] == cur_sem]
        df_cur_year = df_g[df_g["semester"].isin([2 * cur_year - 1, 2 * cur_year])]

        # Calculate semester, academic year, and overall weighted averages
        avg_sem = weighted_avg(df_cur_sem) if not df_cur_sem.empty else None
        avg_year = weighted_avg(df_cur_year) if not df_cur_year.empty else None
        avg_all = weighted_avg(df_g)

        # Render KPI metric cards for current semester, current year, and overall averages
        k1, k2, k3 = st.columns(3)
        if avg_sem is not None:
            status = "Passing" if avg_sem >= PASS_THRESHOLD else "Failing"
            k1.metric(f"Average — Semester {cur_sem}", f"{avg_sem}/20", delta=status)
        else:
            k1.metric(f"Average — Semester {cur_sem}", "—")
        k2.metric(f"Average — Year {cur_year}", f"{avg_year}/20" if avg_year is not None else "—")
        k3.metric("Overall Average", f"{avg_all}/20")

        st.write("")

        chart_col1, chart_col2 = st.columns(2)

        # Left chart: sorted bar chart of grades colored by pass/fail status
        with chart_col1:
            df_g_sorted = df_g.sort_values("grade", ascending=False).copy()
            df_g_sorted["status"] = df_g_sorted["grade"].apply(
                lambda x: "Passing (>=10)" if x >= PASS_THRESHOLD else "Failing (<10)"
            )
            fig_bar = px.bar(
                df_g_sorted,
                x="course",
                y="grade",
                color="status",
                color_discrete_map={"Passing (>=10)": "#4CAF50", "Failing (<10)": "#F44336"},
                labels={"course": "Course", "grade": "Grade (/20)", "status": "Status"},
                title="Grades by Course",
                text="grade",
            )
            fig_bar.add_hline(
                y=PASS_THRESHOLD,
                line_dash="dash",
                line_color="orange",
                annotation_text="Passing Threshold (10.0)",
                annotation_position="top left",
            )
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(
                yaxis_range=[0, 20.5],
                showlegend=True,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        # Right chart: radar/spider chart comparing mean course grades against the pass threshold
        with chart_col2:
            df_radar = df_g.groupby("course", as_index=False)["grade"].mean()
            courses = df_radar["course"].tolist()
            values = df_radar["grade"].tolist()

            if len(courses) >= 3:
                # Close the polygon loop by repeating the first point at the end
                courses_closed = courses + [courses[0]]
                values_closed = values + [values[0]]

                fig_radar = go.Figure()
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=values_closed,
                        theta=courses_closed,
                        fill="toself",
                        name="Grades",
                        line_color="#4CAF50",
                        fillcolor="rgba(76,175,80,0.2)",
                    )
                )
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=[PASS_THRESHOLD] * len(courses_closed),
                        theta=courses_closed,
                        mode="lines",
                        name="Passing Threshold (10.0)",
                        line=dict(color="orange", dash="dash"),
                    )
                )
                fig_radar.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 20])),
                    showlegend=True,
                    title="Grades Radar",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_radar, use_container_width=True)
            else:
                st.info("Add at least 3 distinct courses to display the radar chart.")
    else:
        st.info("Add grades in the Grades tab to view success statistics.")

    st.divider()

    # --- Section C: Study Hours -----------------------------------------------
    st.markdown("### Study Hours (from Calendar)")

    # Extract timed calendar events (supporting both ISO-8601 and legacy Date/Heure formats)
    events = list_events()
    events_with_time = []
    for event in events:
        is_all_day = bool(event.get("all_day", event.get("allDay", False)))
        start_val = event.get("start")
        if not is_all_day and start_val and "T" in str(start_val):
            events_with_time.append({
                "Date": str(start_val)[:10],
                "hours": compute_duration_hours(event),
            })
        elif event.get("Date") and event.get("Heure"):
            events_with_time.append({
                "Date": event["Date"],
                "hours": float(event.get("hours", compute_duration_hours(event))),
            })

    # Convert extracted dates to pandas Timestamps and drop invalid rows
    df_ev = pd.DataFrame(events_with_time)
    if not df_ev.empty:
        df_ev["Date"] = pd.to_datetime(df_ev["Date"], errors="coerce")
        df_ev = df_ev.dropna(subset=["Date"])

    if df_ev.empty:
        st.info("Add timed events in the Calendar to view your study hour statistics.")
    else:
        # Derive ISO week start date and weekday name for aggregation
        df_ev["Week"] = df_ev["Date"].dt.to_period("W").apply(lambda r: str(r.start_time.date()))
        df_ev["Day"] = df_ev["Date"].dt.day_name()

        # Compute cumulative study hours and weekly pace since semester start
        total_h = round(df_ev["hours"].sum(), 1)
        weeks_elapsed = max(1, ((date.today() - sem_start).days // 7) + 1)
        avg_week = round(total_h / weeks_elapsed, 1)

        h1, h2 = st.columns(2)
        h1.metric("Total study hours (semester)", f"{total_h} h")
        h2.metric("Average per week", f"{avg_week} h")

        # Line chart of weekly study hours over time
        df_weekly = df_ev.groupby("Week", as_index=False)["hours"].sum()
        fig_weekly = px.line(
            df_weekly,
            x="Week",
            y="hours",
            markers=True,
            title="Study Hours per Week",
            labels={"Week": "Week", "hours": "Hours"},
        )
        fig_weekly.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_weekly, use_container_width=True)

        # Bar chart of cumulative study hours broken down by day of the week
        df_day = df_ev.groupby("Day", as_index=False)["hours"].sum()
        df_day["order"] = df_day["Day"].apply(lambda d: DAYS_ORDER.index(d) if d in DAYS_ORDER else 99)
        df_day = df_day.sort_values("order")
        fig_day = px.bar(
            df_day,
            x="Day",
            y="hours",
            title="Study Hours by Day of the Week",
            labels={"Day": "Day", "hours": "Hours"},
        )
        fig_day.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_day, use_container_width=True)


# ==============================================================================
# TAB 3 — CONFIGURE
# ==============================================================================
with tab_configure:
    stats_cfg = get_stats_config()

    # Notify the user when demo mode overrides custom date configuration on Home
    if demo_enabled():
        st.info(
            "Demo data is on, so Home shows sample dates instead of yours. "
            "Turn it off in the menu to use the dates saved here.",
            icon=":material/info:",
        )

    # Configuration card for semester dates, academic year dates, and semester counts
    with st.container(border=True, key="card_configure"):
        st.html('<p class="tr-card-title">Dates & Curriculum Configuration</p>')
        st.html('<p class="tr-hint">Configure your semester, academic year, and overall curriculum progress.</p>')

        with st.form("configure_form", border=False):
            # Semester start and end date pickers
            c1, c2 = st.columns(2, gap="medium")
            new_sem_start = c1.date_input(
                "Start of the semester", value=stats_cfg["sem_start"], format="DD/MM/YYYY"
            )
            new_sem_end = c2.date_input(
                "End of the semester", value=stats_cfg["sem_end"], format="DD/MM/YYYY"
            )

            # Academic year start and end date pickers
            c3, c4 = st.columns(2, gap="medium")
            new_year_start = c3.date_input(
                "Start of the academic year", value=stats_cfg["year_start"], format="DD/MM/YYYY"
            )
            new_year_end = c4.date_input(
                "End of the academic year", value=stats_cfg["year_end"], format="DD/MM/YYYY"
            )

            # Total and completed semester counters
            c5, c6 = st.columns(2, gap="medium")
            new_total_sem = c5.number_input(
                "Total semesters in curriculum",
                min_value=1,
                max_value=12,
                value=int(stats_cfg["total_semesters"]),
            )
            new_done_sem = c6.number_input(
                "Semesters already completed",
                min_value=0,
                max_value=12,
                value=min(int(stats_cfg["done_semesters"]), int(new_total_sem)),
            )

            submitted = st.form_submit_button(
                "Save configuration", type="primary", icon=":material/check:"
            )

        # Validate and persist updated configuration settings on form submission
        if submitted:
            try:
                save_stats_config(
                    sem_start=new_sem_start,
                    sem_end=new_sem_end,
                    year_start=new_year_start,
                    year_end=new_year_end,
                    total_semesters=int(new_total_sem),
                    done_semesters=int(new_done_sem),
                )
            except ValueError as err:
                st.error(str(err), icon=":material/error:")
            else:
                st.toast("Configuration saved", icon=":material/check_circle:")
                st.rerun()