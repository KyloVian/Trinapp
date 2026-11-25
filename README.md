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

**Konkretisierung für Calendar:** Studierende können Lehrveranstaltungen, Prüfungen, Lernzeiten und persönliche Termine erstellen, anzeigen, bearbeiten und löschen. Die Monats-, Wochen-, Tages- und Listenansicht ermöglichen unterschiedliche Übersichten. Die Verbindung zu Home erlaubt den direkten Zugriff auf die heutigen Termine.

### 1.3 MVP (Minimum Viable Product)

- *Frontend/Logik:* Python mit *Streamlit*.
- *Blöcke:* Home, Calendar, Folder, Grades, Training Info, Settings.
- *Version A (lokal):* ohne Konto und ohne Server, Dateiablage im lokalen Dateisystem.
- *Version B (Server):* Konten per E-Mail und Passwort, Datenbank auf *Neon (PostgreSQL)*, Dateien auf *Supabase Storage*.

**Funktionsumfang Calendar:**

- Ansichten Month, Week, Day und List.
- Navigation zur vorherigen und nächsten Periode sowie zu Today.
- Erstellung über New event, einen Klick auf ein Datum oder die Auswahl eines Zeitraums.
- Bearbeitung von Titel, Zeitraum, Farbe und Beschreibung.
- Ganztägige und mehrtägige Ereignisse.
- Verschieben und Ändern der Dauer direkt im Kalender.
- Löschung nach Bestätigung.
- Gemeinsame Termindaten mit dem Widget Today auf Home.
- Schreibgeschützter Demonstrationsmodus.

### 1.4 Randbedingungen

- Programmiersprache: *Python* (ausschliesslich).
- Versionsverwaltung: *GitHub* (Branches, Pull Requests).
- Projektorganisation: *Jira*, Vorgehensmodell *Scrum* ([3] Sprints).
- Hosting: kostenlose Lösung, Anbieter jederzeit wechselbar (Vorgabe des Professors).
- Keine Kreditkarte für die verwendeten Dienste.

Der Kalender verwendet zusätzlich das Python-Paket **streamlit-calendar**, das die auf FullCalendar basierende Oberfläche in Streamlit einbindet. Die Kalenderlogik ist in Python umgesetzt; die Bibliothek übernimmt die Darstellung im Browser.

### 1.5 Zwei Projektversionen

| | Version A – lokal | Version B – Server |
| :--- | :--- | :--- |
| Benutzerkonten | nein | ja (E-Mail + Passwort) |
| Datenhaltung | lokal / Session | Neon (PostgreSQL), pro Benutzer |
| Folder | lokaler Ordner mit Unterordnern | Supabase Storage (S3-Bucket) |
| Zugriff von anderem Gerät | nein | ja, gleiches Konto |
| Teststand | alle Tests wurden hier durchgeführt | [Tests ergänzen] |
| Calendar | Terminverwaltung mit Speicherung in der Streamlit-Sitzung | Dauerhafte Speicherung pro Konto vorgesehen; Anbindung der Kalenderseite noch zu vervollständigen |

**Teststand Calendar:** Die Testfälle der integrierten Kalenderseite sind in Kapitel 7.4 aufgeführt. Ihre tatsächlichen Ergebnisse müssen nach der Durchführung eingetragen werden.

---

## 2. Build-Anleitung

### Version A (lokal)

1. *Repository klonen:* `git clone https://github.com/[username]/[repo].git`
2. *Virtuelle Umgebung erstellen:* `python -m venv venv` und aktivieren.
3. *Abhängigkeiten installieren:* `pip install -r requirements.txt`
4. *Applikation starten:* `streamlit run app.py`

Beim ersten Start wird der lokale Ordner Folder automatisch erstellt.

**Ergänzung Calendar:**

