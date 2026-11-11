"""Streamlit page for personal notes, academic progress, grades, and study hours."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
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

    # Grades converter section
    st.markdown("### Convertisseur de notes")
    st.caption("Convertit n'importe quelle note (ex: 98/100 ou 6/51) en note sur 6.")

    conv_col1, conv_col2, conv_col3 = st.columns([2, 1, 1])
    with conv_col1:
        raw_input = st.text_input("Note a convertir", placeholder="ex: 98/100  ou  6/51  ou  17/20",
                                  key="converter_input")
    with conv_col2:
        target_max = st.number_input("Echelle cible (sur X)", min_value=1.0, max_value=100.0,
                                     value=6.0, step=0.5, key="converter_target")
    with conv_col3:
        st.write("")
        st.write("")
        convert_btn = st.button("Convertir", use_container_width=True)

    if convert_btn and raw_input.strip():
        try:
            parts = raw_input.strip().replace(",", ".").split("/")
            if len(parts) != 2:
                raise ValueError
            obtained = float(parts[0].strip())
            maximum = float(parts[1].strip())
            if maximum == 0:
                raise ZeroDivisionError
            if obtained < 0:
                raise ValueError
            # Store the result: the button state is lost on the next rerun.
            st.session_state.conv_result = {
                "label": raw_input.strip(),
                "converted": round(obtained / maximum * target_max, 2),
                "target": target_max,
                "grade6": round(obtained / maximum * 6.0, 2),
            }
        except (ValueError, ZeroDivisionError):
            st.session_state.conv_result = None
            st.error("Format invalide. Utilisez le format 'obtenu/maximum', ex: 98/100.")

    res = st.session_state.conv_result
    if res:
        st.success(f"{res['label']}  →  **{res['converted']} / {res['target']:.1f}**")

        # Let the user add the converted result directly to the grade list.
        with st.form("converter_add_form", clear_on_submit=True):
            ca1, ca2, ca3 = st.columns([3, 1, 1])
            add_course = ca1.text_input("Cours (optionnel)", placeholder="Nom du cours")
            add_weight = ca2.number_input("Coeff.", min_value=0.5, max_value=5.0, step=0.5, value=1.0)
            add_sem = ca3.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
            if st.form_submit_button("Ajouter aux notes"):
                st.session_state.grades.append({
                    "course": add_course.strip() or f"Note ({res['label']})",
                    "grade": min(res["grade6"], 6.0),   # grades are stored out of 6
                    "weight": float(add_weight),
                    "semester": int(add_sem),
                })
                st.session_state.conv_result = None
                st.toast("Note ajoutee aux statistiques.")
                st.rerun()

    # ── Ajout / gestion des notes ────────────────────────────
    with st.expander("Ajouter / gerer les notes", expanded=not st.session_state.grades):
        with st.form("grade_form", clear_on_submit=True):
            gc1, gc2, gc3, gc4 = st.columns([3, 1, 1, 1])
            g_course = gc1.text_input("Cours")
            g_grade = gc2.number_input("Note (/6)", min_value=0.0, max_value=6.0, step=0.25, value=4.0)
            g_weight = gc3.number_input("Coeff.", min_value=0.5, max_value=5.0, step=0.5, value=1.0)
            g_sem = gc4.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
            if st.form_submit_button("Ajouter la note"):
                if g_course.strip():
                    st.session_state.grades.append({
                        "course": g_course.strip(),
                        "grade": float(g_grade),
                        "weight": float(g_weight),
                        "semester": int(g_sem),
                    })
                    st.rerun()
                else:
                    st.warning("Saisissez le nom du cours.")

        for i, g in enumerate(st.session_state.grades):
            row = st.columns([4, 1, 1, 1, 0.5])
            row[0].write(g["course"])
            row[1].write(f"{g['grade']}/6")
            row[2].write(f"x{g['weight']}")
            row[3].write(f"Sem. {g['semester']}")
            if row[4].button("X", key=f"del_grade_{i}"):
                st.session_state.grades.pop(i)
                st.rerun()





# TAB 2 — STATISTIQUES

with tab_stats:

    st.subheader("Statistiques academiques")

    # ── Section A : Progress ─────────────────────────────────
    st.markdown("### Progression dans le cursus")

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
    st.markdown("### Notes et moyennes")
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
            k1.metric(f"Moyenne — Semestre {cur_sem}", f"{avg_sem}/6", delta=status)
        else:
            k1.metric(f"Moyenne — Semestre {cur_sem}", "—")
        k2.metric("Moyenne — Annee", f"{avg_year}/6" if avg_year is not None else "—")
        k3.metric("Moyenne generale", f"{avg_all}/6")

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
                labels={"course": "Cours", "grade": "Note (/6)", "statut": "Statut"},
                title="Notes par cours",
                text="grade",
            )
            fig_bar.add_hline(y=PASS_THRESHOLD, line_dash="dash", line_color="orange",
                              annotation_text="Seuil (4.0)", annotation_position="top left")
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(yaxis_range=[0, 6.5], showlegend=True,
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
                polar=dict(radialaxis=dict(visible=True, range=[0, 6])),
                showlegend=True,
                title="Radar des notes",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_radar, use_container_width=True)
    else:
        st.info("Ajoutez des notes pour voir les statistiques de reussite.")

    st.divider()

    # ── Section D : Study hours ──────────────────────────────
    st.markdown("### Heures d'etude (depuis le calendrier)")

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
        st.info("Ajoutez des evenements avec une heure dans le Calendrier pour voir vos statistiques d'heures d'etude.")
    else:
        df_ev["heures"] = 1
        df_ev["Semaine"] = df_ev["Date"].dt.to_period("W").apply(lambda r: str(r.start_time.date()))
        df_ev["Jour"] = df_ev["Date"].dt.day_name()

        total_h = len(df_ev)
        weeks_elapsed = max(1, ((date.today() - sem_s).days // 7) + 1)
        avg_week = round(total_h / weeks_elapsed, 1)

        h1, h2 = st.columns(2)
        h1.metric("Total heures (semestre)", f"{total_h} h")
        h2.metric("Moyenne par semaine", f"{avg_week} h")

        df_weekly = df_ev.groupby("Semaine")["heures"].sum().reset_index()
        df_weekly.columns = ["Semaine", "Heures"]
        fig_weekly = px.line(df_weekly, x="Semaine", y="Heures",
                             markers=True, title="Heures d'etude par semaine",
                             labels={"Semaine": "Semaine", "Heures": "Heures"})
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

    with st.expander("Configurer les dates et le cursus", expanded=not cfg.get("configured")):
        c1, c2 = st.columns(2)
        sem_start = c1.date_input("Debut du semestre", value=cfg_get("sem_start"), key="cfg_sem_start")
        sem_end = c2.date_input("Fin du semestre", value=cfg_get("sem_end"), key="cfg_sem_end")

        c3, c4 = st.columns(2)
        year_start = c3.date_input("Debut de l'annee academique", value=cfg_get("year_start"), key="cfg_year_start")
        year_end = c4.date_input("Fin de l'annee academique", value=cfg_get("year_end"), key="cfg_year_end")

        c5, c6 = st.columns(2)
        total_semesters = c5.number_input("Nombre total de semestres (cursus)", min_value=1, max_value=12,
                                          value=int(cfg_get("total_semesters")), key="cfg_total_sem")
        done_semesters = c6.number_input("Semestres deja valides", min_value=0, max_value=int(total_semesters),
                                         value=min(int(cfg_get("done_semesters")), int(total_semesters)),
                                         key="cfg_done_sem")

        if st.button("Appliquer la configuration"):
            if sem_end <= sem_start or year_end <= year_start:
                st.error("Les dates de fin doivent etre posterieures aux dates de debut.")
            else:
                st.session_state.stats_config = {
                    "sem_start": sem_start, "sem_end": sem_end,
                    "year_start": year_start, "year_end": year_end,
                    "total_semesters": int(total_semesters),
                    "done_semesters": int(done_semesters),
                    "configured": True,
                }
                st.rerun()