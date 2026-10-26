"""Calendar page and reusable FullCalendar component for Trinapp LS.

The component keeps its editable state in Streamlit's session state and can
optionally synchronize changes through callbacks supplied by the host app.
"""

from copy import deepcopy
from datetime import datetime, time, timedelta
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo
import logging

import streamlit as st
from streamlit_calendar import calendar

FUSEAU = ZoneInfo("Europe/Paris")  # Convert incoming UTC dates to the local calendar time zone.
STYLE = (Path(__file__).resolve().parent.parent / "assets" / "calendar.css").read_text(encoding="utf-8")


def lire_date(valeur):
    """Convert an ISO date or timestamp to Paris time, preserving date-only values."""
    date = datetime.fromisoformat(valeur.replace("Z", "+00:00"))
    return date.astimezone(FUSEAU).replace(tzinfo=None) if date.tzinfo else date


def construire_evenement(original, titre, debut, fin, journee, couleur, description):
    """Validate event fields and prepare a FullCalendar event with an exclusive end."""
    if not titre.strip():
        raise ValueError("Donnez un titre à votre événement.")
    if fin <= debut:
        raise ValueError("La fin doit être postérieure au début.")
    return {
        **original,  # Conserve les champs ajoutés par le reste du projet.
        "id": original.get("id") or str(uuid4()), "title": titre.strip(),
        "start": debut.date().isoformat() if journee else debut.isoformat(),
        "end": fin.date().isoformat() if journee else fin.isoformat(),
        "allDay": journee, "color": couleur, "backgroundColor": couleur,
        "borderColor": couleur, "textColor": "#FFFFFF",
        "extendedProps": {**original.get("extendedProps", {}), "description": description.strip()},
    }


