# Projektdokumentation: Trinapp – Ergänzungen Home, Grundstruktur, Demo data und Settings

> Dieses Dokument enthält ausschließlich die Abschnitte, die für Home in die gemeinsame Dokumentation (README.md) eingefügt wurden. Jeder Abschnitt steht dort unter dem Kapitel mit derselben Nummer.
> Für Home sind die Stunden und Story Points geschätzt. Die Testfälle beschreiben die erwarteten Ergebnisse.

---

## 1. Einleitung, Ziele, Randbedingungen

### 1.2 Ziele

**Home**

Home ist die Startseite und der Einstiegspunkt der App. Sie zeigt den Semesterfortschritt und die heutigen Termine; ein Klick auf einen Termin öffnet ihn im Calendar. Zu Home gehört die Grundstruktur, die alle Blöcke verbindet: das gemeinsame Seitengerüst mit Menü, das Kartensystem der Startseite und der Datenvertrag in `data.py`. In Settings werden Beginn und Ende des Semesters festgelegt. Der Schalter Demo data füllt die App mit Beispieldaten, um sie vorzuführen und zu testen.

### 1.3 MVP (Minimum Viable Product)

**Funktionsumfang Home**

- Kopfzeile mit Logo, Titel und heutigem Datum.
- Karte Semester progress: Fortschritt in Prozent, Balken, verbleibende Tage oder Status und Zeitraum des Semesters.
- Karte Today: heutige Termine, ganztägige zuerst, danach nach Beginn sortiert; ein Klick öffnet den Termin im Calendar.
- Kartenraster, das über die Liste `LAYOUT` in `app.py` konfiguriert wird.
- Gemeinsame Seiteneinrichtung `setup()` mit Menü; das Menü zeigt nur Seiten, deren Datei vorhanden ist.
- Settings: Eingabe und Prüfung der Semesterdaten mit Vorschau des Balkens.
- Demo data: Beispielsemester und Beispieltermine, ohne die eigenen Daten zu verändern.

### 1.5 Zwei Projektversionen

| | Version A – lokal | Version B – Server |
| :--- | :--- | :--- |
| Home / Settings | Semesterdaten und Termine aus der Streamlit-Sitzung | Dauerhafte Speicherung pro Benutzerkonto als geplante Ausbaustufe |

---

## 2. Build-Anleitung

### Version A (lokal)

**Home**

Home ist die Hauptdatei `app.py`, über die die App immer gestartet wird. Für Home, Settings und Demo data ist keine Konfiguration erforderlich.

Neue Karte auf Home: eine Datei in `widgets/` mit `TITLE` und `render()` anlegen (optional `PAGE`, `LINK_LABEL` und `CSS`) und ihren Namen in `LAYOUT` in `app.py` eintragen.

### Version B (Server)

**Home**

Home und Settings verlangen noch keine Anmeldung. Die Login-Pflicht über `setup()` und die Speicherung der Semesterdaten pro Konto gehören zur Serverausbaustufe in Kapitel 8.

---

## 3. Kurze Bedienungsanleitung

7. *Settings:* Beginn und Ende des Semesters festlegen.

### Home – detaillierte Bedienung

**Menü**

Das Menü in der Seitenleiste führt zu allen Seiten. Darunter befindet sich der Schalter Demo data.

**Semester progress**

Die Karte zeigt den Fortschritt in Prozent und als Balken, die verbleibenden Tage sowie Beginn und Ende des Semesters. Vor Semesterbeginn erscheint *Starts on …*, nach Semesterende *Semester finished*. Ohne gespeicherte Daten verweist die Karte auf Settings.

**Today**

Die Karte listet die heutigen Termine auf: zuerst ganztägige (*All day*), danach die übrigen nach Uhrzeit. Ein Klick öffnet den Termin im Calendar. Ohne Termine erscheint *Nothing planned today*.

**Settings**

Start date und End date wählen und mit Save dates speichern. Fehlt ein Datum oder liegt das Ende nicht nach dem Beginn, erscheint eine Fehlermeldung. Die Vorschau zeigt denselben Balken wie Home.

**Demo data**

Der Schalter zeigt auf Home ein Beispielsemester (seit 45 Tagen laufend, noch 75 Tage) und drei Beispieltermine für heute. Die eigenen Daten bleiben unverändert und erscheinen nach dem Ausschalten wieder.

