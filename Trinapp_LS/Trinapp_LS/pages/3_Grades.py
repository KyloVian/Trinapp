"""Streamlit page for personal notes, academic progress, grades, and study hours."""

from data import demo_enabled
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data import demo_enabled
from datetime import date
from utils import setup

setup("Grades & Stats")
# Keep this page's state local; it does not modify shared Trinapp LS files.
st.session_state.setdefault("notes", [])
st.session_state.setdefault("grades", [])
st.session_state.setdefault("stats_config", {})
st.session_state.setdefault("events", [])
st.session_state.setdefault("conv_result", None)
st.title("Grades & Statistics")

PASS_THRESHOLD = 4.0
JOURS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
JOURS_FR = {"Monday": "Lundi", "Tuesday": "Mardi", "Wednesday": "Mercredi",
            "Thursday": "Jeudi", "Friday": "Vendredi", "Saturday": "Samedi",
            "Sunday": "Dimanche"}

# Academic year starts in September: before September we are still in the previous one.
_today = date.today()
_ay = _today.year if _today.month >= 9 else _today.year - 1
DEFAULTS = {
    "sem_start": date(_ay, 9, 1),
    "sem_end": date(_ay + 1, 1, 31),
    "year_start": date(_ay, 9, 1),
    "year_end": date(_ay + 1, 6, 30),
    "total_semesters": 6,
    "done_semesters": 0,
}
cfg = st.session_state.stats_config


def cfg_get(key):
    """Return a configured value, or its default."""
    return cfg.get(key, DEFAULTS[key])


tab_grades, tab_stats, tab_configure = st.tabs(["Grades", "Statistics", "Configure"])

# TAB 1 — GRADES

with tab_grades:

    # --- Conversion table (best → worst) -------------------------------------
