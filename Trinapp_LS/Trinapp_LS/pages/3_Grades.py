"""Streamlit page for personal notes, academic progress, grades, and study hours."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import date, timedelta
from utils import setup

setup("Notes et Statistiques")
# Keep this page's state local; it does not modify shared Trinapp LS files.
st.session_state.setdefault("notes", [])
st.session_state.setdefault("grades", [])
st.session_state.setdefault("stats_config", {})
st.session_state.setdefault("events", [])
st.title("Notes et Statistiques")

tab_notes, tab_stats = st.tabs(["Notes", "Statistiques"])

# ─────────────────────────────────────────────────────────────
# TAB 1 — NOTES
# ─────────────────────────────────────────────────────────────
with tab_notes:

    # ── helpers ──────────────────────────────────────────────
    def next_note_id():
        """Return the next integer ID after the highest existing note ID."""
        notes = st.session_state.notes
        return max((n["id"] for n in notes), default=0) + 1

    def save_current_note():
        """Create the current note or update the note currently being edited."""
        nid = st.session_state.get("editing_note_id")
        title = st.session_state.get("note_editor_title", "").strip()
        body = st.session_state.get("note_editor_body", "")
        tags_raw = st.session_state.get("note_editor_tags", "")
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

        if nid is None:
            st.session_state.notes.append({
                "id": next_note_id(),
                "title": title or "Sans titre",
                "body": body,
                "tags": tags,
                "created": date.today().isoformat(),
            })
            st.session_state.editing_note_id = st.session_state.notes[-1]["id"]
        else:
            for n in st.session_state.notes:
                if n["id"] == nid:
                    n["title"] = title or "Sans titre"
                    n["body"] = body
                    n["tags"] = tags
                    break

    def load_note(nid):
        """Load a note's fields into the editor widgets."""
        st.session_state.editing_note_id = nid
        for n in st.session_state.notes:
            if n["id"] == nid:
                st.session_state.note_editor_title = n["title"]
                st.session_state.note_editor_body = n["body"]
                st.session_state.note_editor_tags = ", ".join(n["tags"])
                return

    def delete_note(nid):
        """Remove a note and clear the editor if that note was selected."""
        st.session_state.notes = [n for n in st.session_state.notes if n["id"] != nid]
        if st.session_state.get("editing_note_id") == nid:
            st.session_state.pop("editing_note_id", None)
            st.session_state.pop("note_editor_title", None)
            st.session_state.pop("note_editor_body", None)
            st.session_state.pop("note_editor_tags", None)

    def new_note():
        """Reset the editor to a blank note."""
        st.session_state.editing_note_id = None
        st.session_state.note_editor_title = ""
        st.session_state.note_editor_body = ""
        st.session_state.note_editor_tags = ""

    # ── layout ───────────────────────────────────────────────
    col_list, col_editor = st.columns([1, 2], gap="large")

    with col_list:
        st.subheader("Mes notes")
        search = st.text_input("Rechercher", placeholder="Titre ou tag...", label_visibility="collapsed")
        if st.button("+ Nouvelle note", use_container_width=True):
            new_note()

        st.divider()

        notes_filtered = []
        for n in st.session_state.notes:
            q = search.lower()
            if q and q not in n["title"].lower() and not any(q in t.lower() for t in n["tags"]):
                continue
            notes_filtered.append(n)

        if not notes_filtered:
            st.caption("Aucune note." if not search else "Aucun résultat.")
        else:
            for n in reversed(notes_filtered):
                is_selected = st.session_state.get("editing_note_id") == n["id"]
                label = f"{'[select] ' if is_selected else ''}**{n['title']}**"
                with st.container(border=True):
                    clicked = st.button(label, key=f"open_{n['id']}", use_container_width=True)
                    if clicked:
                        load_note(n["id"])
                        st.rerun()
                    if n["tags"]:
                        st.caption("Tags : " + "  ·  ".join(n["tags"]))
                    st.caption(f"Cree le : {n['created']}")

    with col_editor:
        editing_id = st.session_state.get("editing_note_id", None)

        if editing_id is None and "note_editor_title" not in st.session_state:
            st.info("Selectionnez une note ou creez-en une nouvelle.")
        else:
            st.subheader("Editer la note")
            st.text_input("Titre", key="note_editor_title")
            st.text_input("Tags (separes par des virgules)", key="note_editor_tags",
                          placeholder="ex: cours, math, important")

            preview_mode = st.toggle("Apercu Markdown")

            if preview_mode:
                body = st.session_state.get("note_editor_body", "")
                st.markdown(body if body else "*Aucun contenu.*")
            else:
                st.text_area("Contenu (Markdown supporte)", height=320, key="note_editor_body")

            btn_col1, btn_col2 = st.columns([1, 1])
            with btn_col1:
                if st.button("Enregistrer", use_container_width=True, type="primary"):
                    save_current_note()
                    st.success("Note enregistree.")
                    st.rerun()
            with btn_col2:
                if editing_id is not None:
                    if st.button("Supprimer", use_container_width=True, type="secondary"):
                        st.session_state["confirm_delete"] = editing_id

            if st.session_state.get("confirm_delete") == editing_id:
                st.warning("Confirmer la suppression ?")
                yes_col, no_col = st.columns(2)
                with yes_col:
                    if st.button("Oui, supprimer", use_container_width=True):
                        delete_note(editing_id)
                        st.session_state.pop("confirm_delete", None)
                        st.rerun()
                with no_col:
                    if st.button("Annuler", use_container_width=True):
                        st.session_state.pop("confirm_delete", None)
                        st.rerun()