---

## 4. Releaseplan mit Ausbaustufen

- *Release 0.1 (Sprint 0):*
  - **Home:** Seitenstruktur mit Menü und Datenvertrag zwischen den Blöcken festlegen.

- *Release 0.2 (Sprint 1 – MVP lokal):*
  - **Home:** Seitengerüst mit Menü, Kartensystem, Karte Semester progress, Settings (Semesterdaten) und Demo data.

- *Release 1.0 (Sprint 2 – Server):*
  - **Home/Settings:** Geplante Login-Pflicht über `setup()` und Speicherung der Semesterdaten pro Konto.

---

## 5. User Stories

| ID | User Story | Akzeptanzkriterium | Aufwand (SP) | Prio |
| :--- | :--- | :--- | :--- | :--- |
| *US7* | Als Studierende/r möchte ich auf der Startseite meinen Semesterfortschritt und meine heutigen Termine sehen. | Home zeigt Prozent, Status und Zeitraum des Semesters sowie die heutigen Termine; ein Klick öffnet den Termin im Calendar. | **5** | Hoch |
| *US8* | Als Studierende/r möchte ich Beginn und Ende meines Semesters festlegen, damit der Fortschrittsbalken stimmt. | Gültige Daten werden übernommen; fehlende Daten und ein Ende vor oder am Beginn werden abgelehnt. | **2** | Mittel |
| *US9* | Als Entwicklerteam möchten wir die App mit Beispieldaten vorführen können. | Demo data füllt Semester und heutige Termine; die eigenen Daten bleiben unverändert. | **2** | Mittel |

**Ergänzende Akzeptanzkriterien zu US0 (Grundstruktur)**

- Jede Seite ruft zuerst `setup()` auf und zeigt dasselbe Menü.
- Menü und Kartenlinks zeigen nur Seiten, deren Datei vorhanden ist.

**Home-Anteil von US5**

| ID | User Story | Akzeptanzkriterium | Aufwand (SP) | Prio |
| :--- | :--- | :--- | :--- | :--- |
| US5-HOME | Als angemeldete Person möchte ich, dass meine Semesterdaten gespeichert bleiben. | Semesterdaten werden pro Konto gespeichert, nach der Anmeldung geladen und zwischen Konten getrennt; Demo data wird nicht gespeichert. | **3** | Hoch |

Home wird mit **9 SP**, seine Serveranbindung mit **3 SP** geschätzt.

---

## 6. Dokumentation Sprint 0 (Vorbereitung & Setup)

**Home – Vorbereitung**

Die Vorbereitung umfasst die Anforderungen an Home (Spezifikation 3.1) und Settings (3.6), die Seitenstruktur mit gemeinsamem Menü und den Datenvertrag zwischen den Blöcken. Home liest die Daten der anderen Blöcke über `data.py`:

| Schlüssel in `st.session_state` | Inhalt | Geschrieben von |
| :--- | :--- | :--- |
| `settings` | `{"semester_start": date, "semester_end": date}` | Settings |
| `events` | Ereignisse im gemeinsamen Format (Kapitel 7.3) | Calendar |
| `calendar_focus` | ID des auf Home angeklickten Termins | Home (Today) |
| `demo` | Zustand des Schalters Demo data | `utils.setup()` |

Mit diesem Vertrag und Demo data kann Home entwickelt und vorgeführt werden, bevor Calendar und Settings fertig sind.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| HOME0.1 | Anforderungen an Home und Settings definieren | 1 |
| HOME0.2 | Datenvertrag zwischen den Blöcken festlegen | 1 |
| HOME0.3 | Seitenstruktur und Menü festlegen | 1 |
| **Summe Home** | | **3** |

---

## 7. Dokumentation Sprint 1 (Umsetzung MVP – Version A, lokal)

### 7.1 Taskliste (Schätzung in Stunden)

**Detaillierung von T1.8 – Home, Grundstruktur, Settings und Demo data**

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| T1.8a | Seitengerüst: `setup()`, Menü `NAV`, `page_exists()` | 2 |
| T1.8b | Kartensystem: `render_layout()`, `render_card()`, Kartenstil | 3 |
| T1.8c | Kopfzeile mit Logo und Datum | 1 |
| T1.8d | Karte Semester progress: Berechnung, Status, Farbverlauf | 3 |
| T1.8e | Karte Today: Sortierung, Zeitangabe, Verknüpfung mit Calendar | 3 |
| T1.8f | Datenvertrag und Funktionen in `data.py` | 2 |
| T1.8g | Settings: Semesterdaten mit Prüfung und Vorschau | 2 |
| T1.8h | Demo data: Schalter und Beispieldaten | 2 |
| **Summe T1.8** | | **18** |