Die integrierte Kalenderseite befindet sich in `pages/1_Calendar.py`. Im vorliegenden Repository liegt die Anwendung unter `Trinapp_LS/Trinapp_LS/`. Die Installations- und Startbefehle werden im Verzeichnis mit `app.py` und `requirements.txt` ausgeführt.

Die benötigten Kalenderabhängigkeiten sind in `requirements.txt` enthalten:

```text
streamlit==1.65.0
streamlit-calendar==1.4.0
tzdata>=2024.1
```

Nach dem Start wird **Calendar** im Menü ausgewählt. Für die lokale Terminverwaltung ist keine separate Datenbankkonfiguration erforderlich.

### Version B (Server)

1. Schritte 1–3 wie oben, Branch [version-with-account-and-server] auswählen.
2. *Neon*: Projekt erstellen, Connection-String kopieren.
3. *Supabase Storage*: Bucket erstellen, Zugangsdaten kopieren.
4. Zugangsdaten in `.streamlit/secrets.toml` bzw. `.env` eintragen (nicht in GitHub einchecken, siehe `.gitignore`): [Variablennamen ergänzen].
5. *Applikation starten:* `streamlit run app.py`

**Ergänzung Calendar:**

Für eine dauerhafte Speicherung müssen die Termine nach der Anmeldung für das jeweilige Konto geladen und Änderungen wieder in der Datenbank gespeichert werden. Die aktuelle Kalenderseite schreibt ihre gemeinsamen Ereignisdaten in `st.session_state["events"]`. Die Einrichtung der Serverdienste allein aktiviert daher noch keine dauerhafte Kalenderspeicherung.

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

Mit **Month, Week, Day und List** wird die Kalenderansicht gewechselt. Die Pfeile zeigen die vorherige oder nächste Periode. **Today** führt zum heutigen Datum zurück. Die Woche beginnt am Montag.

**Termin erstellen**

1. **New event** wählen, auf ein Datum klicken oder einen Zeitraum markieren.
2. Einen Titel und die Start- und Enddaten eingeben.
3. Die Uhrzeiten festlegen oder **All day** aktivieren.
4. Bei Bedarf eine Farbe auswählen und eine Beschreibung ergänzen.
5. Mit **Save** speichern oder mit **Cancel** abbrechen.

Der Titel darf nicht leer sein oder ausschließlich aus Leerzeichen bestehen. Bei einem Termin mit Uhrzeit muss das Ende nach dem Beginn liegen. Bei ganztägigen Ereignissen sind die im Formular ausgewählten Tage einschließlich des Enddatums gemeint.

**Termin bearbeiten**

Ein Klick auf ein Ereignis öffnet das vorausgefüllte Formular. Änderungen werden mit **Save** übernommen. Termine können außerdem direkt verschoben oder durch Ziehen am Rand in ihrer Dauer verändert werden.

**Termin löschen**

Im Bearbeitungsfenster **Delete** wählen. Erst **Yes, delete** entfernt den Termin. **Keep event** behält ihn bei.

**Formular schließen**

**Cancel**, die Schaltfläche zum Schließen und die Escape-Taste verwerfen den Formularentwurf.

**Zugriff über Home**

Ein Klick auf einen Termin im Widget **Today** öffnet die entsprechende Tagesansicht und die Termindetails in Calendar.

**Demonstrationsmodus**

**Demo data** zeigt Beispieldaten an. In diesem Modus sind die Kalenderdaten schreibgeschützt.

---

## 4. Releaseplan mit Ausbaustufen

- *Release 0.1 (Sprint 0):*
  - Projektstruktur auf GitHub, Jira-Projekt, Cahier des charges und Backlog.
  - „Hello World“ in Streamlit.
  - **Calendar:** Anforderungen und gemeinsames Ereignisformat mit Home festlegen.