# Each row is an equivalence point: (French /20, German /6, Swiss /6)
# German: 1.0 = best, 6.0 = worst | Swiss: 6.0 = best, 1.0 = worst
# Adjust these values to match the table your school/university uses.

    CONVERSION_TABLE = [
        # (FR,   DE,  CH)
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

        # Column index in the table + valid input range
    # Table columns: (France /20, Switzerland /6, Germany)
    SYSTEMS = {
        "French (/20)": {"idx": 0, "lo": 0.0, "hi": 20.0},
        "Swiss (/6)":   {"idx": 1, "lo": 1.0, "hi": 6.0},
        "German (/6)":  {"idx": 2, "lo": 1.0, "hi": 5.0},
    }

    def convert_grade(system: str, value: float):
        """Returns every table row matching the grade (closest value, rounded to 0.1)."""
        col = SYSTEMS[system]["idx"]
        value = round(value, 1)
        closest = min(abs(r[col] - value) for r in CONVERSION_TABLE)
        return [r for r in CONVERSION_TABLE if abs(r[col] - value) <= closest + 1e-9]

    def fmt_range(values, spec):
        lo, hi = min(values), max(values)
        return f"{lo:{spec}}" if lo == hi else f"{lo:{spec}}–{hi:{spec}}"

    # --- Grades converter section --------------------------------------------
    st.markdown("### Grades converter")
    st.caption("Converts between French (/20), Swiss (/6) and German grades using a conversion table.")

    conv_col1, conv_col2, conv_col3 = st.columns([2, 2, 1])
    with conv_col1:
        source_system = st.selectbox("Grading system", list(SYSTEMS.keys()), key="converter_system")
    with conv_col2:
        raw_input = st.text_input("Grade", placeholder="Grade to convert", key="converter_input")
    with conv_col3:
        st.write("")
        st.write("")
        convert_btn = st.button("Convert", use_container_width=True)

    if convert_btn and raw_input.strip():
        sys_cfg = SYSTEMS[source_system]          # not "cfg": that name is the stats config
        try:
            value = float(raw_input.strip().replace(",", "."))
            if not (sys_cfg["lo"] <= value <= sys_cfg["hi"]):
                raise ValueError
            rows = convert_grade(source_system, value)
            fr_vals = [r[0] for r in rows]
            grade20 = value if source_system == "French (/20)" else round((min(fr_vals) + max(fr_vals)) / 2, 2)
            st.session_state.conv_result = {
                "label": f"{raw_input.strip()} ({source_system})",
                "fr": fmt_range(fr_vals, ".1f"),
                "ch": fmt_range([r[1] for r in rows], ".1f"),
                "de": fmt_range([r[2] for r in rows], ".1f"),
                "grade20": grade20,
            }
        except ValueError:
            st.session_state.conv_result = None
            st.error(f"Invalid grade. {source_system} accepts values from {sys_cfg['lo']:g} to {sys_cfg['hi']:g}.")

    res = st.session_state.conv_result
    if res:
        st.success(
            f"{res['label']}  →  "
            f"**FR {res['fr']} / 20**  or  "
            f"**CH {res['ch']}**  or  "
            f"**DE {res['de']}**"
        )


    # ── Ajout / gestion des notes ────────────────────────────
    with st.expander("Add / manage grades", expanded=not st.session_state.grades):

        if demo_enabled():
            st.info("Demo data is on. Switch it off to add or delete your own grades.")

        else: 
            with st.form("grade_form", clear_on_submit=True):
                gc1, gc2, gc3, gc4 = st.columns([3, 1, 1, 1])
                g_course = gc1.text_input("Course", placeholder="Course name")
                g_grade = gc2.number_input("Grade (/20)", min_value=0.0, max_value=20.0, step=0.25, value=4.0)
                g_weight = gc3.number_input("Weight", min_value=0.5, max_value=5.0, step=0.5, value=1.0)
                g_sem = gc4.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
                if st.form_submit_button("Add grade"):
                    if g_course.strip():
                        st.session_state.grades.append({
                            "course": g_course.strip(),
                            "grade": float(g_grade),
                            "weight": float(g_weight),
                            "semester": int(g_sem),
                        })
                        st.rerun()
                    else:
                        st.warning("Enter the course name.")

        for i, g in enumerate(st.session_state.grades):
            row = st.columns([4, 1, 1, 1, 0.5])
            row[0].write(g["course"])
            row[1].write(f"{g['grade']}/20")
            row[2].write(f"x{g['weight']}")
            row[3].write(f"Sem. {g['semester']}")
            if not demo_enabled() and row[4].button("X", key=f"del_grade_{i}"):
                st.session_state.grades.pop(i)
                st.rerun()





# TAB 2 — STATISTIQUES

with tab_stats:

    st.subheader("Academic Statistics")

    # ── Section A : Progress ─────────────────────────────────
    st.markdown("### Progression in the curriculum")

    def pct(start, end):
        """Return elapsed date-range progress as an integer percentage."""
        today = date.today()
        total = (end - start).days
        if total <= 0:
            return 0
        elapsed = max(0, min((today - start).days, total))
        return round(elapsed / total * 100)

    def progress_bar(label, value):
        """Render a labeled percentage and its corresponding progress bar."""
        st.write(f"**{label}** — {value} %")
        st.progress(value / 100)

    sem_s, sem_e = cfg_get("sem_start"), cfg_get("sem_end")
    yr_s, yr_e = cfg_get("year_start"), cfg_get("year_end")
    tot_s, done_s = cfg_get("total_semesters"), cfg_get("done_semesters")

    p_col1, p_col2, p_col3 = st.columns(3)
    with p_col1:
        progress_bar("Semestre en cours", pct(sem_s, sem_e))
    with p_col2:
        progress_bar("Annee academique", pct(yr_s, yr_e))
    with p_col3:
        progress_bar("Cursus complet", round(done_s / tot_s * 100) if tot_s else 0)

    st.divider()

    # ── Section B : Grades ───────────────────────────────────
    st.markdown("### Grades and Averages")
    grades = st.session_state.grades
    if grades:
        df_g = pd.DataFrame(grades)

        def weighted_avg(df):
            """Calculate the mean grade after applying each course's weight."""
            total_w = df["weight"].sum()
            return round((df["grade"] * df["weight"]).sum() / total_w, 2) if total_w else 0

        cur_sem = done_s + 1
        cur_year = (cur_sem + 1) // 2                       # semesters 1-2 -> year 1, 3-4 -> year 2...
        df_cur_sem = df_g[df_g["semester"] == cur_sem]
        df_cur_year = df_g[df_g["semester"].isin([2 * cur_year - 1, 2 * cur_year])]

        avg_sem = weighted_avg(df_cur_sem) if not df_cur_sem.empty else None
        avg_year = weighted_avg(df_cur_year) if not df_cur_year.empty else None
        avg_all = weighted_avg(df_g)

        k1, k2, k3 = st.columns(3)
        if avg_sem is not None:
            status = "En reussite" if avg_sem >= PASS_THRESHOLD else "En difficulte"
            k1.metric(f"Moyenne — Semestre {cur_sem}", f"{avg_sem}/20", delta=status)
        else:
            k1.metric(f"Moyenne — Semestre {cur_sem}", "—")
        k2.metric("Moyenne — Annee", f"{avg_year}/20" if avg_year is not None else "—")
        k3.metric("Moyenne generale", f"{avg_all}/20")

        st.write("")

        chart_col1, chart_col2 = st.columns(2)

        # Compare individual course grades and highlight the passing threshold.
        with chart_col1:
            df_g_sorted = df_g.sort_values("grade", ascending=False).copy()
            df_g_sorted["statut"] = df_g_sorted["grade"].apply(
                lambda x: "Reussite (>=4)" if x >= PASS_THRESHOLD else "Echec (<4)"
            )
            fig_bar = px.bar(
                df_g_sorted, x="course", y="grade",
                color="statut",
                color_discrete_map={"Reussite (>=4)": "#4CAF50", "Echec (<4)": "#F44336"},
                labels={"course": "Cours", "grade": "Note (/20)", "statut": "Statut"},
                title="Notes par cours",
                text="grade",
            )
            fig_bar.add_hline(y=PASS_THRESHOLD, line_dash="dash", line_color="orange",
                              annotation_text="Seuil (4.0)", annotation_position="top left")
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(yaxis_range=[0, 20.5], showlegend=True,
                                  plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_bar, use_container_width=True)

        # Compare course grades on a radar chart.
        with chart_col2:
            courses = df_g["course"].tolist()
            values = df_g["grade"].tolist()
            # Repeat the first point to close the radar chart polygon.
            courses_closed = courses + [courses[0]]
            values_closed = values + [values[0]]

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=values_closed,
                theta=courses_closed,
                fill="toself",
                name="Notes",
                line_color="#4CAF50",
                fillcolor="rgba(76,175,80,0.2)",
            ))
            # Add a reference ring for the passing threshold.
            fig_radar.add_trace(go.Scatterpolar(
                r=[PASS_THRESHOLD] * len(courses_closed),
                theta=courses_closed,
                mode="lines",
                name="Seuil (4.0)",
                line=dict(color="orange", dash="dash"),
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 20])),
                showlegend=True,
                title="Radar des notes",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_radar, use_container_width=True)
    else:
        st.info("Add grades to view success statistics.")

    st.divider()

    # ── Section D : Study hours ──────────────────────────────
    st.markdown("### Study Hours (from the calendar)")

    events = st.session_state.events
    events_with_time = []
    # Accept both the page's legacy fields and the calendar's shared event format.
    for event in events:
        if event.get("Heure") and event.get("Date"):
            events_with_time.append(event)
        elif (event.get("start") and "T" in event["start"]
              and not event.get("allDay", event.get("all_day", False))):
            events_with_time.append({**event, "Date": event["start"][:10], "Heure": event["start"][11:16]})

    df_ev = pd.DataFrame(events_with_time)
    if not df_ev.empty:
        df_ev["Date"] = pd.to_datetime(df_ev["Date"], errors="coerce")
        df_ev = df_ev.dropna(subset=["Date"])

    if df_ev.empty:
        st.info("Add events with a time in the Calendar to view your study hour statistics.")
    else:
        df_ev["heures"] = 1
        df_ev["Semaine"] = df_ev["Date"].dt.to_period("W").apply(lambda r: str(r.start_time.date()))
        df_ev["Jour"] = df_ev["Date"].dt.day_name()

        total_h = len(df_ev)
        weeks_elapsed = max(1, ((date.today() - sem_s).days // 7) + 1)
        avg_week = round(total_h / weeks_elapsed, 1)

        h1, h2 = st.columns(2)
        h1.metric("Total study hours (semester)", f"{total_h} h")
        h2.metric("Average per week", f"{avg_week} h")

        df_weekly = df_ev.groupby("Semaine")["heures"].sum().reset_index()
        df_weekly.columns = ["Week", "Hours"]
        fig_weekly = px.line(df_weekly, x="Week", y="Hours",
                             markers=True, title="Study hours per week",
                             labels={"Week": "Week", "Hours": "Hours"})
        fig_weekly.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_weekly, use_container_width=True)

        df_day = df_ev.groupby("Jour")["heures"].sum().reset_index()
        df_day["Jour_FR"] = df_day["Jour"].map(JOURS_FR)
        df_day["order"] = df_day["Jour"].apply(lambda j: JOURS_ORDER.index(j) if j in JOURS_ORDER else 99)
        df_day = df_day.sort_values("order")
        fig_day = px.bar(df_day, x="Jour_FR", y="heures",
                         title="Repartition par jour de la semaine",
                         labels={"Jour_FR": "Jour", "heures": "Heures"})
        fig_day.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_day, use_container_width=True)