Mit dem Home-Anteil von T1.9 (Testfälle 2 h, Dokumentation 2 h) beträgt der geschätzte Aufwand für Home in Sprint 1 **22 Stunden**.

### 7.2 UML-Diagramme

- *Package-Diagramm:* Module pages/, widgets/, utils, data, storage, config.

**Home – Modulübersicht**

| Modul | Verantwortung |
| :--- | :--- |
| `app.py` | Kopfzeile und Kartenraster `LAYOUT` |
| `utils.py` | Seiteneinrichtung `setup()`, Menü `NAV`, Schalter Demo data |
| `widgets/__init__.py` | Karten laden und im Raster darstellen |
| `widgets/semester.py` | Fortschrittsbalken, auch für die Vorschau in Settings |
| `widgets/today.py` | Heutige Termine anzeigen und an Calendar weiterleiten |
| `data.py` | Semesterdaten, Ereignisse, Demo-Daten und Berechnungen |
| `pages/4_Set_Semester.py` | Settings: Formular und Vorschau |

**Home – Klassendiagramm**

```mermaid
classDiagram
    direction TB

    class app {
        <<module>>
        +LAYOUT : list
        +logo_data_uri() str
    }
    class utils {
        <<module>>
        +NAV : list
        +page_exists(page) bool
        +setup(title) void
    }
    class widgets {
        <<module>>
        +available() list
        +render_layout(layout) void
        +render_card(name) void
    }
    class Widget {
        <<interface>>
        +TITLE : str
        +PAGE : str [0..1]
        +LINK_LABEL : str [0..1]
        +render() void
    }
    class semester {
        <<module>>
        +draw(start, end, empty_text) void
        +render() void
    }
    class today {
        <<module>>
        +render() void
        +md_escape(text) str
    }
    class Set_Semester {
        <<page>>
    }
    class data {
        <<module>>
        +get_semester() tuple
        +save_semester(start, end) void
        +events_on(day) list
        +semester_progress(start, end, today) tuple
        +safe_color(value) str
        +demo_enabled() bool
        -_demo_events() list
    }
    class SessionState {
        +demo : bool
        +calendar_focus : str [0..1]
    }
    class Settings {
        +semester_start : date
        +semester_end : date
    }
    class Event {
        +id : str
        +title : str
        +start : str
        +end : str [0..1]
        +all_day : bool
        +color : str
        +description : str
    }

    app ..> utils : «use»
    app ..> widgets : «use»
    widgets "1" --> "1..*" Widget : lädt
    Widget <|.. semester
    Widget <|.. today
    semester ..> data : «use»
    today ..> data : «use»
    Set_Semester ..> data : «use»
    data ..> SessionState : «use»
    SessionState "1" *-- "0..1" Settings
    SessionState "1" *-- "0..*" Event
```

Die Module sind als Klassen mit dem Stereotyp «module» dargestellt, die Seite Settings mit «page». `semester` und `today` realisieren die Schnittstelle `Widget` (gestrichelte Linie mit hohlem Dreieck): Jede Karte mit `TITLE` und `render()` ist dadurch austauschbar. `widgets` lädt eine oder mehrere Karten (gerichtete Assoziation mit Multiplizität 1 zu 1..*). Die gestrichelten Pfeile «use» sind Abhängigkeiten. `SessionState` enthält höchstens einen Eintrag `Settings` und beliebig viele `Event`-Einträge (Komposition: In Version A existieren sie nicht ohne die Sitzung); die Ereignisse schreibt Calendar. Ein führender Unterstrich kennzeichnet in Python eine private Funktion (−). Zur Übersicht nicht eingezeichnet: Alle Seiten rufen `utils.setup()` auf, und Settings verwendet `semester.draw()` für die Vorschau.

**Home – Aktivitätsdiagramm: Startseite anzeigen**