def afficher_calendrier(evenements=None, sauvegarder=None, utilisateur_id="session", cle="agenda",
                       focus_evenement=None, synchroniser=False, lecture_seule=False):
    """Render the calendar and return a copy of this user's events.

    Args:
        evenements: Initial FullCalendar events, loaded on the first call.
        sauvegarder: Optional callback that receives the updated list after a change.
        utilisateur_id: User identifier provided by the host app; this component
            does not implement authentication.
        cle: Unique key when multiple calendars are displayed in one app.
        focus_evenement: Event identifier to open when navigating from another page.
        synchroniser: Reload shared events when another component has changed them.
        lecture_seule: Disable editing controls and show event details only.
    """
    # Give each calendar/user pair independent state and widget keys.
    prefixe = f"calendrier:{cle!r}:{utilisateur_id!r}"
    etat = st.session_state.setdefault(prefixe, {
        "evenements": deepcopy(evenements or []), "revision": 0, "vue": {},
    })
    # Discard stale drafts when this calendar receives newer shared data.
    if synchroniser and evenements is not None and etat["evenements"] != evenements:
        etat["evenements"] = deepcopy(evenements)
        etat.pop("brouillon", None)
        etat.pop("confirmer_suppression", None)
        etat["revision"] += 1
    # Open an event in the day view when another page requests focus.
    if focus_evenement is not None:
        cible = next((e for e in etat["evenements"] if str(e["id"]) == str(focus_evenement)), None)
        if cible:
            etat["brouillon"] = deepcopy(cible)
            etat["vue"] = {"initialView": "timeGridDay", "initialDate": lire_date(cible["start"]).date().isoformat()}
            etat["revision"] += 1
        else:
            st.warning("Cet événement n’est plus disponible dans le calendrier.")

    def fermer():
        # Also close the form when it is dismissed with Escape or the close button.
        etat.pop("brouillon", None)
        etat.pop("confirmer_suppression", None)
        etat["revision"] += 1  # Allow the same calendar slot to be selected again.

    def enregistrer(liste):
        """Persist changes first, then update the local session state."""
        try:
            if sauvegarder is not None:
                sauvegarder(deepcopy(liste))  # The host app owns the underlying storage.
        except Exception:
            logging.getLogger(__name__).exception("Échec de sauvegarde du calendrier")
            st.error("L’enregistrement a échoué. Vos modifications n’ont pas été appliquées.")
            return False
        etat["evenements"] = liste  # Update the session only after persistence succeeds.
        return True

    @st.dialog("Événement", width="large", on_dismiss=fermer)
    def editer():
        """Show the selected event form or its read-only details."""
        e = etat["brouillon"]
        debut = lire_date(e["start"])
        journee_initiale = e.get("allDay", False)
        duree = timedelta(days=1) if journee_initiale else timedelta(hours=1)
        fin = lire_date(e["end"]) if e.get("end") else debut + duree
        dernier_jour = (fin - timedelta(days=1)).date() if journee_initiale else fin.date()
        # A new revision prevents Streamlit from reusing stale widget values.
        champs = f"{prefixe}:formulaire:{etat['revision']}"
        if lecture_seule:
            st.subheader(e.get("title", "Événement"))
            st.write("Journée entière" if journee_initiale else f"{debut:%d/%m/%Y %H:%M} – {fin:%d/%m/%Y %H:%M}")
            st.write(e.get("extendedProps", {}).get("description", ""))
            st.info("Données de démonstration : désactivez Demo data pour modifier votre calendrier.")
            if st.button("Fermer", key=f"{champs}:fermer"):
                fermer()
                st.rerun()
            return
        st.caption("Modifier cet événement" if e.get("id") else "Un nouveau moment dans votre agenda")
        titre = st.text_input("Titre", value=e.get("title", ""), placeholder="Ex. Révision de Python", key=f"{champs}:titre")
        journee = st.toggle("Journée entière", value=journee_initiale, key=f"{champs}:journee")
        gauche, droite = st.columns(2)
        date_debut = gauche.date_input("Date de début", value=debut.date(), format="DD/MM/YYYY", key=f"{champs}:date_debut")
        date_fin = droite.date_input("Date de fin", value=dernier_jour, format="DD/MM/YYYY", key=f"{champs}:date_fin")
        if not journee:  # Hide time inputs for all-day events.
            heure_debut = gauche.time_input("Heure de début", value=time(9) if journee_initiale else debut.time(), step=900, key=f"{champs}:heure_debut")
            heure_fin = droite.time_input("Heure de fin", value=time(10) if journee_initiale else fin.time(), step=900, key=f"{champs}:heure_fin")
        else:
            heure_debut = heure_fin = time.min
            st.caption("Les dates de début et de fin sont incluses.")
        couleur = st.color_picker("Couleur de l’événement", value=e.get("backgroundColor") or e.get("color") or "#357565", key=f"{champs}:couleur")
        description = st.text_area("Description", value=e.get("extendedProps", {}).get("description", ""), placeholder="Lieu, lien ou informations utiles…", height=90, key=f"{champs}:description")
        st.divider()
        valider, annuler, supprimer = st.columns([2, 1, 1])
        if valider.button("Enregistrer", type="primary", use_container_width=True, key=f"{champs}:valider"):
            try:
                if date_debut is None or date_fin is None or heure_debut is None or heure_fin is None:
                    raise ValueError("Renseignez les dates et les heures de l’événement.")
                nouveau = construire_evenement(
                    e, titre, datetime.combine(date_debut, heure_debut),
                    datetime.combine(date_fin, heure_fin) + (timedelta(days=1) if journee else timedelta()),
                    journee, couleur, description,
                )
            except ValueError as erreur:
                st.warning(str(erreur))
            else:
                liste = [item for item in etat["evenements"] if item["id"] != nouveau["id"]] + [nouveau]
                if enregistrer(liste):
                    fermer()
                    st.rerun()  # Close the dialog and refresh the calendar.
        if annuler.button("Annuler", use_container_width=True, key=f"{champs}:annuler"):
            fermer()
            st.rerun()
        if e.get("id") and supprimer.button("Supprimer", use_container_width=True, key=f"{champs}:supprimer"):
            etat["confirmer_suppression"] = True
        if etat.get("confirmer_suppression"):
            st.warning("Supprimer définitivement cet événement ?")
            oui, non = st.columns(2)
            if oui.button("Oui, supprimer", type="primary", key=f"{champs}:oui"):
                if enregistrer([item for item in etat["evenements"] if item["id"] != e["id"]]):
                    fermer()
                    st.rerun()
            if non.button("Conserver l’événement", key=f"{champs}:non"):
                etat.pop("confirmer_suppression", None)
                st.rerun(scope="fragment")

    titre, ajouter = st.columns([3, 1])
    titre.title("Calendrier")
    titre.caption("Une vue claire sur vos journées.")
    if ajouter.button("＋ Nouvel événement", type="primary", use_container_width=True, disabled=lecture_seule, key=f"{prefixe}:ajouter"):
        depart = (datetime.now(FUSEAU) + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0, tzinfo=None)
        etat["brouillon"] = {"start": depart.isoformat(), "allDay": False}
        etat.pop("confirmer_suppression", None)
    if lecture_seule:
        st.info("Données de démonstration : désactivez Demo data pour modifier votre calendrier.")
    else:
        st.caption("Cliquez pour créer · Sélectionnez une plage horaire · Glissez un événement pour le déplacer")
    options = {
        "locale": "fr", "firstDay": 1, "timeZone": "local", "initialView": "dayGridMonth",
        "buttonText": {"today": "Aujourd’hui", "month": "Mois", "week": "Semaine", "day": "Jour", "list": "Liste"},
        "buttonHints": {"prev": "Période précédente", "next": "Période suivante", "today": "Revenir à aujourd’hui"},
        "allDayText": "Journée entière", "noEventsText": "Aucun événement sur cette période.",
        "headerToolbar": {"left": "prev,next today", "center": "title", "right": "dayGridMonth,timeGridWeek,timeGridDay,listWeek"},
        "editable": not lecture_seule, "selectable": not lecture_seule, "selectMirror": True, "eventResizableFromStart": True,
        "dayMaxEvents": 3, "moreLinkText": "en plus", "nowIndicator": True,
        "height": 650, "expandRows": True, "fixedWeekCount": False,
        "slotMinTime": "00:00:00", "slotMaxTime": "24:00:00", "scrollTime": "08:00:00",
        "slotDuration": "00:30:00", "snapDuration": "00:15:00",
        "eventTimeFormat": {"hour": "2-digit", "minute": "2-digit", "hour12": False},
        "slotLabelFormat": {"hour": "2-digit", "minute": "2-digit", "hour12": False},
        **etat["vue"],
    }
    # Read-only calendars only need event selection; editable ones handle all mutations.
    action = calendar(events=etat["evenements"], options=options, custom_css=STYLE,
                      callbacks=["eventClick"] if lecture_seule else ["dateClick", "select", "eventClick", "eventChange"], key=f"{prefixe}:{etat['revision']}")
    if action.get("callback"):
        sorte = action["callback"]
        donnees = action[sorte]
        vue = donnees.get("view", {})
        if vue.get("type") and vue.get("currentStart"):
            etat["vue"] = {"initialView": vue["type"], "initialDate": lire_date(vue["currentStart"]).date().isoformat()}
        etat.pop("confirmer_suppression", None)
        if sorte in ("dateClick", "select"):
            depart = lire_date(donnees.get("date") or donnees["start"])
            etat["brouillon"] = {"start": depart.isoformat(), "allDay": donnees["allDay"]}
            if sorte == "select":
                etat["brouillon"]["end"] = lire_date(donnees["end"]).isoformat()
        elif sorte == "eventClick":
            selectionne = donnees["event"]
            original = next((item for item in etat["evenements"] if item["id"] == selectionne["id"]), {})
            # Merge the rendered event with the original so host-specific fields survive.
            etat["brouillon"] = deepcopy({**original, **selectionne})
        elif sorte == "eventChange":
            modifie = donnees["event"]
            liste = [{**item, **modifie} if item["id"] == modifie["id"] else item for item in etat["evenements"]]
            if not enregistrer(liste):
                etat["erreur"] = "Le déplacement n’a pas pu être enregistré. L’événement a été remis à sa place."
            etat.pop("brouillon", None)
        etat["revision"] += 1  # Consume the callback so it is not replayed on the next click.
        st.rerun()
    if etat.get("erreur"):
        st.error(etat.pop("erreur"))
    if "brouillon" in etat:
        editer()
    return deepcopy(etat["evenements"])  # Prevent the host app from mutating session state.


