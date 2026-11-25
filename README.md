# Documentation of the Trinapp

Introduction:
Dieses Projekt befasst sich um einen speziallisierten Mechatronik trinational Hub.

Anwendungsfalldiagramm:
<img width="936" height="908" alt="image" src="https://github.com/user-attachments/assets/2c6218c7-aa85-43b9-a0e7-4d6fe079bda4" />




To install the requirements
pip install -r requirements.txt


To run the program
python -m streamlit run app.py


# Projektdokumentation: Trinapp

> *Maquette* – les passages entre [ ... ] sont à compléter ou à vérifier par l'équipe.  
> Les sprints (Kapitel 6–8) sont une hypothèse : à remplacer par la liste réelle des sprints.  
> Für Calendar sind die Stunden und Story Points geschätzt. Die Kalendertests beschreiben die erwarteten Ergebnisse.

---

## 1. Einleitung, Ziele, Randbedingungen

### 1.1 Einleitung

Trinapp ist eine *Web-Applikation für Studierende des Studiengangs Mechatronik Trinational* (Frankreich, Schweiz, Deutschland). Sie hilft beim Lernen und beim Zugriff auf Kursunterlagen und bündelt Kalender, Dateiablage, Noten und Studiengangsinformationen an einem Ort. Die gesamte Anwendung ist auf *Englisch*.

### 1.2 Ziele

Das Hauptziel ist ein lauffähiger Prototyp (MVP), der:

- den Semesterfortschritt und die Tagesaufgaben anzeigt (*Home*),
- Termine verwaltet (*Calendar*),
- eine gemeinsame Dateiablage für alle Klassen bereitstellt (*Folder*),
- Noten mit Koeffizienten verwaltet und zwischen FR/CH/DE umrechnet (*Grades*),
- Informationen zur Ausbildung und zu den drei Partnerschulen liefert (*Training Info*),
- in der Serverversion Benutzerkonten mit persistenter Datenspeicherung bietet.

**Calendar**

Der Kalender ermöglicht Studierenden, Lehrveranstaltungen, Prüfungen, Lernzeiten und persönliche Termine zu organisieren. Ereignisse können erstellt, angezeigt, bearbeitet, verschoben und gelöscht werden. Die Monats-, Wochen-, Tages- und Listenansicht bieten unterschiedliche Übersichten. Die Verbindung mit Home ermöglicht den direkten Zugriff auf die heutigen Termine über das Widget Today.

### 1.3 MVP (Minimum Viable Product)

- *Frontend/Logik:* Python mit *Streamlit*.
- *Blöcke:* Home, Calendar, Folder, Grades, Training Info, Settings.
- *Version A (lokal):* ohne Konto und ohne Server, Dateiablage im lokalen Dateisystem.
- *Version B (Server):* Konten per E-Mail und Passwort, Datenbank auf *Neon (PostgreSQL)*, Dateien auf *Supabase Storage*.

**Funktionsumfang Calendar**

- Ansichten Month, Week, Day und List.
- Navigation zur vorherigen und nächsten Periode sowie zu Today.
- Erstellung über New event, einen Klick auf ein Datum oder die Auswahl eines Zeitraums.
- Bearbeitung von Titel, Zeitraum, Farbe und Beschreibung.
- Ganztägige und mehrtägige Ereignisse.
- Verschieben und Ändern der Dauer direkt im Kalender.
- Löschung nach zusätzlicher Bestätigung.
- Gemeinsame Ereignisdaten mit dem Widget Today auf Home.
- Schreibgeschützter Demonstrationsmodus.

### 1.4 Randbedingungen

- Programmiersprache: *Python* (ausschliesslich).
- Versionsverwaltung: *GitHub* (Branches, Pull Requests).
- Projektorganisation: *Jira*, Vorgehensmodell *Scrum* ([3] Sprints).
- Hosting: kostenlose Lösung, Anbieter jederzeit wechselbar (Vorgabe des Professors).
- Keine Kreditkarte für die verwendeten Dienste.

Die Kalenderlogik ist in Python mit Streamlit umgesetzt. Das Paket `streamlit-calendar` bindet die auf FullCalendar basierende Kalenderoberfläche ein. Die Hauptanwendung übernimmt Navigation und Benutzerverwaltung.

### 1.5 Zwei Projektversionen

| | Version A – lokal | Version B – Server |
| :--- | :--- | :--- |
| Benutzerkonten | nein | ja (E-Mail + Passwort) |
| Datenhaltung | lokal / Session | Neon (PostgreSQL), pro Benutzer |
| Folder | lokaler Ordner mit Unterordnern | Supabase Storage (S3-Bucket) |
| Zugriff von anderem Gerät | nein | ja, gleiches Konto |
| Teststand | alle Tests wurden hier durchgeführt | [Tests ergänzen] |
| Calendar | Terminverwaltung mit Speicherung in der Streamlit-Sitzung | Dauerhafte Speicherung pro Benutzerkonto als geplante Ausbaustufe |