```mermaid
stateDiagram-v2
    direction TB
    state "Seite einrichten: Menü und Schalter Demo data" as Einrichten
    state demo <<choice>>
    state "Beispieldaten verwenden" as Beispiel
    state "Gespeicherte Daten verwenden" as Gespeichert
    state quelle <<choice>>
    state "Kopfzeile anzeigen: Logo, Titel, Datum" as Kopf
    state karten <<fork>>
    state "Semesterdaten lesen" as SemLesen
    state semOk <<choice>>
    state "Hinweis auf Settings anzeigen" as Hinweis
    state "Fortschritt berechnen" as Berechnen
    state "Prozent, Status und Balken anzeigen" as Balken
    state semEnde <<choice>>
    state "Heutige Termine lesen" as TermLesen
    state termOk <<choice>>
    state "Nothing planned today anzeigen" as Leer
    state "Termine sortieren: ganztägige zuerst" as Sortieren
    state "Termine als Schaltflächen anzeigen" as Liste
    state termEnde <<choice>>
    state fertig <<join>>

    [*] --> Einrichten
    Einrichten --> demo
    demo --> Beispiel : [Demo data an]
    demo --> Gespeichert : [Demo data aus]
    Beispiel --> quelle
    Gespeichert --> quelle
    quelle --> Kopf
    Kopf --> karten
    karten --> SemLesen
    karten --> TermLesen
    SemLesen --> semOk
    semOk --> Hinweis : [Daten fehlen oder Ende ≤ Beginn]
    semOk --> Berechnen : [Daten gültig]
    Berechnen --> Balken
    Hinweis --> semEnde
    Balken --> semEnde
    TermLesen --> termOk
    termOk --> Leer : [keine Termine]
    termOk --> Sortieren : [Termine vorhanden]
    Sortieren --> Liste
    Leer --> termEnde
    Liste --> termEnde
    semEnde --> fertig
    termEnde --> fertig
    fertig --> [*]
```

Das Diagramm zeigt den Ablauf beim Öffnen von Home mit Startknoten, Aktionen, Entscheidungsknoten (Bedingungen in eckigen Klammern), Zusammenführungen, Gabelung und Synchronisation der beiden unabhängigen Karten sowie dem Endknoten. Mermaid besitzt keinen eigenen Typ für Aktivitätsdiagramme; die Knoten werden deshalb mit `stateDiagram-v2` gezeichnet.

**Settings und Home – Sequenzdiagramm**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant S as Settings
    participant D as data.py
    participant H as Home
    U->>+S: Start- und Enddatum eingeben, Save dates
    S->>+D: save_semester(start, end)
    D--)-S: Daten gespeichert
    S--)-U: Meldung und Vorschau
    U->>+H: Home öffnen
    H->>+D: get_semester()
    D--)-H: start, end
    H->>+D: semester_progress(start, end, heute)
    D--)-H: Anteil, verbleibende Tage
    H--)-U: Prozent, Status und Balken
```

Synchrone Nachrichten sind durchgezogene Pfeile mit gefüllter Spitze, Antworten gestrichelte Pfeile mit offener Spitze. Die Prüfung ungültiger Eingaben ist eine Verzweigung und gehört deshalb in kein Sequenzdiagramm; sie ist in Kapitel 7.3 (`save_semester()`) und in den Testfällen C1.32 und C1.33 beschrieben.

### 7.3 Wichtige Code-Snippets

**Home – Kartenraster**

```python
LAYOUT = [
    [("semester", 3), ("today", 2)],   # (Kartenname, relative Breite)
]
```

Jeder Name entspricht einer Datei in `widgets/`. `render_card()` lädt das Modul, zeichnet den Kartenkopf mit `TITLE` und einem Link zu `PAGE`, sofern diese Seite existiert, und ruft `render()` auf. Ein unbekannter Name erzeugt eine Fehlermeldung mit den verfügbaren Karten.

**Grundstruktur – Seiteneinrichtung und Demo data**

```python
def setup(title):
    st.set_page_config(page_title=title, layout="wide")
    with st.sidebar:
        st.title("Menu")
        for label, page in NAV:
            if page_exists(page):  # unfertige Seiten erscheinen nicht im Menü
                st.page_link(page, label=label)
        st.divider()
        st.session_state["demo"] = st.toggle(
            "Demo data", value=st.session_state.get("demo", False),
        )  # Hilfetext gekürzt