- *Release 0.2 (Sprint 1 – MVP lokal):*
  - Alle Seiten (Home, Calendar, Folder, Grades, Training Info) in der lokalen Version.
  - Folder mit lokalem Dateisystem.
  - **Calendar:** Vier Ansichten, Terminformular, Eingabeprüfung, ganztägige Ereignisse, Verschieben, Ändern der Dauer und bestätigte Löschung.
  - **Calendar/Home:** Heutige Ereignisse anzeigen und vom Widget Today im Kalender öffnen.

- *Release 1.0 (Sprint 2 – Server):*
  - Benutzerkonten, Neon-Datenbank, Supabase Storage.
  - Persistente Daten pro Benutzer, Deployment.
  - **Calendar – Zielumfang:** Termine dauerhaft pro Konto speichern und nach erneuter Anmeldung wiederherstellen. Diese Anbindung ist auf der aktuellen Kalenderseite noch zu vervollständigen.

---

## 5. User Stories

| ID | User Story | Akzeptanzkriterium | Aufwand (SP) | Prio |
| :--- | :--- | :--- | :--- | :--- |
| *US0* | Als Entwicklerteam möchten wir das Projekt initial aufsetzen (GitHub, Jira, Backlog, Streamlit-Grundgerüst), damit wir effizient starten können. | Repository und Jira-Projekt existieren, alle Mitglieder haben Zugriff, die App startet lokal bei allen. | [ ] | Hoch |
| *US1* | Als Studierende/r möchte ich Dokumente in einer gemeinsamen Ordnerstruktur (Klasse > Semester > Fach) ablegen und finden. | Ordner und Unterordner können erstellt werden; Dateien zeigen Datum und Benutzername. | [ ] | Hoch |
| *US2* | Als Studierende/r möchte ich meine Noten mit Koeffizienten verwalten und in FR/CH/DE umrechnen. | Gewichteter Durchschnitt stimmt; Umrechnung zwischen den drei Systemen korrekt. | [ ] | Hoch |
| *US3* | Als Studierende/r möchte ich meine Termine in einem Kalender sehen und verwalten. | Termine können angelegt, in vier Ansichten angezeigt, bearbeitet, verschoben und nach Bestätigung gelöscht werden. Ganztägige Termine werden unterstützt. | [ ] | Mittel |
| *US4* | Als Studierende/r möchte ich Informationen zur Ausbildung und den Partnerschulen abrufen. | Seite zeigt Logo, Kontakte, drei Schulen (Foto, Adresse, Links). | [ ] | Mittel |
| *US5* | Als Studierende/r möchte ich ein Konto haben, damit meine Daten gespeichert bleiben und ich von jedem Gerät zugreifen kann. | Registrierung und Login funktionieren; Daten sind nach erneutem Login und auf anderem Gerät vorhanden. | [ ] | Hoch |
| *US6* | Als Studierende/r möchte ich, dass nur der Autor ein Dokument löschen kann. | Nur der Uploader kann sein Dokument löschen; ein Ordner mit Dokumenten kann nicht gelöscht werden. | [ ] | Mittel |

**Ergänzende Akzeptanzkriterien zu US3:**

- Ein leerer Titel und eine ungültige Zeitspanne werden im Formular abgelehnt.
- Titel, Zeitraum, Farbe und Beschreibung können geändert werden.
- Ein Abbruch des Formulars übernimmt keine Änderungen.
- Die Löschung erfordert eine zusätzliche Bestätigung.
- Ein heutiger Termin kann von Home aus geöffnet werden.
- Im Demonstrationsmodus ist keine Bearbeitung möglich.

---

## 6. Dokumentation Sprint 0 (Vorbereitung & Setup)

Der Sprint 0 schuf die organisatorische und technische Basis.

### Tätigkeiten in Sprint 0

- *Anforderungsanalyse:* Cahier des charges, User Stories, MVP-Umfang.
- *Schätzung & Priorisierung:* Story Points, Backlog als CSV für Jira.
- *Infrastruktur-Setup:* GitHub-Repository mit Collaborators, Jira-Projekt.
- *Lokales Setup:* Repository geklont, Streamlit-App läuft bei allen Mitgliedern.