Für Calendar sind die lokalen Testfälle mit ihren erwarteten Ergebnissen in Kapitel 7.4 und die Tests der Serverausbaustufe in Kapitel 8.4 beschrieben.

---

## 2. Build-Anleitung

### Version A (lokal)

1. *Repository klonen:* `git clone https://github.com/[username]/[repo].git`
2. *Virtuelle Umgebung erstellen:* `python -m venv venv` und aktivieren.
3. *Abhängigkeiten installieren:* `pip install -r requirements.txt`
4. *Applikation starten:* `streamlit run app.py`

Beim ersten Start wird der lokale Ordner Folder automatisch erstellt.

**Calendar**

Die Kalenderseite befindet sich unter `pages/1_Calendar.py`. Der Start erfolgt über die Hauptdatei `app.py`, damit die Navigation und die Verbindung zu Home verfügbar sind.

Ausgehend vom Hauptverzeichnis des vorhandenen Projekts:

```powershell
cd Trinapp_LS/Trinapp_LS
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Anschließend die von Streamlit angegebene Adresse öffnen und Calendar im Menü auswählen.

Die Kalenderabhängigkeiten sind in `requirements.txt` enthalten:

```text
streamlit==1.65.0
streamlit-calendar==1.4.0
tzdata>=2024.1
```

Für die lokale Terminverwaltung ist keine Datenbankkonfiguration erforderlich.

### Version B (Server)

1. Schritte 1–3 wie oben, Branch [version-with-account-and-server] auswählen.
2. *Neon*: Projekt erstellen, Connection-String kopieren.
3. *Supabase Storage*: Bucket erstellen, Zugangsdaten kopieren.
4. Zugangsdaten in `.streamlit/secrets.toml` bzw. `.env` eintragen (nicht in GitHub einchecken, siehe `.gitignore`): [Variablennamen ergänzen].
5. *Applikation starten:* `streamlit run app.py`

**Calendar**

Für eine dauerhafte Speicherung muss die Hauptanwendung den Benutzer authentifizieren, dessen Ereignisse laden und Änderungen für dieses Konto speichern.

Die aktuelle Kalenderseite verwendet `st.session_state["events"]`. Das Modul `user_state.py` bietet die Grundlage für eine dauerhafte Speicherung dieser Daten. Die vollständige Kontoanbindung der Kalenderseite gehört zur Serverausbaustufe in Kapitel 8.

---

## 3. Kurze Bedienungsanleitung

1. App öffnen (Version B: zuerst Konto erstellen und einloggen).
2. *Home:* Semesterfortschritt und Tagesaufgaben ansehen.
3. *Calendar:* Termine anlegen und ansehen.
4. *Folder:* Klasse → Semester (1–6) → Fach wählen, Ordner anlegen, Dateien hochladen oder herunterladen.
5. *Grades:* Module, Fächer, Noten und Koeffizienten (%) eintragen; Notensystem FR/CH/DE umrechnen.
6. *Training Info:* Kontakte, Schulen und Links ansehen.

### Calendar – detaillierte Bedienung

**Ansicht und Navigation**

Mit Month, Week, Day und List wird zwischen den Kalenderansichten gewechselt. Die Pfeile zeigen die vorherige oder nächste Periode. Today führt zum heutigen Datum zurück. Die Woche beginnt am Montag.

**Termin erstellen**

1. New event wählen, auf ein Datum klicken oder einen Zeitraum markieren.
2. Einen Titel eingeben.
3. Start- und Enddatum sowie die Uhrzeiten festlegen.
4. Für ganztägige Ereignisse All day aktivieren.
5. Bei Bedarf eine Farbe und eine Beschreibung ergänzen.
6. Mit Save speichern oder mit Cancel abbrechen.

Der Titel darf nicht leer sein oder ausschließlich aus Leerzeichen bestehen. Bei Ereignissen mit Uhrzeit muss das Ende nach dem Beginn liegen.

**Ganztägige Ereignisse**

Bei aktiviertem All day werden die Uhrzeitfelder ausgeblendet. Die gewählten Start- und Endtage sind eingeschlossen. So können sowohl eintägige als auch mehrtägige Ereignisse angelegt werden.

**Termin bearbeiten**

Ein Klick auf einen vorhandenen Termin öffnet das vorausgefüllte Formular. Save übernimmt die Änderungen. Termine können außerdem direkt verschoben und durch Ziehen am Rand verlängert oder verkürzt werden.

**Termin löschen**

Delete öffnet eine Rückfrage. Erst Yes, delete entfernt den Termin. Keep event behält ihn bei.

**Formular schließen**

Cancel, die Schaltfläche zum Schließen und die Escape-Taste verwerfen den Formularentwurf.

**Zugriff über Home**

Ein Klick auf einen Termin im Widget Today öffnet Calendar in der passenden Tagesansicht mit den zugehörigen Termindetails.

**Demonstrationsmodus**

Demo data zeigt Beispieldaten an. In diesem Modus können Ereignisse angesehen, aber nicht bearbeitet werden.

---

## 4. Releaseplan mit Ausbaustufen

- *Release 0.1 (Sprint 0):*
  - Projektstruktur auf GitHub, Jira-Projekt, Cahier des charges und Backlog.
  - „Hello World“ in Streamlit.
  - **Calendar:** Anforderungen, Kalenderkomponente und gemeinsames Ereignisformat mit Home festlegen.

- *Release 0.2 (Sprint 1 – MVP lokal):*
  - Alle Seiten (Home, Calendar, Folder, Grades, Training Info) in der lokalen Version.
  - Folder mit lokalem Dateisystem.
  - **Calendar:** Vier Ansichten, Terminformular, Validierung, ganztägige Ereignisse, Verschieben, Daueränderung und bestätigte Löschung.
  - **Calendar/Home:** Heutige Ereignisse anzeigen und den ausgewählten Termin direkt im Kalender öffnen.

- *Release 1.0 (Sprint 2 – Server):*
  - Benutzerkonten, Neon-Datenbank, Supabase Storage.
  - Persistente Daten pro Benutzer, Deployment.
  - **Calendar:** Geplante Anbindung an Benutzerkonten und dauerhafte Speicherung der Ereignisse.

---

## 5. User Stories

| ID | User Story | Akzeptanzkriterium | Aufwand (SP) | Prio |
| :--- | :--- | :--- | :--- | :--- |
| *US0* | Als Entwicklerteam möchten wir das Projekt initial aufsetzen (GitHub, Jira, Backlog, Streamlit-Grundgerüst), damit wir effizient starten können. | Repository und Jira-Projekt existieren, alle Mitglieder haben Zugriff, die App startet lokal bei allen. | [ ] | Hoch |
| *US1* | Als Studierende/r möchte ich Dokumente in einer gemeinsamen Ordnerstruktur (Klasse > Semester > Fach) ablegen und finden. | Ordner und Unterordner können erstellt werden; Dateien zeigen Datum und Benutzername. | [ ] | Hoch |
| *US2* | Als Studierende/r möchte ich meine Noten mit Koeffizienten verwalten und in FR/CH/DE umrechnen. | Gewichteter Durchschnitt stimmt; Umrechnung zwischen den drei Systemen korrekt. | [ ] | Hoch |
| *US3* | Als Studierende/r möchte ich meine Termine in einem Kalender sehen und verwalten, damit ich meinen Studienalltag organisieren kann. | Termine können erstellt, in vier Ansichten angezeigt, bearbeitet, verschoben und nach Bestätigung gelöscht werden. Ganztägige Ereignisse und der Zugriff über Home werden unterstützt. | **8** | Mittel |
| *US4* | Als Studierende/r möchte ich Informationen zur Ausbildung und den Partnerschulen abrufen. | Seite zeigt Logo, Kontakte, drei Schulen (Foto, Adresse, Links). | [ ] | Mittel |
| *US5* | Als Studierende/r möchte ich ein Konto haben, damit meine Daten gespeichert bleiben und ich von jedem Gerät zugreifen kann. | Registrierung und Login funktionieren; Daten sind nach erneutem Login und auf anderem Gerät vorhanden. | [ ] | Hoch |
| *US6* | Als Studierende/r möchte ich, dass nur der Autor ein Dokument löschen kann. | Nur der Uploader kann sein Dokument löschen; ein Ordner mit Dokumenten kann nicht gelöscht werden. | [ ] | Mittel |

**Ergänzende Akzeptanzkriterien zu US3**

- Das Formular lehnt leere Titel und ungültige Zeitspannen ab.
- Titel, Zeitraum, Farbe und Beschreibung können geändert werden.
- Ein Formularabbruch übernimmt keine Änderungen.
- Ganztägige Ereignisse belegen genau die ausgewählten Tage.
- Die Löschung erfordert eine zusätzliche Bestätigung.
- Der Demonstrationsmodus verhindert Änderungen an den Beispieldaten.

**Calendar-Anteil von US5**

| ID | User Story | Akzeptanzkriterium | Aufwand (SP) | Prio |
| :--- | :--- | :--- | :--- | :--- |
| US5-CAL | Als angemeldete Person möchte ich meine Termine dauerhaft speichern und auf einem anderen Gerät wiederfinden. | Ereignisse werden pro Konto gespeichert, nach der Anmeldung geladen und zwischen verschiedenen Konten getrennt. | **5** | Hoch |

Die Kalenderfunktion wird mit **8 SP**, ihre Serveranbindung mit **5 SP** geschätzt.

---

## 6. Dokumentation Sprint 0 (Vorbereitung & Setup)

Der Sprint 0 schuf die organisatorische und technische Basis.

### Tätigkeiten in Sprint 0

- *Anforderungsanalyse:* Cahier des charges, User Stories, MVP-Umfang.
- *Schätzung & Priorisierung:* Story Points, Backlog als CSV für Jira.
- *Infrastruktur-Setup:* GitHub-Repository mit Collaborators, Jira-Projekt.
- *Lokales Setup:* Repository geklont, Streamlit-App läuft bei allen Mitgliedern.

**Calendar – Vorbereitung**

Die Vorbereitung umfasst die Definition der Bedienaktionen, die Auswahl der Kalenderkomponente und die Abstimmung des Datenformats mit Home.

Ein Ereignis enthält eine eindeutige ID, einen Titel, Beginn, Ende, eine Kennzeichnung für ganztägige Termine, eine Farbe und eine Beschreibung. Für den Einstieg von Home wird die ID des ausgewählten Ereignisses an Calendar übergeben.

### Ergebnisse des Sprints 0

- *Release-Plan* mit Ausbaustufen.
- *Dokumentations-Grundgerüst* im Readme.md.
- *Technische Rahmenbedingungen:* Python + Streamlit, Seitenstruktur (Home, Calendar, Folder, Grades, Training Info, Settings).

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | :--- |
| T0.1 | Erstellung der Anforderungen (User Stories), Schätzen und Priorisieren | [ ] |
| T0.2 | Jira-Projekt erstellen (Backlog, Sprints) | [ ] |
| T0.3 | GitHub-Repository erstellen, Collaborators hinzufügen | [ ] |
| T0.4 | Lokales Klonen und Start der Streamlit-App | [ ] |
| T0.5 | Release-Plan erstellen | [ ] |
| T0.6 | Erste Kapitel im Readme.md dokumentieren | [ ] |

**Aufwandsschätzung Calendar**

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| CAL0.1 | Anforderungen und Akzeptanzkriterien definieren | 1 |
| CAL0.2 | Kalenderkomponente und Ansichten auswählen | 1 |
| CAL0.3 | Ereignisformat und Verbindung zu Home festlegen | 1 |
| CAL0.4 | Lokale Umgebung und Abhängigkeiten vorbereiten | 1 |
| **Summe Calendar** | | **4** |

Die Kalenderaufgaben konkretisieren den Kalenderanteil der allgemeinen Vorbereitung und werden bei der Gesamtsumme nicht doppelt gezählt.

---

## 7. Dokumentation Sprint 1 (Umsetzung MVP – Version A, lokal)

Realisiert wurde die vollständige lokale Version ohne Konto und ohne Server. *Alle Tests wurden an dieser Version durchgeführt.*

Für den Kalender enthält Kapitel 7.4 die Testfälle mit den erwarteten Ergebnissen.

### 7.1 Taskliste (Schätzung in Stunden)

*US1: Gemeinsame Ordnerstruktur (Folder)*

„Als Studierende/r möchte ich Dokumente in einer gemeinsamen Ordnerstruktur ablegen und finden.“

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | :--- |
| T1.1 | Seite 2_Folder.py: Klassen (Bernoulli … Maxwell) > Semester 1–6 > Fächer, Breadcrumb | [ ] |
| T1.2 | Ordner und Unterordner erstellen und löschen, lokaler Ordner Folder | [ ] |
| T1.3 | Datei-Upload mit Datum und Benutzername | [ ] |
| T1.4 | Lösch-Regeln (nur Autor, kein Löschen nicht-leerer Ordner) | [ ] |

*US2 – US4: Grades, Calendar, Training Info*

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | :--- |
| T1.5 | Seite Grades: Module, Fächer, Koeffizienten, Umrechnung FR/CH/DE | [ ] |
| T1.6 | Seite Calendar: vier Ansichten, Terminverwaltung und Verbindung zu Home | **20** |
| T1.7 | Seite Training Info: Logo, Kontakte, drei Schulen (DHBW Lörrach, FHNW Muttenz, IUT Mulhouse) | [ ] |
| T1.8 | Home: Semesterfortschritt und Tagesaufgaben | [ ] |
| T1.9 | Tests (manuell und Unit-Tests) und Dokumentation (Diagramme) | [ ] |

**Detaillierung von T1.6 – Calendar**

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| T1.6a | Kalenderansichten und Navigation einbinden | 3 |
| T1.6b | Formular für Erstellung und Bearbeitung implementieren | 5 |
| T1.6c | Titel, Zeitspanne und ganztägige Ereignisse verarbeiten | 3 |
| T1.6d | Verschieben und Ändern der Dauer behandeln | 3 |
| T1.6e | Löschbestätigung und Formularabbruch umsetzen | 2 |
| T1.6f | Gemeinsames Datenformat und Home-Verknüpfung anbinden | 2 |
| T1.6g | Demonstrationsmodus und Fehlerbehandlung integrieren | 2 |
| **Summe T1.6** | | **20** |

**Calendar-Anteil von T1.9**

| Aufgabe | Aufwand (h) |
| :--- | ---: |
| Testfälle und Prüfung der Kalenderlogik | 2 |
| Technische Dokumentation und Diagramme | 2 |
| **Summe** | **4** |

Der geschätzte Kalenderaufwand in Sprint 1 beträgt **24 Stunden**. Die Unteraufgaben von T1.6 sind bereits in dessen 20 Stunden enthalten.

### 7.2 UML-Diagramme

- *Package-Diagramm:* Module pages/, utils, data, storage, config.
- *Klassen-/Modulübersicht:* [anpassen an den echten Code]
- *Sequenzdiagramm:* Datei hochladen → Speicher-Modul → Ordner aktualisieren.

Bsp. Modulübersicht (Ausschnitt, bitte anpassen):

```mermaid
classDiagram
    class App {
        +setup(page)
    }
    class Data {
        +load()
        +save()
    }
    class Storage {
        +upload(file)
        +download(path)
        +delete(path)
    }
    class FolderPage {
        +create_folder(name)
        +delete_folder(path)
    }
    App --> FolderPage : lädt
    FolderPage --> Storage : nutzt
    App --> Data : nutzt