# TAB 3 — CONFIGURATION

with tab_configure:

    with st.expander("Configure the dates and curriculum", expanded=not cfg.get("configured")):
        c1, c2 = st.columns(2)
        sem_start = c1.date_input("Start of the semester", value=cfg_get("sem_start"), key="cfg_sem_start")
        sem_end = c2.date_input("End of the semester", value=cfg_get("sem_end"), key="cfg_sem_end")

        c3, c4 = st.columns(2)
        year_start = c3.date_input("Start of the academic year", value=cfg_get("year_start"), key="cfg_year_start")
        year_end = c4.date_input("End of the academic year", value=cfg_get("year_end"), key="cfg_year_end")

        c5, c6 = st.columns(2)
        total_semesters = c5.number_input("Total number of semesters (curriculum)", min_value=1, max_value=12,
                                          value=int(cfg_get("total_semesters")), key="cfg_total_sem")
        done_semesters = c6.number_input("Semesters already completed", min_value=0, max_value=int(total_semesters),
                                         value=min(int(cfg_get("done_semesters")), int(total_semesters)),
                                         key="cfg_done_sem")

        if st.button("Apply the configuration"):
            if sem_end <= sem_start or year_end <= year_start:
                st.error("The end dates must be later than the start dates.")
            else:
                st.session_state.stats_config = {
                    "sem_start": sem_start, "sem_end": sem_end,
                    "year_start": year_start, "year_end": year_end,
                    "total_semesters": int(total_semesters),
                    "done_semesters": int(done_semesters),
                    "configured": True,
                }
                st.rerun()