**Ergänzung Calendar – Vorbereitung:**

- Bedienaktionen und Pflichtfelder der Terminverwaltung definieren.
- `streamlit-calendar` als Kalenderkomponente einplanen.
- Das gemeinsame Ereignisformat zwischen Calendar und Home abstimmen.
- Die Übergabe einer Ereignis-ID für die Navigation von Today zu Calendar vorsehen.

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

Die Kalenderaufgaben sind bei der endgültigen Sprintzuordnung mit dem tatsächlichen Jira-Verlauf abzugleichen.

---

## 7. Dokumentation Sprint 1 (Umsetzung MVP – Version A, lokal)

Realisiert wurde die vollständige lokale Version ohne Konto und ohne Server. *Alle Tests wurden an dieser Version durchgeführt.*

**Ergänzung zum Teststand Calendar:** Die nachfolgend ergänzten Kalendertests sind Abnahmeszenarien. Ihre Ausführung und Ergebnisse sind für die integrierte Kalenderseite noch einzutragen.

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
| T1.6 | Seite Calendar: vier Ansichten, Terminverwaltung und Verbindung zu Home | [ ] |
| T1.7 | Seite Training Info: Logo, Kontakte, drei Schulen (DHBW Lörrach, FHNW Muttenz, IUT Mulhouse) | [ ] |
| T1.8 | Home: Semesterfortschritt und Tagesaufgaben | [ ] |
| T1.9 | Tests (manuell und Unit-Tests) und Dokumentation (Diagramme) | [ ] |

**Detaillierung von T1.6 – Calendar**

Die Unterkennungen dienen der Dokumentation und können den tatsächlichen Jira-Aufgaben zugeordnet werden.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | :--- |
| T1.6a | Kalenderansichten und Navigation einbinden | [ ] |
| T1.6b | Formular für Erstellung und Bearbeitung implementieren | [ ] |
| T1.6c | Titel, Zeitspanne und ganztägige Ereignisse verarbeiten | [ ] |
| T1.6d | Verschieben und Ändern der Dauer behandeln | [ ] |
| T1.6e | Löschung mit Bestätigung und Abbruch des Formulars umsetzen | [ ] |
| T1.6f | Datenformat mit Home verbinden und calendar_focus behandeln | [ ] |
| T1.6g | Demonstrationsmodus und Fehlerbehandlung integrieren | [ ] |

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

**Ergänzung Calendar – tatsächliche Modulstruktur**

Die Kalenderumsetzung besteht aus Funktionen und Modulen. Die folgenden Pfade sind relativ zum Anwendungsverzeichnis `Trinapp_LS/Trinapp_LS/`.

| Modul | Verantwortung |
| :--- | :--- |
| `pages/1_Calendar.py` | Kalenderdarstellung, Formular, Validierung und Datenadapter |
| `data.py` | Gemeinsame Ereignisse lesen, heutige Termine auswählen und Farben prüfen |
| `widgets/today.py` | Termine auf Home anzeigen und ausgewählten Termin öffnen |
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

`render_calendar()` verwaltet die interne Ereignisliste, einen möglichen Formularentwurf und den Komponentenstatus in `st.session_state`. Eine Revisionsnummer erneuert nach verarbeiteten Aktionen die Komponentenschlüssel, damit alte Rückmeldungen nicht erneut verarbeitet werden.

Die Kalenderbibliothek meldet vier Interaktionstypen:

- `dateClick`: Formular für ein ausgewähltes Datum vorbereiten.
- `select`: Formular für einen ausgewählten Zeitraum vorbereiten.
- `eventClick`: Vorhandenen Termin öffnen.
- `eventChange`: Verschiebung oder Änderung der Dauer übernehmen.