```

**Calendar – Modulübersicht**

Der Kalender verwendet Funktionen und Module statt eigener Kalenderklassen. Die Pfade sind relativ zum Anwendungsverzeichnis `Trinapp_LS/Trinapp_LS/`.

| Modul | Verantwortung |
| :--- | :--- |
| `pages/1_Calendar.py` | Kalenderdarstellung, Formular, Validierung und Datenadapter |
| `data.py` | Gemeinsame Ereignisse lesen, Termine eines Tages auswählen und Farben prüfen |
| `widgets/today.py` | Heutige Termine anzeigen und an Calendar weiterleiten |
| `utils.py` | Seiteneinrichtung, Menü und Demonstrationsmodus |

```mermaid
flowchart LR
    C["pages/1_Calendar.py"] --> F["streamlit-calendar / FullCalendar"]
    C --> D["data.py"]
    C --> U["utils.py"]
    C --> S["session_state events"]
    D --> S
    T["widgets/today.py"] --> D
    T -->|calendar_focus| C
```

`render_calendar()` verwaltet die Ereignisse, den Formularentwurf und den Komponentenstatus in `st.session_state`. Die Kombination von `key` und `user_id` trennt die Zustände verschiedener Kalenderinstanzen.

Die Kalenderbibliothek übermittelt vier Interaktionstypen:

| Rückmeldung | Verarbeitung |
| :--- | :--- |
| `dateClick` | Formular für ein ausgewähltes Datum vorbereiten |
| `select` | Formular für einen markierten Zeitraum vorbereiten |
| `eventClick` | Vorhandenes Ereignis öffnen |
| `eventChange` | Verschiebung oder Änderung der Dauer übernehmen |

Nach der Verarbeitung aktualisiert `st.rerun()` die Oberfläche. Eine Revisionsnummer erneuert die Komponentenschlüssel, damit bereits behandelte Rückmeldungen nicht erneut verarbeitet werden.

**Calendar – Sequenzdiagramm**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant C as Calendar
    participant V as build_event
    participant P as persist
    participant S as Sitzungsspeicherung
    U->>C: Eingaben mit Save bestätigen
    C->>V: Titel und Zeitspanne prüfen
    alt Ungültige Eingabe
        V-->>C: ValueError
        C-->>U: Warnung anzeigen
    else Gültige Eingabe
        V-->>C: Ereignis zurückgeben
        C->>P: Aktualisierte Ereignisliste übergeben
        P->>S: save_calendar_events aufrufen
        S-->>P: Erfolgreich abgeschlossen
        P->>P: Internen Ereignisstand aktualisieren
        C-->>U: Dialog schließen und Kalender aktualisieren
    end
```