# ─────────────────────────────────────────────────────────────
# TAB 2 — STATISTIQUES
# ─────────────────────────────────────────────────────────────
with tab_stats:

    st.subheader("Statistiques academiques")

    # ── Section A : Progress ─────────────────────────────────
    st.markdown("### Progression dans le cursus")

    cfg = st.session_state.stats_config

    with st.expander("Configurer les dates et le cursus", expanded=not cfg.get("configured")):
        c1, c2 = st.columns(2)
        sem_start = c1.date_input("Debut du semestre", value=cfg.get("sem_start", date(date.today().year, 9, 1)), key="cfg_sem_start")
        sem_end   = c2.date_input("Fin du semestre",   value=cfg.get("sem_end",   date(date.today().year, 1, 31) + timedelta(days=365//2)), key="cfg_sem_end")

        c3, c4 = st.columns(2)
        year_start = c3.date_input("Debut de l'annee academique", value=cfg.get("year_start", date(date.today().year, 9, 1)), key="cfg_year_start")
        year_end   = c4.date_input("Fin de l'annee academique",   value=cfg.get("year_end",   date(date.today().year + 1, 6, 30)), key="cfg_year_end")

        c5, c6 = st.columns(2)
        total_semesters = c5.number_input("Nombre total de semestres (cursus)", min_value=1, max_value=12, value=cfg.get("total_semesters", 6), key="cfg_total_sem")
        done_semesters  = c6.number_input("Semestres deja valides", min_value=0, max_value=int(total_semesters), value=cfg.get("done_semesters", 0), key="cfg_done_sem")

        if st.button("Appliquer la configuration"):
            st.session_state.stats_config = {
                "sem_start": sem_start, "sem_end": sem_end,
                "year_start": year_start, "year_end": year_end,
                "total_semesters": int(total_semesters),
                "done_semesters": int(done_semesters),
                "configured": True,
            }
            st.rerun()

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

    cfg = st.session_state.stats_config
    if True:
        sem_s  = cfg.get("sem_start", date(date.today().year, 9, 1))
        sem_e  = cfg.get("sem_end",   date(date.today().year, 1, 31) + timedelta(days=365//2))
        yr_s   = cfg.get("year_start", date(date.today().year, 9, 1))
        yr_e   = cfg.get("year_end",   date(date.today().year + 1, 6, 30))
        tot_s  = cfg.get("total_semesters", 6)
        done_s = cfg.get("done_semesters",  0)

        p_col1, p_col2, p_col3 = st.columns(3)
        with p_col1:
            v = pct(sem_s, sem_e)
            progress_bar("Semestre en cours", v)
        with p_col2:
            v = pct(yr_s, yr_e)
            progress_bar("Annee academique", v)
        with p_col3:
            v = round(done_s / tot_s * 100) if tot_s else 0
            progress_bar("Cursus complet", v)

    st.divider()

    # ── Section B : Grade converter ──────────────────────────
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
            maximum  = float(parts[1].strip())
            if maximum == 0:
                raise ZeroDivisionError
            converted = round(obtained / maximum * target_max, 2)
            st.success(f"{raw_input.strip()}  →  **{converted} / {target_max:.1f}**")

            # Let the user add the converted result directly to the grade list.
            with st.form("converter_add_form", clear_on_submit=True):
                ca1, ca2, ca3 = st.columns([3, 1, 1])
                add_course = ca1.text_input("Cours (optionnel)", placeholder="Nom du cours")
                add_weight = ca2.number_input("Coeff.", min_value=0.5, max_value=5.0, step=0.5, value=1.0)
                add_sem    = ca3.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
                if st.form_submit_button("Ajouter aux notes"):
                    if target_max == 6.0:
                        grade_to_add = converted
                    else:
                        grade_to_add = round(obtained / maximum * 6.0, 2)
                    st.session_state.grades.append({
                        "course": add_course.strip() or f"Note ({raw_input.strip()})",
                        "grade": grade_to_add,
                        "weight": float(add_weight),
                        "semester": int(add_sem),
                    })
                    st.success("Note ajoutee aux statistiques.")
                    st.rerun()
        except (ValueError, ZeroDivisionError):
            st.error("Format invalide. Utilisez le format 'obtenu/maximum', ex: 98/100.")

    st.divider()

    # ── Section C : Grades ───────────────────────────────────
    st.markdown("### Notes et moyennes")

    with st.expander("Ajouter / gerer les notes", expanded=not st.session_state.grades):
        with st.form("grade_form", clear_on_submit=True):
            gc1, gc2, gc3, gc4 = st.columns([3, 1, 1, 1])
            g_course = gc1.text_input("Cours")
            g_grade  = gc2.number_input("Note (/6)", min_value=0.0, max_value=6.0, step=0.25, value=4.0)
            g_weight = gc3.number_input("Coeff.", min_value=0.5, max_value=5.0, step=0.5, value=1.0)
            g_sem    = gc4.number_input("Sem.", min_value=1, max_value=12, step=1, value=1)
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

    grades = st.session_state.grades
    if grades:
        df_g = pd.DataFrame(grades)

        def weighted_avg(df):
            """Calculate the mean grade after applying each course's weight."""
            total_w = df["weight"].sum()
            return round((df["grade"] * df["weight"]).sum() / total_w, 2) if total_w else 0

        cur_sem = cfg.get("done_semesters", 0) + 1
        df_cur_sem  = df_g[df_g["semester"] == cur_sem]
        df_cur_year = df_g[df_g["semester"].isin([cur_sem, cur_sem - 1]) if cur_sem > 1 else df_g["semester"] == cur_sem]

        avg_sem  = weighted_avg(df_cur_sem) if not df_cur_sem.empty else None
        avg_year = weighted_avg(df_cur_year)
        avg_all  = weighted_avg(df_g)

        PASS_THRESHOLD = 4.0

        k1, k2, k3 = st.columns(3)
        if avg_sem is not None:
            status = "En reussite" if avg_sem >= PASS_THRESHOLD else "En difficulte"
            k1.metric(f"Moyenne — Semestre {cur_sem}", f"{avg_sem}/6", delta=status)
        k2.metric("Moyenne — Annee", f"{avg_year}/6")
        k3.metric("Moyenne generale", f"{avg_all}/6")

        st.write("")

        chart_col1, chart_col2 = st.columns(2)

        # Compare individual course grades and highlight the passing threshold.
        with chart_col1:
            df_g_sorted = df_g.sort_values("grade", ascending=False)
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
            values  = df_g["grade"].tolist()
            # Repeat the first point to close the radar chart polygon.
            courses_closed = courses + [courses[0]]
            values_closed  = values  + [values[0]]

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
        if event.get("Heure"):
            events_with_time.append(event)
        elif event.get("start") and "T" in event["start"] and not event.get("allDay", event.get("all_day", False)):
            events_with_time.append({**event, "Date": event["start"][:10], "Heure": event["start"][11:16]})

    if not events_with_time:
        st.info("Ajoutez des evenements avec une heure dans le Calendrier pour voir vos statistiques d'heures d'etude.")
    else:
        df_ev = pd.DataFrame(events_with_time)
        df_ev["Date"] = pd.to_datetime(df_ev["Date"], errors="coerce")
        df_ev = df_ev.dropna(subset=["Date"])
        df_ev["heures"] = 1
        df_ev["Semaine"] = df_ev["Date"].dt.to_period("W").apply(lambda r: str(r.start_time.date()))
        df_ev["Jour"]    = df_ev["Date"].dt.day_name()

        JOURS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        JOURS_FR = {"Monday": "Lundi", "Tuesday": "Mardi", "Wednesday": "Mercredi",
                    "Thursday": "Jeudi", "Friday": "Vendredi", "Saturday": "Samedi", "Sunday": "Dimanche"}
        df_ev["Jour_FR"] = df_ev["Jour"].map(JOURS_FR)

        total_h = len(events_with_time)
        sem_s_cfg = cfg.get("sem_start", date.today())
        weeks_elapsed = max(1, ((date.today() - sem_s_cfg).days // 7) + 1)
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
        df_day["order"]   = df_day["Jour"].apply(lambda j: JOURS_ORDER.index(j) if j in JOURS_ORDER else 99)
        df_day = df_day.sort_values("order")
        fig_day = px.bar(df_day, x="Jour_FR", y="heures",
                         title="Repartition par jour de la semaine",
                         labels={"Jour_FR": "Jour", "heures": "Heures"})
        fig_day.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_day, use_container_width=True)