```

`data.demo_enabled()` liest diesen Zustand. Ist er aktiv, liefern `get_semester()` und `list_events()` Beispieldaten; die gespeicherten Daten werden nicht verändert.

**Home – Semesterfortschritt**

```python
def semester_progress(start, end, today):
    if not start or not end or end <= start:
        return None
    ratio = (today - start).days / (end - start).days
    return min(max(ratio, 0.0), 1.0), max((end - today).days, 0)
```

Der Anteil wird auf 0 bis 100 % begrenzt. Bei fehlenden Daten zeigt die Karte den Hinweis auf Settings. Für die heutigen Termine berücksichtigt `occurs_on()` das exklusive Enddatum von FullCalendar, und `safe_color()` lässt nur Farben im Format `#RRGGBB` in das CSS der Karte.

**Settings – Prüfung der Semesterdaten**

```python
def save_semester(start, end):
    if not start or not end:
        raise ValueError("Pick both a start and an end date.")
    if end <= start:
        raise ValueError("The end date must come after the start date.")
    settings = st.session_state.setdefault("settings", {})
    settings["semester_start"], settings["semester_end"] = start, end
```

Die Vorschau in Settings verwendet `semester.draw()`, also denselben Balken wie Home.

### 7.4 Herleitung der Testfälle

**Home – Testfälle und erwartete Ergebnisse**

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- | :--- |
| C1.22 | Home startet | App mit `app.py` starten | Logo, Titel *Trinapp* und heutiges Datum erscheinen, darunter die Karten Semester progress und Today. |
| C1.23 | Hinweis ohne Semesterdaten | Home ohne gespeicherte Semesterdaten öffnen | Die Karte verweist auf Settings. |
| C1.24 | Laufendes Semester | Beginn heute −10 Tage, Ende heute +30 Tage speichern | *25%* und *30 days left*. |
| C1.25 | Semester noch nicht begonnen | Beginn in der Zukunft speichern | *0%* und *Starts on …* mit dem Startdatum. |
| C1.26 | Semester beendet | Ende in der Vergangenheit speichern | *100%* und *Semester finished*. |
| C1.27 | Keine Termine | Home ohne Termine für heute öffnen | *Nothing planned today* erscheint. |
| C1.28 | Reihenfolge und Zeitangabe | Einen ganztägigen und zwei Termine mit Uhrzeit für heute anlegen | Der ganztägige Termin steht oben mit *All day*, danach die übrigen nach Beginn, z. B. *08:15 – 09:45*. |
| C1.29 | Exklusives Enddatum | Ganztägigen Termin vom 25. bis 26. anlegen | Der Termin erscheint am 25. und 26., aber nicht am 27. |
| C1.30 | Sonderzeichen im Titel | Termin mit dem Titel `**Exam** [1]` anlegen | Der Titel erscheint wörtlich, ohne Formatierung. |
| C1.31 | Semesterdaten speichern | Gültige Daten in Settings speichern | *Semester dates saved* erscheint; Vorschau und Home zeigen die neuen Daten. |
| C1.32 | Ende nach Beginn | Ende gleich oder vor Beginn speichern | *The end date must come after the start date.*; nichts wird gespeichert. |
| C1.33 | Beide Daten erforderlich | Nur ein Datum eingeben und speichern | *Pick both a start and an end date.*; nichts wird gespeichert. |
| C1.34 | Demo data einschalten | Schalter Demo data aktivieren | Home zeigt *38%*, *75 days left* und drei Beispieltermine, *Exam registration deadline* zuerst. |
| C1.35 | Eigene Daten bleiben erhalten | Demo data wieder ausschalten | Die eigenen Semesterdaten und Termine erscheinen unverändert. |
| C1.36 | Fehlende Seite | Datei einer Seite vorübergehend umbenennen | Menüeintrag und Kartenlink verschwinden; die App läuft ohne Fehler. |

Die Verknüpfung zwischen Today und Calendar wird in C1.18 geprüft.

---

## 8. Dokumentation Sprint 2 (Umsetzung Ausbaustufen – Version B, Server)

### 8.1 Taskliste (Schätzung in Stunden)

**Home – geplante Serveranbindung**