### 7.3 Wichtige Code-Snippets

```python
# [Platzhalter – durch den echten Code ersetzen]
def can_delete_folder(folder_path):
    # Ein Ordner mit Dokumenten darf nicht gelöscht werden
    return len(list_documents(folder_path)) == 0
```

Dieser Code stellt sicher, dass keine Dokumente versehentlich verloren gehen.

**Calendar – Validierung**

```python
if not title.strip():
    raise ValueError("Enter a title for your event.")

if end <= start:
    raise ValueError("The end must be after the start.")
```

`build_event()` verhindert dadurch die Übernahme eines Termins ohne Titel oder ohne positive Dauer. Neue Ereignisse erhalten eine mit `uuid4()` erzeugte ID. Beim Bearbeiten bleibt die vorhandene ID erhalten.

**Calendar – gemeinsames Ereignisformat**

```python
{
    "id": "event-1",
    "title": "Python revision",
    "start": "2026-11-25T09:00:00",
    "end": "2026-11-25T10:00:00",
    "all_day": False,
    "color": "#357565",
    "description": "Prepare exercises"
}
```

`get_calendar_events()` übersetzt das gemeinsame Format für FullCalendar. Dabei wird `all_day` zu `allDay`; die Beschreibung wird in `extendedProps["description"]` übergeben.