**Sequenzdiagramm Calendar – Termin erstellen**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant C as Calendar
    participant V as build_event
    participant P as persist
    participant S as Sitzungsspeicherung
    U->>C: Eingaben bestätigen mit Save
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

Der folgende Ausschnitt stammt aus `build_event()`:

```python
if not title.strip():
    raise ValueError("Enter a title for your event.")

if end <= start:
    raise ValueError("The end must be after the start.")
```

Diese Prüfungen verhindern, dass das Formular einen Termin ohne Titel oder ohne positive Dauer speichert. Bei neuen Ereignissen wird eine ID mit `uuid4()` erzeugt. Bei Änderungen bleibt die vorhandene ID erhalten.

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

`get_calendar_events()` übersetzt das gemeinsame Format für FullCalendar: `all_day` wird zu `allDay`, und die Beschreibung wird in `extendedProps["description"]` übergeben.

`save_calendar_events()` führt die umgekehrte Umwandlung durch und schreibt die sieben gemeinsamen Felder in `st.session_state["events"]`. Zusätzliche Metadaten benötigen daher auch eine Erweiterung dieses Adapters.

**Calendar – ganztägige Ereignisse**

FullCalendar verwendet ein exklusives Enddatum. Ein Ereignis ausschließlich am 25. November wird mit folgenden Werten gespeichert:

```python
{
    "start": "2026-11-25",
    "end": "2026-11-26",
    "allDay": True
}
```

Das Formular zeigt einschließlich gewählte Tage und addiert beim Speichern einen Tag zum Enddatum.

`parse_date()` wandelt Zeitstempel mit Zeitzone nach `Europe/Paris` um. Der Kalender verwendet die lokale Browserzeitzone; diese muss dazu passen, um Zeitverschiebungen zu vermeiden.

**Calendar – Einbindung in die Seite**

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

`focus_event` öffnet den von Home ausgewählten Termin. `sync=True` übernimmt bei erneuter Skriptausführung Änderungen aus der gemeinsamen Ereignisliste. Dies stellt keine geräteübergreifende Echtzeitsynchronisierung dar.

Die interne Funktion `persist()` ruft zuerst den Speichercallback auf. Bei einer Ausnahme bleibt der interne Ereignisstand unverändert und eine Fehlermeldung erscheint.

### 7.4 Herleitung der Testfälle

| ID | Akzeptanzkriterium | Testfall | Resultat |
| :--- | :--- | :--- | :--- |
| *C1.1* | Unterordner können erstellt werden | Ordner „Semester 1 / Mathe“ anlegen | Ordner erscheint |
| *C1.2* | Datei zeigt Datum und Benutzername | Datei hochladen | Beide Angaben sichtbar |
| *C1.3* | Nicht-leerer Ordner nicht löschbar | Ordner mit Datei löschen | Löschen wird verweigert |
| *C1.4* | Gewichteter Durchschnitt korrekt | Noten mit Koeffizienten eintragen | Durchschnitt stimmt |
| *C1.5* | Umrechnung der Noten | Note FR → CH → DE | Werte korrekt |

**Ergänzung Calendar**