# Connect the calendar to the shared data contract without changing Home or data.py.
import data
from utils import setup


def evenements_du_calendrier():
    """Convert shared event records to the field names expected by FullCalendar."""
    return [
        {**e, "allDay": e["all_day"], "extendedProps": {"description": e.get("description", "")}}
        for e in data.list_events()
    ]


def sauvegarder_evenements(liste):
    """Store FullCalendar events using the seven fields expected by Trinapp LS."""
    if data.demo_enabled():
        raise ValueError("La démonstration est en lecture seule.")
    st.session_state["events"] = [{
        "id": e["id"], "title": e["title"],
        "start": lire_date(e["start"]).date().isoformat() if e["allDay"] else lire_date(e["start"]).isoformat(),
        "end": ((lire_date(e["end"]).date().isoformat() if e["allDay"] else lire_date(e["end"]).isoformat()) if e.get("end") else None),
        "all_day": e["allDay"],
        "color": data.safe_color(e.get("backgroundColor") or e.get("color")),
        "description": e.get("extendedProps", {}).get("description", ""),
    } for e in liste]


setup("Calendar")
afficher_calendrier(
    evenements=evenements_du_calendrier(),
    sauvegarder=sauvegarder_evenements,
    cle="trinapp-demo" if data.demo_enabled() else "trinapp",
    focus_evenement=st.session_state.pop("calendar_focus", None),
    synchroniser=True,
    lecture_seule=data.demo_enabled(),
)