`save_calendar_events()` führt die umgekehrte Umwandlung durch und schreibt die sieben gemeinsamen Felder in `st.session_state["events"]`. Die Farbe wird mit `data.safe_color()` geprüft.

**Calendar – ganztägige Ereignisse und Zeitzone**

FullCalendar verwendet ein exklusives Enddatum. Ein Ereignis ausschließlich am 25. November wird beispielsweise so gespeichert:

```python
{
    "start": "2026-11-25",
    "end": "2026-11-26",
    "allDay": True
}
```

Das Formular zeigt einschließlich gewählte Tage und addiert beim Speichern einen Tag zum Enddatum.

Zeitstempel mit Zeitzone werden durch `parse_date()` nach Europe/Paris umgerechnet. Die Browserzeitzone muss dazu passen, um Zeitverschiebungen zu vermeiden.

**Calendar – Einbindung in die Hauptanwendung**

```python
render_calendar(
    events=get_calendar_events(),
    save_events=save_calendar_events,
    key="trinapp-demo" if data.demo_enabled() else "trinapp",
    focus_event=st.session_state.pop("calendar_focus", None),
    sync=True,
    read_only=data.demo_enabled(),
)
```

`focus_event` öffnet den von Home ausgewählten Termin. `sync=True` übernimmt bei erneuter Skriptausführung Änderungen aus der gemeinsamen Ereignisliste. `read_only` deaktiviert die Bearbeitung im Demonstrationsmodus.