Die erwarteten Ergebnisse werden getrennt von den noch einzutragenden tatsächlichen Resultaten angegeben.

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis | Resultat |
| :--- | :--- | :--- | :--- | :--- |
| C1.6 | Ansichten verfügbar | Month, Week, Day und List öffnen | Termine erscheinen in der gewählten Ansicht. | [ergänzen] |
| C1.7 | Termin anlegen | Termin mit Titel von 09:00 bis 10:00 speichern | Termin erscheint im Kalender. | [ergänzen] |
| C1.8 | Titel erforderlich | Titel nur aus Leerzeichen speichern | Warnung; kein Termin wird angelegt. | [ergänzen] |
| C1.9 | Gültige Zeitspanne erforderlich | Ende gleich oder vor Beginn setzen | Formular verweigert die Speicherung. | [ergänzen] |
| C1.10 | Bearbeitung möglich | Titel, Farbe und Beschreibung ändern | Änderungen werden übernommen. | [ergänzen] |
| C1.11 | Verschieben und Daueränderung möglich | Termin ziehen und anschließend verlängern | Start- und Endwerte werden aktualisiert. | [ergänzen] |
| C1.12 | Löschung muss bestätigt werden | Delete und Keep event wählen | Termin bleibt erhalten. | [ergänzen] |
| C1.13 | Bestätigte Löschung möglich | Delete und Yes, delete wählen | Termin wird aus den gemeinsamen Daten entfernt. | [ergänzen] |
| C1.14 | Ganztägige Ereignisse korrekt | Einzelnen und mehrere ganze Tage auswählen | Genau die ausgewählten Tage werden belegt. | [ergänzen] |
| C1.15 | Verbindung zu Home funktioniert | Heutigen Termin in Today auswählen | Tagesansicht und Termindetails werden geöffnet. | [ergänzen] |
| C1.16 | Demo ist schreibgeschützt | Demo data aktivieren | Beispiele sichtbar; Bearbeitung deaktiviert. | [ergänzen] |
| C1.17 | Speicherfehler wird behandelt | Speichercallback in einer Testumgebung fehlschlagen lassen | Fehlermeldung; interner Ereignisstand bleibt erhalten. | [ergänzen] |

Die eigenständige Kalender-Modulvariante besitzt automatisierte Tests in `projet/test_calendrier.py`. Diese prüfen unter anderem Datumsumrechnung, Validierung und simulierte Interaktionen. Sie importieren die separate Datei `calendrier.py` und ersetzen die Kalenderkomponente durch einen Mock. Sie ersetzen deshalb nicht die Abnahme der integrierten Seite und der tatsächlichen Browserinteraktionen.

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

**Ergänzung zu T2.2 und T2.3 – Calendar**

Das Modul `user_state.py` führt `events` bereits unter den zu speichernden Schlüsseln. Die aktuelle Kalenderseite und ihre Seiteneinrichtung rufen jedoch keine Login-Prüfung auf. Der Kalender verwendet außerdem den Standardwert `user_id="session"`.

Für die vollständige Serveranbindung sind daher folgende Schritte erforderlich:

- Zugriff auf Calendar durch die Authentifizierung der Hauptanwendung schützen.
- Ereignisse des angemeldeten Kontos vor der Kalenderdarstellung laden.
- Die tatsächliche Benutzer-ID an den Kalender übergeben.
- Kalenderzustände bei einem Kontowechsel sauber trennen.
- Terminänderungen dauerhaft speichern und Speicherfehler behandeln.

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

**Ergänzung Calendar – vorgesehener Serverablauf**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant A as Hauptanwendung
    participant C as Calendar
    participant N as Neon (DB)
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

Dieses ergänzende Diagramm beschreibt den Zielablauf nach vollständiger Kontoanbindung.

### 8.3 Wichtige Code-Snippets

```python
# [Platzhalter – durch den echten Code ersetzen]
# Zustand beim Login aus der Datenbank wiederherstellen,
# bei jeder Ausführung zurückschreiben
restore_user_state(user_id)
sync_user_state(user_id)
```

**Ergänzung Calendar – vorhandene Speichergrundlage**

In `user_state.py` ist die gemeinsame Ereignisliste bereits berücksichtigt:

```python
PERSISTED_KEYS = ("notes", "grades", "stats_config", "events", "settings")
```

Die vorhandenen Funktionen heißen `restore(user)` und `sync(user)`. Sie dienen dem Laden und Speichern der benutzerbezogenen Sitzungsdaten. Ihre Einbindung auf der Kalenderseite muss noch vervollständigt werden.