`user_state.py` berücksichtigt bereits `settings` und `events`, aber `restore()` und `sync()` werden noch auf keiner Seite aufgerufen. Da jede Seite `setup()` aufruft, ist diese Funktion der zentrale Ort für die Anbindung.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| HOME2.1 | Login-Pflicht in `setup()` einbauen und den Benutzer zurückgeben | 1 |
| HOME2.2 | `restore()` und `sync()` in `setup()` aufrufen | 1 |
| HOME2.3 | Folder an den Rückgabewert von `setup()` anpassen | 1 |
| HOME2.4 | Semesterdaten direkt nach Save dates dauerhaft speichern | 1 |
| HOME2.5 | Wiederanmeldung, Gerätewechsel und Trennung der Konten prüfen | 2 |
| **Summe Home** | | **6** |

### 8.3 Wichtige Code-Snippets

**Home – geplante Anbindung in `setup()`** (Zielzustand, noch nicht im Code)

```python
def setup(title):
    ...  # Seiteneinrichtung, Menü und Demo data wie bisher
    user = require_login()     # auth.py
    user_state.restore(user)   # gespeicherte Daten einmal pro Anmeldung laden
    user_state.sync(user)      # Änderungen des letzten Durchlaufs speichern
    return user
```

- Folder ruft `require_login()` derzeit selbst auf. Nach der Anbindung verwendet Folder den Rückgabewert von `setup()`, sonst erscheint der Button *Log out* doppelt.
- Settings ruft nach Save dates kein `st.rerun()` auf. Da `sync()` erst im nächsten Durchlauf speichert, muss Settings danach neu laden oder direkt speichern.
- `demo` gehört nicht zu `PERSISTED_KEYS` und wird daher nicht gespeichert.

### 8.4 Herleitung der Testfälle

**Home – Testfälle der Serverausbaustufe**

| ID | Akzeptanzkriterium | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- | :--- |
| C2.13 | Anmeldung erforderlich | Home ohne Anmeldung öffnen | Das Anmeldeformular erscheint statt der Karten. |
| C2.14 | Semesterdaten bleiben erhalten | Daten speichern, abmelden und erneut anmelden | Home zeigt dieselben Semesterdaten. |
| C2.15 | Gerätewechsel möglich | Dasselbe Konto auf einem zweiten Gerät öffnen | Home zeigt dieselben Semesterdaten und Termine. |
| C2.16 | Daten pro Konto getrennt | Zwei Testkonten mit unterschiedlichen Daten verwenden | Jedes Konto sieht nur seine eigenen Semesterdaten. |
| C2.17 | Demo data nicht gespeichert | Demo data einschalten, abmelden und erneut anmelden | Demo data ist ausgeschaltet; die eigenen Daten erscheinen. |

---

## 9. Optional: Sprint 3 (Abschluss)

**Home – Abschluss**

Die Settings-Seite enthält bereits die Semesterdaten (Kapitel 7). Für den Abschluss bleiben Prüfung und Dokumentation.

| Task-ID | Beschreibung | Aufwand (h) |
| :--- | :--- | ---: |
| HOME3.1 | Abschließende Prüfung von Home, Settings, Demo data und Menü | 1 |
| HOME3.2 | Dokumentation und abschließende Durchsicht | 1 |
| **Summe Home** | | **2** |

**Gesamte Aufwandsschätzung Home**

| Bereich | Aufwand (h) |
| :--- | ---: |
| Vorbereitung | 3 |
| Lokale Implementierung | 18 |
| Tests und Dokumentation | 4 |
| Geplante Serverintegration | 6 |
| Abschluss | 2 |
| **Gesamt** | **33** |

---

## Fazit der Arbeit

**Beitrag Home**

Home bündelt Semesterfortschritt und heutige Termine auf der Startseite und führt mit einem Klick in den Calendar. Die Grundstruktur verbindet alle Blöcke: Jede Seite nutzt dasselbe Seitengerüst und Menü, und Home liest die Daten der anderen Blöcke über den Datenvertrag in `data.py`. Neue Karten lassen sich hinzufügen, ohne Home selbst zu ändern. Settings liefert die Semesterdaten, Demo data ermöglicht Vorführungen, ohne die eigenen Daten zu verändern.

Grenzen: Home verwendet das Datum des Servers (`date.today()`), das auf einem Server in UTC kurz nach Mitternacht vom Datum in Paris abweichen kann. Das Kartenraster ist für den Desktop ausgelegt. Die dauerhafte Speicherung pro Konto ist mit `user_state.py` vorbereitet und bildet die nächste Ausbaustufe.