Die interne Funktion `persist()` ruft zuerst den Speichercallback auf. Bei einer Ausnahme erscheint eine Fehlermeldung und der interne Ereignisstand bleibt unverändert. In der aktuellen Integration schreibt der Callback in die Sitzung.

### 7.4 Herleitung der Testfälle

| ID | Akzeptanzkriterium | Testfall | Resultat |
| :--- | :--- | :--- | :--- |
| *C1.1* | Unterordner können erstellt werden | Ordner „Semester 1 / Mathe“ anlegen | Ordner erscheint |
| *C1.2* | Datei zeigt Datum und Benutzername | Datei hochladen | Beide Angaben sichtbar |
| *C1.3* | Nicht-leerer Ordner nicht löschbar | Ordner mit Datei löschen | Löschen wird verweigert |
| *C1.4* | Gewichteter Durchschnitt korrekt | Noten mit Koeffizienten eintragen | Durchschnitt stimmt |
| *C1.5* | Umrechnung der Noten | Note FR → CH → DE | Werte korrekt |

**Calendar – Testfälle und erwartete Ergebnisse**

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- | :--- |
| C1.6 | Ansichten verfügbar | Month, Week, Day und List öffnen | Ereignisse erscheinen in der ausgewählten Ansicht. |
| C1.7 | Navigation funktioniert | Pfeile und Today wählen | Die Periode wechselt; Today führt zum heutigen Datum zurück. |
| C1.8 | Termin erstellen | „Python revision“ von 09:00 bis 10:00 speichern | Der Termin erscheint mit den eingegebenen Werten. |
| C1.9 | Titel erforderlich | Titel nur aus Leerzeichen speichern | Warnung erscheint; kein Termin wird angelegt. |
| C1.10 | Zeitspanne gültig | Ende gleich oder vor Beginn setzen | Das Formular verweigert die Speicherung. |
| C1.11 | Bearbeitung möglich | Titel, Farbe und Beschreibung ändern | Die gemeinsamen Daten enthalten die neuen Werte. |
| C1.12 | Verschieben möglich | Termin auf einen anderen Tag ziehen | Beginn und Ende werden angepasst. |
| C1.13 | Daueränderung möglich | Termin durch Ziehen am Rand verlängern | Die Endzeit wird aktualisiert. |
| C1.14 | Abbrechen möglich | Titel ändern und Cancel wählen | Der ursprüngliche Termin bleibt unverändert. |
| C1.15 | Löschung bestätigen | Delete und Keep event wählen | Der Termin bleibt erhalten. |
| C1.16 | Termin löschen | Delete und Yes, delete wählen | Der Termin wird aus den gemeinsamen Daten entfernt. |
| C1.17 | Ganztägige Ereignisse | Einen einzelnen und mehrere ganze Tage speichern | Genau die ausgewählten Tage werden belegt. |
| C1.18 | Home-Verknüpfung | Heutigen Termin in Today auswählen | Calendar öffnet Tagesansicht und Termindetails. |
| C1.19 | Schreibgeschützte Demo | Demo data aktivieren | Beispiele erscheinen; Änderungen sind deaktiviert. |
| C1.20 | Fehlerbehandlung | Speichercallback in einer Testumgebung fehlschlagen lassen | Fehlermeldung erscheint; interner Ereignisstand bleibt erhalten. |
| C1.21 | Zeitzonenumrechnung | UTC-Zeitstempel für Sommer und Winter verarbeiten | Die Umrechnung berücksichtigt Europe/Paris und die Zeitumstellung. |