Eine erst beim nächsten Skriptdurchlauf ausgeführte Datenbanksynchronisierung meldet einen Speicherfehler nicht automatisch an den zuvor abgeschlossenen Kalendercallback zurück. Diese Fehlerbehandlung muss bei der Serverintegration berücksichtigt werden.

### 8.4 Herleitung der Testfälle

| ID | Akzeptanzkriterium | Testfall | Resultat |
| :--- | :--- | :--- | :--- |
| *C2.1* | Konto kann erstellt werden | Registrierung mit E-Mail und Passwort | Eintrag in Tabelle users |
| *C2.2* | Seiten nur mit Login erreichbar | Seite ohne Login öffnen | Weiterleitung zum Login |
| *C2.3* | Daten bleiben erhalten | Ausloggen, wieder einloggen | Daten vorhanden |
| *C2.4* | Zugriff von anderem Gerät | Gleiches Konto auf zweitem Gerät | Gleiche Daten |
| *C2.5* | Dateien in der Cloud | Datei hochladen und herunterladen | Datei identisch |

**Ergänzung Calendar – nach vollständiger Serveranbindung auszuführen**

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis | Resultat |
| :--- | :--- | :--- | :--- | :--- |
| C2.6 | Kalender erfordert Anmeldung | Calendar ohne Login öffnen | Zugriff wird verhindert. | [ergänzen] |
| C2.7 | Termine bleiben erhalten | Termin speichern, abmelden und erneut anmelden | Termin wird wieder geladen. | [ergänzen] |
| C2.8 | Termine sind pro Konto getrennt | Zwei Testkonten verwenden | Jedes Konto sieht ausschließlich seine Termine. | [ergänzen] |
| C2.9 | Gerätewechsel möglich | Dasselbe Konto auf einem zweiten Gerät öffnen | Gespeicherte Termine sind verfügbar. | [ergänzen] |
| C2.10 | Löschung bleibt gespeichert | Termin löschen und erneut anmelden | Gelöschter Termin erscheint nicht erneut. | [ergänzen] |

---

## 9. Optional: Sprint 3 (Abschluss)

[Settings-Seite, Deployment, Finitionen, Dokumentation abschliessen.]

**Ergänzung Calendar:**

- Manuelle Abnahme der integrierten Kalenderseite durchführen.
- Verbindung zwischen Today und Calendar prüfen.
- Dauerhafte Speicherung nach Wiederanmeldung und Gerätewechsel überprüfen.
- Testergebnisse und tatsächliche Arbeitsstunden in der Dokumentation ergänzen.

Mögliche spätere Erweiterungen sind wiederkehrende Ereignisse, Erinnerungen, der Import und Export von ICS-Dateien sowie die Behandlung gleichzeitiger Änderungen auf mehreren Geräten.

---

## Fazit der Arbeit

[Zusammenfassung: Welche Anforderungen wurden erfüllt? Welche Hürden gab es (z. B. Hosting, kostenlose Speicherlösung, Merge-Konflikte)? Ausblick.]

**Beitrag Calendar:**

Der Kalenderteil bietet eine lokale Terminverwaltung mit Monats-, Wochen-, Tages- und Listenansicht. Termine können erstellt, bearbeitet, verschoben und nach einer Bestätigung gelöscht werden. Ganztägige Ereignisse sowie Farben und Beschreibungen ergänzen die Planung. Die Verbindung zum Widget Today ermöglicht den direkten Zugriff auf die heutigen Termine von der Startseite aus.

Technische Schwerpunkte sind die Zustandsverwaltung bei Streamlit-Neuausführungen, die Verarbeitung exklusiver Enddaten und die Übersetzung zwischen dem gemeinsamen Ereignisformat und FullCalendar.

Für die Serverversion bleibt die vollständige Anbindung der Kalenderseite an Benutzerkonten und dauerhafte Speicherung abzuschließen. Die abschließenden Tests müssen insbesondere Wiederanmeldung, Gerätewechsel und die Trennung der Daten verschiedener Konten prüfen.