Die eigenständige Modulvariante enthält automatisierte Tests in `projet/test_calendrier.py`. Diese prüfen Datumsumrechnung, Validierung und simulierte Interaktionen. Sie verwenden die separate Datei `calendrier.py` und eine nachgebildete Kalenderkomponente. Die Prüfung der integrierten Seite umfasst ergänzend die tatsächlichen Browserinteraktionen.

---

## 8. Dokumentation Sprint 2 (Umsetzung Ausbaustufen – Version B, Server)

Der Fokus liegt auf *Benutzerkonten, Datenbank und Cloud-Speicher*.

### 8.1 Taskliste (Schätzung in Stunden)

*US5/US6: Konten und persistente Daten*

„Als Studierende/r möchte ich ein Konto, damit meine Daten gespeichert bleiben und ich von jedem Gerät zugreifen kann.“

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | :--- |
| T2.1 | Neon-Datenbank einrichten (Tabelle users), Verbindung per psycopg | [ ] |
| T2.2 | Registrierung und Login (auth.py), Login-Pflicht auf allen Seiten über utils.setup | [ ] |
| T2.3 | Speicherung der Benutzerdaten (Notizen, Noten, Termine, Einstellungen) pro Konto (user_state.py, data.py) | [ ] |
| T2.4 | Supabase Storage für den Folder (Upload und Download) | [ ] |
| T2.5 | Branch-Merge (Pull Request #3), Konfliktlösung | [ ] |
| T2.6 | Deployment, [Session-Cookie, Einladungscode – optional] | [ ] |
| T2.7 | Tests mit Konten und Dokumentation | [ ] |

**Calendar – geplante Serveranbindung**

`user_state.py` berücksichtigt bereits die Ereignisliste unter dem Schlüssel `events`. Die aktuelle Kalenderseite verwendet jedoch den Standardwert `user_id="session"` und ruft keine eigene Login-Prüfung auf.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| CAL2.1 | Zugriff auf Calendar durch die Benutzeranmeldung schützen | 1 |
| CAL2.2 | Ereignisse des Kontos laden und Benutzer-ID übergeben | 2 |
| CAL2.3 | Änderungen dauerhaft speichern und Speicherfehler behandeln | 2 |
| CAL2.4 | Kalenderzustände beim Kontowechsel trennen | 1 |
| CAL2.5 | Wiederanmeldung, Gerätewechsel und Datenisolation prüfen | 2 |
| **Summe Calendar** | | **8** |

Diese Aufgaben konkretisieren den geplanten Kalenderanteil der Serverintegration.

### 8.2 UML-Diagramme

- *Package-Diagramm:* Ergänzung der Pakete auth, db (Neon), storage (Supabase).
- *Sequenzdiagramm:* Login → Wiederherstellen des Zustands aus der Datenbank → Speichern bei jeder Ausführung.

```mermaid
sequenceDiagram
    participant U as Benutzer
    participant A as Streamlit-App
    participant N as Neon (DB)
    participant S as Supabase Storage
    U->>A: Login (E-Mail, Passwort)
    A->>N: Zugangsdaten prüfen
    N-->>A: Benutzer + gespeicherter Zustand
    U->>A: Datei hochladen (Folder)
    A->>S: Datei speichern
    A->>N: Metadaten (Datum, Benutzername)
```

**Calendar – Zielablauf der Serverintegration**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant A as Hauptanwendung
    participant C as Calendar
    participant N as Benutzerdatenbank
    U->>A: Anmelden
    A->>A: Identität prüfen
    A->>N: Ereignisse dieses Kontos laden
    N-->>A: Gespeicherte Ereignisse
    A->>C: Ereignisse und Benutzer-ID übergeben
    U->>C: Termin ändern
    C->>A: Aktualisierte Ereignisliste übergeben
    A->>N: Ereignisse dieses Kontos speichern
    N-->>A: Speicherergebnis
```

Die Hauptanwendung übernimmt Authentifizierung und Datenzugriff. Der Kalender erhält die Ereignisse des jeweiligen Kontos und übergibt Änderungen an die Speicherlogik.

### 8.3 Wichtige Code-Snippets

```python
# [Platzhalter – durch den echten Code ersetzen]
# Zustand beim Login aus der Datenbank wiederherstellen,
# bei jeder Ausführung zurückschreiben
restore_user_state(user_id)
sync_user_state(user_id)
```

**Calendar – vorhandene Speichergrundlage**

Die Ereignisliste ist in `user_state.py` bereits berücksichtigt:

```python
PERSISTED_KEYS = (
    "notes",
    "grades",
    "stats_config",
    "events",
    "settings",
)
```

Die vorhandenen Funktionen `restore(user)` und `sync(user)` dienen dem Laden und Speichern der benutzerbezogenen Daten.

Der Kalender stellt mit `save_events` eine Schnittstelle für die aktualisierte Ereignisliste bereit. Die Hauptanwendung übernimmt Authentifizierung, Zugriffsprüfung und dauerhafte Speicherung. Der Parameter `user_id` trennt den internen Komponentenstatus, ersetzt jedoch keine Zugriffskontrolle.

Bei einer erst im nächsten Skriptdurchlauf ausgeführten Datenbanksynchronisierung wird ein Speicherfehler nicht automatisch an den zuvor abgeschlossenen Kalendercallback zurückgemeldet. Die Serverintegration muss diesen Ablauf bei der Fehlerbehandlung berücksichtigen.

### 8.4 Herleitung der Testfälle

| ID | Akzeptanzkriterium | Testfall | Resultat |
| :--- | :--- | :--- | :--- |
| *C2.1* | Konto kann erstellt werden | Registrierung mit E-Mail und Passwort | Eintrag in Tabelle users |
| *C2.2* | Seiten nur mit Login erreichbar | Seite ohne Login öffnen | Weiterleitung zum Login |
| *C2.3* | Daten bleiben erhalten | Ausloggen, wieder einloggen | Daten vorhanden |
| *C2.4* | Zugriff von anderem Gerät | Gleiches Konto auf zweitem Gerät | Gleiche Daten |
| *C2.5* | Dateien in der Cloud | Datei hochladen und herunterladen | Datei identisch |

**Calendar – Testfälle der Serverausbaustufe**

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- | :--- |
| C2.6 | Anmeldung erforderlich | Calendar ohne angemeldetes Konto öffnen | Der Zugriff auf persönliche Kalenderdaten wird verhindert. |
| C2.7 | Termine bleiben erhalten | Termin speichern, abmelden und erneut anmelden | Der gespeicherte Termin wird wieder geladen. |
| C2.8 | Daten pro Konto getrennt | Zwei unterschiedliche Testkonten verwenden | Jedes Konto erhält ausschließlich seine eigenen Ereignisse. |
| C2.9 | Gerätewechsel möglich | Dasselbe Konto auf einem zweiten Gerät öffnen | Gespeicherte Termine sind verfügbar. |
| C2.10 | Löschung dauerhaft | Termin löschen und erneut anmelden | Der gelöschte Termin erscheint nicht erneut. |
| C2.11 | Änderungen dauerhaft | Titel und Uhrzeit ändern und eine neue Sitzung öffnen | Die zuletzt gespeicherten Werte werden angezeigt. |
| C2.12 | Kontowechsel sicher | Von Konto A zu Konto B wechseln | Ereignisse und Entwürfe von Konto A erscheinen nicht in Konto B. |

---

## 9. Optional: Sprint 3 (Abschluss)

[Settings-Seite, Deployment, Finitionen, Dokumentation abschliessen.]

**Calendar – Abschluss**

Die Abschlussphase umfasst die Prüfung der integrierten Bedienung, der Navigation zwischen Home und Calendar sowie die abschließende Durchsicht der technischen Dokumentation.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| CAL3.1 | Abschließende Prüfung von Formular, Navigation und Home-Verknüpfung | 1 |
| CAL3.2 | Dokumentation und abschließende Durchsicht | 1 |
| **Summe Calendar** | | **2** |

**Gesamte Aufwandsschätzung Calendar**

| Bereich | Aufwand (h) |
| :--- | ---: |
| Vorbereitung | 4 |
| Lokale Implementierung | 20 |
| Tests und Dokumentation | 4 |
| Geplante Serverintegration | 8 |
| Abschluss | 2 |
| **Gesamt** | **38** |

Die Übersicht enthält ausschließlich den Kalenderanteil. Die detaillierten Unteraufgaben werden nicht zusätzlich zu ihren übergeordneten Aufgaben gezählt.

Mögliche spätere Erweiterungen sind wiederkehrende Ereignisse, Erinnerungen, der Import und Export von ICS-Dateien sowie die Behandlung gleichzeitiger Änderungen auf mehreren Geräten.

---

## Fazit der Arbeit

[Zusammenfassung: Welche Anforderungen wurden erfüllt? Welche Hürden gab es (z. B. Hosting, kostenlose Speicherlösung, Merge-Konflikte)? Ausblick.]

**Beitrag Calendar**

Der Kalenderteil stellt eine lokale Terminverwaltung mit Monats-, Wochen-, Tages- und Listenansicht bereit. Termine können erstellt, bearbeitet, verschoben und nach einer Bestätigung gelöscht werden. Ganztägige Ereignisse sowie Farben und Beschreibungen unterstützen die Organisation des Studienalltags.

Die Verbindung mit Today ermöglicht den direkten Zugriff auf heutige Termine von Home aus. Technische Schwerpunkte sind die Zustandsverwaltung bei Streamlit-Neuausführungen, die Behandlung exklusiver Enddaten und die Übersetzung zwischen dem gemeinsamen Ereignisformat und FullCalendar.

Die dauerhafte Speicherung pro Benutzerkonto bildet die nächste Ausbaustufe. Sie erweitert den lokalen Kalender um die Wiederherstellung nach einer Anmeldung und den Zugriff von anderen Geräten.
