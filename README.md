# Projektdokumentation: Trinapp


## 1. Einleitung, Ziele, Randbedingungen

### 1.1 Einleitung

Trinapp ist eine Web-Applikation für Studierende des Studiengangs Mechatronik Trinational in Frankreich, der Schweiz und Deutschland. Die Anwendung bündelt Werkzeuge für die Organisation des Studienalltags: Kalender, gemeinsame Dateiablage, Notenverwaltung, Statistiken und Informationen zu den Partnerschulen.

Die Startseite verbindet die einzelnen Funktionen. Sie zeigt den Semesterfortschritt und die heutigen Termine an. Über das gemeinsame Menü können alle Seiten erreicht werden.


### 1.2 Ziele

Das Hauptziel ist ein lauffähiger Prototyp, der folgende Aufgaben erfüllt:

| Bereich | Ziel |
| :--- | :--- |
| Home | Semesterfortschritt und heutige Termine übersichtlich anzeigen. |
| Calendar | Termine erstellen, anzeigen, bearbeiten, verschieben und löschen. |
| Folder | Gemeinsame Kursunterlagen nach Klasse, Semester und selbst angelegten Unterordnern organisieren. |
| Grades & Statistics | Noten mit Gewichtungen erfassen, Durchschnittswerte berechnen und Ergebnisse grafisch darstellen. |
| Grades converter | Noten anhand einer hinterlegten Tabelle zwischen französischem, schweizerischem und deutschem System umrechnen. |
| Progress Settings | Semesterbeginn und Semesterende für die Startseite festlegen. |
| Training Info | Informationen, Bilder, Kontakte und Links zu den drei Partnerschulen bereitstellen. |
| Benutzerkonten | Persönliche Daten pro Konto speichern und nach erneuter Anmeldung wiederherstellen. |

### 1.3 MVP – Minimum Viable Product

Die Anwendung ist mit Python und Streamlit umgesetzt.

Der Funktionsumfang umfasst:

- Registrierung, Anmeldung und Abmeldung.
- Geschützten Zugriff auf die Anwendungsseiten.
- Startseite mit Semesterfortschritt und heutigen Terminen.
- Kalender mit Monats-, Wochen-, Tages- und Listenansicht.
- für die Local version: lokale Dateiablage mit Upload, Download und Löschregeln.
- für die Global version: Gemeinsame Dateiablage mit Upload, Download und Löschregeln
- Notenverwaltung mit Gewichtungen und Semesterzuordnung.
- Notenumrechnung sowie Diagramme und Durchschnittswerte.
- Einstellungen für Semestertermine.
- Informationsseite zu den Partnerschulen.
- Demonstrationsdaten für Semesterfortschritt, Kalender und Noten.
- Speicherung persönlicher Daten über die Benutzerzustandsverwaltung.

Die  Planung unterscheidet zwischen einem lokalen Prototyp ohne Konten und einer Serverversion mit Konten. Diese kann sowohl mit lokalen Speicherdiensten als auch mit Cloud-Diensten betrieben werden.

### 1.4 Randbedingungen

- **Programmiersprache:** Python für die Anwendungslogik.
- **Frontend:** Streamlit.
- **Kalenderkomponente:** `streamlit-calendar` auf Basis von FullCalendar.
- **Diagramme:** Plotly.
- **Tabellarische Berechnungen:** pandas.
- **Datenbankzugriff:** SQLAlchemy.
- **PostgreSQL-Treiber:** psycopg.
- **Cloud-Dateizugriff:** boto3 über eine S3-kompatible Schnittstelle.
- **Versionsverwaltung:** GitHub.
- **Projektorganisation:** Jira und Scrum als organisatorischer Rahmen.
- **Hostingziel:** Betrieb mit austauschbaren Diensten und möglichst ohne kostenpflichtige Infrastruktur.
- **UML Diagramme:** Mermaid und Draw.io

Die Anwendung nutzt neben Streamlit auch HTML- und CSS-Anpassungen für einzelne Seiten und Widgets. Die Kalenderseite enthält dagegen keine eigene CSS-Datei und keine benutzerdefinierte CSS-Injektion, für das verständnis im Developing zu vereinfachen. Ihre Darstellung stammt aus Streamlit, FullCalendar und dem Anwendungsthema.

### 1.5 Lokaler Betrieb und Serverbetrieb

Die Speicherart wird über die Konfiguration ausgewählt. Ein Austausch der Fachseiten ist dafür nicht erforderlich.

| Aspekt | Lokaler Betrieb | Serverbetrieb |
| :--- | :--- | :--- |
| Benutzerkonten | In der dokumentierten Version vorhanden | Vorhanden |
| Konten und Dateimetadaten | SQLite | PostgreSQL, beispielsweise Neon |
| Persönliche Daten | Benutzerbezogene Speicherung in SQLite | Benutzerbezogene Speicherung in PostgreSQL |
| Dateiinhalte | Lokales Verzeichnis | S3-kompatibler Bucket, hier Supabase |
| Geräteübergreifender Zugriff | Bei rein lokalem Betrieb nicht vorgesehen | Über dieselbe bereitgestellte Anwendung und dasselbe Konto |
| Start | Streamlit auf dem eigenen Computer | Streamlit auf einem geeigneten Host |
| Konfiguration | Lokale Datenbank und lokales Dateisystem | Datenbankadresse und S3-Zugangsdaten |

Die bereitgestellte Version enthält eine Konfiguration für Datenbank- und S3-Zugriff. Der zusätzliche Windows-Lancer behandelt das lokal aufgetretene Zertifikatsproblem.

---

## 2. Build-Anleitung

### 2.1 Projektstruktur

Nach dem Entpacken befindet sich das Anwendungsverzeichnis unter:

```text
Trinapp-Last_version_account-server/
├── Lancer-Trinapp.ps1
├── LANCEMENT_LOCAL.txt
├── README.md
├── UML.drawio
└── Trinapp_LS/
    └── Trinapp_LS/
        ├── app.py
        ├── auth.py
        ├── config.py
        ├── data.py
        ├── db.py
        ├── storage.py
        ├── user_state.py
        ├── utils.py
        ├── requirements.txt
        ├── .streamlit/
        ├── assets/
        ├── pages/
        └── widgets/
```

### 2.2 Installation

Ein Python-Environment wird empfohlen. Für eine neue lokale Installation kann beispielsweise Python 3.12 verwendet werden.

Im Hauptverzeichnis des entpackten Projekts:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\Trinapp_LS\Trinapp_LS\requirements.txt
```

Anschließend in das Anwendungsverzeichnis wechseln und Streamlit starten:

```powershell
cd .\Trinapp_LS\Trinapp_LS
..\..\.venv\Scripts\python.exe -m streamlit run app.py
```

Der Start im Anwendungsverzeichnis stellt sicher, dass die dortige Streamlit-Konfiguration verwendet wird.

Die Unit-Tests laufen ohne Streamlit-Server, ebenfalls im Anwendungsverzeichnis (siehe 8.4):

```powershell
..\..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Die Datei `requirements.txt` enthält insbesondere:

```text
streamlit==1.65.0
streamlit-calendar==1.4.0
tzdata>=2024.1
plotly==7.1.0
sqlalchemy
psycopg[binary]
boto3
```

Für Python 3.12 unter Windows sind zusätzlich bestimmte Versionen von pandas und PyArrow festgelegt.

### 2.3 Lokaler Betrieb mit SQLite und lokalen Dateien

Für einen vollständig lokalen Betrieb werden keine Cloud-Zugangsdaten benötigt. Die in der vorhandenen Version Cloud-Konfiguration kann durch folgende lokale Werte in `.streamlit/secrets.toml` ersetzt werden:

```toml
DATABASE_URL = "sqlite:///trinapp.db"
TRINAPP_STORAGE = "local"
TRINAPP_FOLDER_DIR = "Folder"
```

Beim ersten Datenbankzugriff werden die Tabellen angelegt. Bei Verwendung des lokalen Speicherbackends wird das Verzeichnis für die Dateiinhalte erstellt.

Auch in diesem Betriebsmodus erfolgt der Zugriff über die Registrierung und Anmeldung.

### 2.4 Serverbetrieb mit PostgreSQL und Supabase Storage

Die Serverversion verwendet folgende Konfigurationsnamen:

| Variable | Bedeutung |
| :--- | :--- |
| `DATABASE_URL` | Verbindungsadresse der Datenbank |
| `TRINAPP_STORAGE` | `local` oder `s3` |
| `TRINAPP_FOLDER_DIR` | Optionales Verzeichnis für lokale Dateiinhalte |
| `S3_BUCKET` | Name des Buckets |
| `S3_ENDPOINT_URL` | Adresse der S3-kompatiblen Schnittstelle |
| `S3_ACCESS_KEY` | Zugriffsschlüssel |
| `S3_SECRET_KEY` | Geheimer Schlüssel |
| `S3_REGION` | Region des Speicherdienstes |

Die Werte werden zuerst aus den Umgebungsvariablen und anschließend aus `.streamlit/secrets.toml` gelesen. Eine `.env`-Datei wird vom vorhandenen Code nicht automatisch geladen.

Für den installierten PostgreSQL-Treiber ist eine SQLAlchemy-Verbindungsadresse mit dem Präfix `postgresql+psycopg://` geeignet.

Die Konfiguration enthält Zugangsdaten und gehört nicht in ein öffentliches Repository. Die vorhandene `.gitignore` schließt `.streamlit/secrets.toml` aus.

### 2.5 Windows-Start mit Zertifikatskorrektur

Die vorhandene Version enthält `Lancer-Trinapp.ps1`.

Im Hauptverzeichnis ausführen:

```powershell
.\Lancer-Trinapp.ps1
```

Ein bestimmtes Python-Environment kann ausdrücklich ausgewählt werden:

```powershell
.\Lancer-Trinapp.ps1 -Python ".\.venv\Scripts\python.exe"
```

Der Lancer:

1. Wählt ein vorhandenes Python-Environment.
2. Erstellt eine temporäre Zertifikatsdatei aus den Python-Zertifikaten und den von Windows akzeptierten Zertifikaten.
3. Übergibt diese über `AWS_CA_BUNDLE` an den gestarteten Prozess.
4. Startet Streamlit auf `http://127.0.0.1:8502`.
5. Stellt nach dem Beenden die vorherige Umgebungsvariable wieder her und entfernt die temporäre Datei.

Die HTTPS-Prüfung bleibt aktiv. Der Lancer installiert keine Abhängigkeiten und verändert keine globalen Windows-Einstellungen.

---

## 3. Kurze Bedienungsanleitung

### 3.1 Registrierung und Anmeldung

Beim Öffnen der Anwendung der global Version werden die Registerkarten **Log in** und **Sign up** angezeigt.

Für eine Registrierung werden benötigt:

- Eine E-Mail-Adresse im akzeptierten Format.
- Ein eindeutiger Benutzername mit 3 bis 20 Zeichen.
- Ein Passwort mit mindestens 8 Zeichen.

Der Benutzername erlaubt Buchstaben, Ziffern sowie Punkt, Unterstrich und Bindestrich.

Nach erfolgreicher Anmeldung erscheinen die Anwendungsseiten. Die Seitenleiste zeigt das aktive Konto und die Schaltfläche **Log out**.

### 3.2 Home

Die Startseite zeigt:

- Das Logo und das aktuelle Datum.
- Den Semesterfortschritt.
- Die anstehenden Kalenderereignisse.

Sind keine Semestertermine hinterlegt, verweist die Fortschrittsanzeige auf Grades & Statistics.

Ein Klick auf einen Eintrag unter Today öffnet den entsprechenden Termin im Kalender.

### 3.3 Calendar

**Ansichten und Navigation**

Mit Month, Week, Day und List wird die Ansicht gewechselt. Die Pfeile ändern die angezeigte Periode; Today führt zum heutigen Datum zurück.

**Termin erstellen**

1. New event wählen, auf ein Datum klicken oder einen Zeitraum markieren.
2. Titel, Start und Ende eingeben.
3. Uhrzeiten festlegen oder All day aktivieren.
4. Farbe und Beschreibung ergänzen.
5. Mit Save speichern.

Ein leerer Titel und eine Endzeit vor oder gleich der Startzeit werden im Formular abgelehnt.

**Bearbeiten und Löschen**

Ein Klick auf einen Termin öffnet das Bearbeitungsformular. Ereignisse können zusätzlich verschoben und in ihrer Dauer verändert werden.

Delete öffnet eine Rückfrage. Yes, delete entfernt den Termin; Keep event behält ihn bei.

Cancel, die Schaltfläche zum Schließen und die Escape-Taste verwerfen den Formularentwurf.

### 3.4 Folder

Die Dateiablage ist gemeinsam für die Benutzer der Anwendung. Somit kann jeder benutzer die selbe Dateiablage bearbeiten.

1. Eine Klasse auswählen.
2. Ein Semester öffnen.
3. Bei Bedarf einen Fach- oder Unterordner anlegen.
4. Dateien über Add files auswählen.
5. Mit Upload hochladen.
6. Dateien über Download herunterladen.

Die Oberfläche zeigt Dateiname, Uploader und Uploaddatum.

Nur der Uploader erhält die Möglichkeit, seine Datei zu löschen. Ein Ordner mit enthaltenen Dateien kann nicht gelöscht werden. Die vorgegebenen Klassen- und Semesterordner sind geschützt.

Ein Dateiname darf innerhalb desselben Ordners nur einmal vorkommen.

**Dateinamen in der Cloud**

Die zusätzliche Behandlung von Unicode-Dateinamen ist nicht enthalten. Beim verwendeten Cloud-Speicher können Namen wie `Übung_3.pdf` deshalb mit `InvalidKey` abgelehnt werden. Für diesen Stand sind beispielsweise `Uebung_3.pdf` oder `Ubung_3.pdf` zu verwenden.

### 3.5 Grades & Statistics

Die Seite enthält die Registerkarten **Grades**, **Statistics** und **Configure**.

**Grades**

Eine Note wird mit folgenden Angaben erfasst:

- Course.
- Grade auf der Skala von 0 bis 20.
- Weight als numerischer Gewichtungsfaktor.
- Semester.

Die Gewichtung ist ein Faktor und keine Prozentangabe. Im Formular liegt sie zwischen 0,5 und 5.

Einträge können über die zugehörige X-Schaltfläche entfernt werden.

Der Grades converter rechnet anhand einer hinterlegten offizielen 2026 vom Mechatronik Trinational bereitgestellten Tabelle zwischen FR, CH und DE um. Abhängig von der Ausgangsnote kann das Ergebnis einen Wertebereich enthalten, wegen der nicht-proportionelen Zuordnung der 3 Noten Systeme.

**Statistics**

Die Seite zeigt:

- Fortschritt von Semester, Studienjahr und Studiengang.
- Gewichtete Durchschnittswerte.
- Noten als Balkendiagramm.
- Ein Radar-Diagramm.
- Aus dem Kalender abgeleitete Aktivitätsstatistiken (z.B. Lernstunden im Selbststudium).

Die als Study Hours bezeichnete Auswertung zählt im aktuellen Code jedes Ereignis mit Uhrzeit als eine Stunde. Sie berechnet nicht die tatsächliche Dauer aus Beginn und Ende.

**Configure**

Hier werden die Datumsbereiche für die Statistik und die Anzahl abgeschlossener Semester festgelegt. Diese Einstellungen ist mit "Home" verbunden.

### 3.6 Training Info

Die Seite **About Trinational Mechatronics** enthält:

- Informationen zum Studiengang.
- Die drei Partnerschulen DHBW Lörrach, FHNW und IUT de Mulhouse.
- Fotos, Adressen und Kontaktdaten.
- Links zu Moodle und den offiziellen Internetseiten.
- Das Studiengangslogo.

Die Inhalte sind im Python-Modul hinterlegt und werden nicht über ein Verwaltungsformular bearbeitet.

### 3.7 Demo data

Der Schalter Demo data stellt Beispieldaten für Semesterfortschritt, Ereignisse und Noten bereit.

Kalenderbeispiele sind schreibgeschützt; das Hinzufügen und Löschen eigener Noten ist im Demonstrationsmodus deaktiviert.

Der Schalter erzeugt jedoch keine vollständig isolierte Demo-Anwendung: Er ersetzt beispielsweise nicht das gemeinsame Dateisystem von Folder.

---

## 4. Releaseplan mit Ausbaustufen

| Release | Umfang |
| :--- | :--- |
| **0.1 – Vorbereitung** | Anforderungen, Projektstruktur, Entwicklungsumgebung, gemeinsame Schnittstellen und erste Streamlit-Seite. |
| **0.2 – Lokaler MVP** | Home, Calendar, Folder, Grades & Statistics, Training Info und Settings mit lokalem Datenfluss. |
| **1.0 – Konten und Serverdienste** | Registrierung, Anmeldung, Datenbank, benutzerbezogene Zustandsverwaltung und S3-Dateispeicher. |
| **1.0 – Lokales Startpaket** | Ergänzung des Windows-Lancers für das aufgetretene HTTPS-Zertifikatsproblem. |

Die dokumentierte Archivversion enthält die Konten- und Serverintegration sowie den zusätzlichen Lancer.

Die Bereitstellung auf einem öffentlich erreichbaren Host ist von diesem lokalen Startpaket zu unterscheiden. Ein konkreter öffentlicher Deployment-Endpunkt gehört nicht zum Archiv.

### 4.1 Release-Branches und Tags auf GitHub

Benennung nach dem Git Development Process der Vorlesung: ein Branch `release/…` und ein annotierter Tag pro Ausbaustufe, jeweils mit einer GitHub-Release.

| Release | Sprint | Branch | Tag | Stand |
| :--- | :--- | :--- | :--- | :--- |
| 0.1 – Vorbereitung | Sprint 0 | `release/V00.01` | `V00.01.00_01-Software_Release` | `eef6726` vom 23.10.2026: README und UML-Entwurf |
| 0.2 – Lokaler MVP | Sprint 1 | `release/V00.02` | `V00.02.00_01-Software_Release` | `5955c13` vom 26.10.2026: lokale App ohne Konten |
| 1.0 – Konten und Serverdienste | Sprint 2 | `release/V01.00` | `V01.00.00_01-Software_Release` | `main` vom 02.12.2026, mit Unit-Tests |

Der Tag `v0.1.0` vom 29.11.2026 (Release „Erste Veröffentlichung“) bleibt unverändert; dieser Stand liegt zwischen Release 0.2 und Release 1.0.

---

## 5. User Stories

| ID | User Story | Akzeptanzkriterium | Aufwand SP | Prio |
| :--- | :--- | :--- | ---: | :--- |
| US0 | Als Entwicklerteam möchten wir eine gemeinsame Projektgrundlage schaffen. | Struktur, Abhängigkeiten und Startanleitung ermöglichen die lokale Entwicklung. | 5 | Hoch |
| US1 | Als Studierende/r möchte ich Dokumente in einer gemeinsamen Ordnerstruktur ablegen und finden. | Klassen, Semester und Unterordner sind erreichbar; Dateien können hoch- und heruntergeladen werden. | 8 | Hoch |
| US2 | Als Studierende/r möchte ich Noten mit Gewichtungen erfassen und Durchschnittswerte ansehen. | Gewichtete Durchschnitte und Diagramme verwenden die erfassten Noten. | 8 | Hoch |
| US3 | Als Studierende/r möchte ich meine Termine verwalten. | Ereignisse können erstellt, angezeigt, bearbeitet, verschoben und nach Bestätigung gelöscht werden. | 8 | Mittel |
| US4 | Als Studierende/r möchte ich Informationen zu den Partnerschulen abrufen. | Die Informationsseite zeigt drei Schulen mit Bildern, Kontakten und Links. | 3 | Mittel |
| US5 | Als Studierende/r möchte ich meine persönlichen Daten mit einem Konto speichern. | Anmeldung lädt die gespeicherten Daten des Kontos; Änderungen werden synchronisiert. | 8 | Hoch |
| US6 | Als Uploader möchte ich die Kontrolle über das Löschen meiner Dokumente behalten. | Löschmöglichkeit und Datenbanklöschung sind auf den Uploader begrenzt; nicht leere Ordner sind geschützt. | 5 | Mittel |
| US7 | Als Studierende/r möchte ich auf Home meine heutigen Termine und meinen Semesterfortschritt sehen. | Home verwendet die gespeicherten Semestertermine und Kalenderereignisse. | 3 | Mittel |
| US8 | Als Studierende/r möchte ich die Semestertermine selbst einstellen. | Gültige Termine werden gespeichert; ungültige Datumsbereiche werden abgelehnt. | 3 | Mittel |

Die Story Points beschreiben die geschätzte relative Komplexität. Sie sind keine Umrechnung in Arbeitsstunden.

---

## 6. Dokumentation Sprint 0 – Vorbereitung und Setup

### 6.1 Anforderungen und technische Entscheidungen

Die Anwendung wird in Seiten und gemeinsam verwendete Module gegliedert. Dadurch sind Benutzerverwaltung, Datenbankzugriff und Dateispeicherung von den Fachseiten getrennt.

Wesentliche Entscheidungen:

- Streamlit für die Benutzeroberfläche und die Ausführung der Python-Seiten.
- Gemeinsame Seiteneinrichtung über `utils.setup()`.
- Gemeinsame Ereignis- und Einstellungsdaten für Home und Calendar.
- SQLAlchemy für den Austausch zwischen SQLite und PostgreSQL.
- Eine Storage-Schnittstelle für lokale Dateien und S3.
- Benutzerbezogene Speicherung der persönlichen Sitzungsdaten.

### 6.2 Taskliste

| Task-ID | Beschreibung | Aufwand h |
| :--- | :--- | ---: |
| T0.1 | Anforderungen und User Stories formulieren | 3 |
| T0.2 | Backlog und Sprintstruktur vorbereiten | 2 |
| T0.3 | Repository- und Projektstruktur festlegen | 2 |
| T0.4 | Python-Environment und Abhängigkeiten vorbereiten | 3 |
| T0.5 | Releaseplan und Schnittstellen abstimmen | 2 |
| T0.6 | Datenmodelle und Dokumentationsgrundlage ausarbeiten | 4 |
| **Summe Sprint 0** | | **16** |

Die organisatorischen Aufgaben bilden eine Planungsschätzung. Das ZIP enthält den Softwarestand, aber keinen vollständigen Jira-Verlauf oder Nachweis einzelner GitHub-Arbeitsschritte.

### 6.3 Ergebnisse

- Eine gemeinsame Seitenstruktur.
- Definierte Zuständigkeiten der Module.
- Ein gemeinsames Kalenderformat.
- Ein Datenmodell für Benutzer, Dateimetadaten und persönliche Daten.
- Austauschbare Speicherbackends.

---

## 7. Dokumentation Sprint 1 – Umsetzung des MVP

### 7.1 Taskliste

| Task-ID | Beschreibung | Aufwand h |
| :--- | :--- | ---: |
| T1.1 | Home mit Semesterfortschritt und Today-Widget | 8 |
| T1.2 | Folder mit Navigation, Upload, Download und Löschregeln | 16 |
| T1.3 | Grades mit Erfassung, Umrechnung, Durchschnitt und Diagrammen | 20 |
| T1.4 | Calendar mit vier Ansichten und Terminverwaltung | 20 |
| T1.5 | Training Info mit Bildern, Kontakten und Links | 6 |
| T1.6 | Settings mit Validierung und Vorschau | 4 |
| T1.7 | Modulübergreifende Prüfungen und Dokumentation | 10 |
| **Summe Sprint 1** | | **84** |

### 7.2 UML-Diagramme und Architektur

#### Modulübersicht

| Datei oder Verzeichnis | Verantwortung |
| :--- | :--- |
| `app.py` | Startseite und Einstiegspunkt |
| `pages/` | Fachseiten |
| `widgets/` | Wiederverwendbare Komponenten für Home und Settings |
| `utils.py` | Seiteneinrichtung, Login-Schranke und Menü |
| `data.py` | Gemeinsame Ereignisse, Semestertermine und Demonstrationsdaten |
| `auth.py` | Anmelde- und Registrierungsoberfläche |
| `db.py` | Datenbankmodelle und Datenbankoperationen |
| `user_state.py` | Benutzerbezogenes Laden und Speichern der Sitzungsdaten |
| `storage.py` | Lokaler und S3-kompatibler Dateispeicher |
| `config.py` | Konfigurationszugriff |
| `assets/` | Bilder und Logos |

```mermaid
flowchart TD
    Pages["Home und Fachseiten"] --> Utils["utils.setup"]
    Utils --> Auth["auth.py"]
    Auth --> State["user_state.py"]
    Auth --> DB["db.py"]
    State --> DB
    Pages --> Data["data.py"]
    Home["Home-Widgets"] --> Data
    Folder["Folder"] --> Storage["storage.py"]
    Folder --> DB
    Storage --> Local["Lokales Dateisystem"]
    Storage --> S3["S3 / Supabase"]
    DB --> SQL["SQLite / PostgreSQL"]
    DB --> Config["config.py"]
    Storage --> Config
```

#### Genereller Anwendungsfalldiagramm:
<img width="936" height="908" alt="image" src="https://github.com/user-attachments/assets/2c6218c7-aa85-43b9-a0e7-4d6fe079bda4" />



#### Klassenübersicht der Dateispeicherung

```mermaid
classDiagram
    class Storage {
        +list_dirs(path)
        +mkdir(path, name)
        +save(path, name, data)
        +read(path, name)
        +delete_file(path, name)
        +delete_folder(path)
        +download_url(path, name)
    }

    class LocalStorage {
        +root
        -_path(key)
        -_read(key)
        -_write(key, data)
    }

    class S3Storage {
        +bucket
        +s3
        -_pages(prefix, delimiter)
        -_read(key)
        -_write(key, data)
    }

    Storage <|-- LocalStorage
    Storage <|-- S3Storage
```

#### Sequenzdiagramm zum Datei-Upload

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant F as Folder
    participant S as Storage
    participant D as Datenbank

    U->>F: Datei auswählen und Upload bestätigen
    F->>F: Dateinamen prüfen
    F->>D: Existiert die Datei bereits?
    alt Name bereits vorhanden
        D-->>F: Ja
        F-->>U: Hinweis auf Namenskonflikt
    else Name frei
        D-->>F: Nein
        F->>S: Dateiinhalte speichern
        F->>D: Metadaten und Uploader speichern
        alt Metadatenspeicherung schlägt fehl
            F->>S: Neu gespeicherte Datei entfernen
            F-->>U: Fehler
        else Erfolgreich
            F-->>U: Dateiliste aktualisieren
        end
    end
```

#### Sequenzdiagramm zum event-Upload im Calendar

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Today as Today widget
    participant State as st.session_state
    participant Cal as Calendar page
    participant Data as data

    Student->>Today: click event button
    Today->>State: calendar_focus = event id
    Today->>Cal: switch_page(CALENDAR_PAGE)
    activate Cal
    Cal->>State: pop calendar_focus
    State-->>Cal: event id
    Cal->>Data: list_events()
    Data-->>Cal: events
    Cal->>Cal: open day view and draft of the event
    Cal-->>Student: show event dialog
    deactivate Cal
```

#### Sequenzdiagramm zum event moving im Calendar
```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant FC as streamlit-calendar
    participant Cal as Calendar page
    participant Host as sauvegarder_evenements
    participant State as st.session_state

    Student->>FC: drag event to a new slot
    FC-)Cal: eventChange(event)
    activate Cal
    Cal->>Cal: merge changes into the events list
    Cal->>Host: sauvegarder(list)
    activate Host
    Host->>State: events = converted list
    Host-->>Cal: done
    deactivate Host
    Cal->>Cal: revision + 1, st.rerun()
    Cal-->>Student: calendar redrawn
    deactivate Cal
```


Dateiinhalte und Metadaten liegen in unterschiedlichen Systemen. Die zusätzliche Entfernung der Datei bei fehlgeschlagener Metadatenspeicherung vermindert verwaiste Uploads, bildet aber keine gemeinsame Datenbanktransaktion über beide Systeme.

### 7.3 Wichtige Code-Snippets

#### Home – Semesterfortschritt

```python
ratio = (today - start).days / (end - start).days
return min(max(ratio, 0.0), 1.0), max((end - today).days, 0)
```

Der Fortschritt wird auf den Bereich von 0 bis 100 Prozent begrenzt. Fehlende oder ungültige Datumsbereiche werden zuvor abgefangen.

#### Settings – Validierung

```python
if not start or not end:
    raise ValueError("Pick both a start and an end date.")

if end <= start:
    raise ValueError("The end date must come after the start date.")
```

Nur eine vollständige und aufsteigende Zeitspanne wird übernommen.

#### Calendar – Terminprüfung

```python
if not title.strip():
    raise ValueError("Enter a title for your event.")

if end <= start:
    raise ValueError("The end must be after the start.")
```

Neue Termine erhalten eine UUID. Beim Bearbeiten bleibt die bestehende ID erhalten.

Das gemeinsame Format lautet:

```python
{
    "id": "event-1",
    "title": "Python revision",
    "start": "2026-11-27T09:00:00",
    "end": "2026-11-27T10:00:00",
    "all_day": False,
    "color": "#357565",
    "description": "Prepare exercises"
}
```

Die Kalenderadapter übersetzen `all_day` in `allDay` und die Beschreibung in `extendedProps`.

Bei ganztägigen Ereignissen ist das gespeicherte Ende exklusiv. Ein Ereignis ausschließlich am 27. November erhält daher das Enddatum 28. November.

#### Grades – Umrechnung

Die Tabelle ist eine im Programm hinterlegte Zuordnung. Sie wird als automatisch bestätigte offizielle Umrechnungsregel der Partnerschulen behandelt.

```python
CONVERSION_TABLE = [
    # (FR,   CH,  DE)
    (0.0, 1.0, 5.0), (0.1, 1.1, 4.9), (0.2, 1.1, 4.9), (0.3, 1.1, 4.9), (0.4, 1.1, 4.9),
    (0.5, 1.2, 4.9), (0.6, 1.2, 4.9), (0.7, 1.2, 4.9), (0.8, 1.2, 4.9), (0.9, 1.3, 4.9),
    (1.0, 1.3, 4.9),...```

Die Umrechnung erfolgt über `CONVERSION_TABLE`. `convert_grade()` sucht die nächstgelegenen passenden Tabellenzeilen.

```python
def convert_grade(system: str, value: float):
    """Return every table row matching the grade (closest value, rounded to 0.1)."""
    col = SYSTEMS[system]["idx"]
    value = round(value, 1)
    closest = min(abs(r[col] - value) for r in CONVERSION_TABLE)
    return [r for r in CONVERSION_TABLE if abs(r[col] - value) <= closest + 1e-9]
```

Konvertierung nur starten, wenn der Button gedrückt wurde und das Eingabefeld
nach dem Entfernen von Leerzeichen nicht leer ist. Ohne die zweite Prüfung
würde float("") eine ValueError auslösen und eine unnötige Fehlermeldung anzeigen.

```python
if convert_btn and raw_input:
        sys_cfg = """language selected"""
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
            st.error(...)
```

#### Folder – Schutz nicht leerer Ordner

```python
if not path:
    raise ValueError("Cannot delete the root folder.")

key = self._key(path)

if self._has_files(key):
    raise ValueError("The folder is not empty.")

self._rmdir(key)
```

Die Oberfläche prüft zusätzlich die Dateimetadaten. Das Storage-Modul kontrolliert, ob tatsächlich Dateien enthalten sind.

#### Training Info – Darstellung

Die Informationsseite verwendet strukturierte Einträge in `SCHOOLS`. Jeder Eintrag enthält Name, Land, Foto, Beschreibung, Adresse, Kontakte und Links.

`render_school()` stellt diese Informationen dar. Bilder werden auf ein gemeinsames Format zugeschnitten. Fehlende Bilder führen zu einem Ersatztext.

### 7.4 Herleitung der Testfälle

Die folgenden Abnahmekriterien ergeben sich aus den User Stories.

| ID | Bereich | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- | :--- |
| C1.1 | Home | Einen gültigen Semesterzeitraum hinterlegen | Fortschritt und verbleibende Tage erscheinen. |
| C1.2 | Home | Einen Zeitpunkt vor beziehungsweise nach dem Semester betrachten | Fortschritt ist auf 0 beziehungsweise 100 Prozent begrenzt. |
| C1.3 | Home/Calendar | Heutigen Termin in Today auswählen | Calendar öffnet den passenden Tag und die Details. |
| C1.4 | Calendar | Gültigen Termin erstellen | Ereignis erscheint mit den eingegebenen Werten. |
| C1.5 | Calendar | Leeren Titel speichern | Warnung erscheint; kein Termin wird angelegt. |
| C1.6 | Calendar | Ende gleich oder vor Beginn setzen | Das Formular lehnt die Eingabe ab. |
| C1.7 | Calendar | Ereignis bearbeiten, verschieben oder verlängern | Die gemeinsamen Ereignisdaten werden aktualisiert. |
| C1.8 | Calendar | Löschung zunächst abbrechen, anschließend bestätigen | Erst die Bestätigung entfernt das Ereignis. |
| C1.9 | Calendar | Ganztägigen Termin speichern | Genau die ausgewählten Tage werden belegt. |
| C1.10 | Folder | Unterordner erstellen | Ordner erscheint in der Navigation. |
| C1.11 | Folder | Datei mit unterstütztem Namen hochladen | Dateiname, Datum und Uploader erscheinen. |
| C1.12 | Folder | Identischen Dateinamen im selben Ordner erneut verwenden | Upload wird mit einem Hinweis abgelehnt. |
| C1.13 | Folder | Nicht leeren Ordner löschen | Löschung wird verhindert. |
| C1.14 | Grades | Noten 12 × 1 und 16 × 3 erfassen | Gewichteter Durchschnitt beträgt 15 / 20. |
| C1.15 | Grades | Französische Note 20 umrechnen | Ergebnis entspricht CH 6,0 und DE 1,0. |
| C1.16 | Grades | Note ohne Kursnamen hinzufügen | Hinweis erscheint; kein Eintrag wird angelegt. |
| C1.17 | Settings | Ende vor Beginn speichern | Fehlermeldung erscheint. |
| C1.18 | Training Info | Informationsseite öffnen | Drei Schulen, Bilder, Kontakte und Links werden dargestellt. |
| C1.19 | Demo | Demonstrationsdaten aktivieren | Home, Calendar und Grades verwenden Beispieldaten; Kalenderbearbeitung ist deaktiviert. |

---

## 8. Dokumentation Sprint 2 – Konten, Datenbank und Cloud-Speicher

### 8.1 Taskliste

| Task-ID | Beschreibung | Aufwand h |
| :--- | :--- | ---: |
| T2.1 | Datenbankmodelle und Verbindung für SQLite/PostgreSQL | 4 |
| T2.2 | Registrierung, Anmeldung und Abmeldung | 6 |
| T2.3 | Benutzerbezogenes Laden und Synchronisieren persönlicher Daten | 6 |
| T2.4 | S3-Speicher für Upload, Download und Ordnerverwaltung | 6 |
| T2.5 | Integration der Seiten und Speicherkomponenten | 4 |
| T2.6 | Windows-Lancer mit lokaler Zertifikatskonfiguration | 2 |
| T2.7 | Prüfungen der Konten- und Speicherlogik sowie Dokumentation | 8 |
| **Summe Sprint 2** | | **36** |

### 8.2 Datenmodell und Sequenzdiagramme

#### Datenmodell

Die Datenbank enthält drei Tabellen:

| Tabelle | Inhalt |
| :--- | :--- |
| `users` | ID, E-Mail, Benutzername, Passwort-Hash und Erstellungsdatum |
| `files` | Ordnerpfad, Dateiname, Größe, Uploader und Uploaddatum |
| `user_data` | Benutzerbezogene JSON-Werte für persönliche Anwendungsdaten |

```mermaid
erDiagram
    USERS ||--o{ FILES : uploads
    USERS ||--o{ USER_DATA : owns

    USERS {
        int id PK
        string email UK
        string username UK
        string password_hash
        datetime created_at
    }

    FILES {
        int id PK
        string folder
        string name
        bigint size
        int uploader_id FK
        datetime created_at
    }

    USER_DATA {
        int user_id PK,FK
        string key PK
        text value
    }
```

Die Kombination aus Ordnerpfad und Dateiname ist eindeutig.

`user_data` verwendet die Kombination aus Benutzer-ID und Datenschlüssel als Primärschlüssel.

#### Anmeldung und Datenwiederherstellung

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant P as Anwendungsseite
    participant S as utils.setup
    participant A as auth
    participant US as user_state
    participant D as Datenbank

    U->>P: Seite öffnen
    P->>S: setup aufrufen
    S->>A: require_login
    alt Keine aktive Anmeldung
        A-->>U: Log in / Sign up anzeigen
    else Angemeldet
        A->>US: restore(user)
        US->>D: Gespeicherte Benutzerwerte laden
        D-->>US: Persönliche Daten
        US-->>A: Sitzungszustand wiederhergestellt
        A->>US: sync(user)
        US->>D: Geänderte Werte speichern
        A-->>S: Benutzer zurückgeben
        S-->>P: Seite freigeben
    end
```

#### Einbindung des Kalenders

Die Kalenderseite ruft `setup("Calendar")` auf. In dieser ZIP-Version führt `setup()` die Login-Prüfung und die Benutzerzustandsverwaltung aus.

Die Kalenderereignisse sind deshalb bereits in den benutzerbezogenen Speicherablauf eingebunden. Eine zusätzliche direkte Anmeldung innerhalb der Kalenderseite ist dafür nicht erforderlich.

Der interne Kalenderparameter `user_id` verwendet weiterhin den Standardwert `"session"`. Die Kontentrennung erfolgt hier durch den gemeinsamen Login-Ablauf und das Leeren der Sitzung bei der Abmeldung.

### 8.3 Wichtige Code-Snippets

#### Gemeinsame Login-Schranke

```python
def setup(title):
    st.set_page_config(page_title=title, layout="wide")
    user = require_login()
```

Alle Fachseiten verwenden diese gemeinsame Einrichtung. Ohne Anmeldung zeigt `require_login()` das Loginformular und beendet den weiteren Seitenaufbau mit `st.stop()`.

#### Passwortspeicherung

```python
salt = salt or secrets.token_bytes(16)
digest = hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)
```

Passwörter werden mit scrypt und einem zufälligen Salt verarbeitet. Der gespeicherte Wert enthält nicht das Klartextpasswort.

Die Prüfung verwendet einen zeitkonstanten Vergleich:

```python
return hmac.compare_digest(expected.hex(), digest)
```

#### Persönliche Daten

```python
PERSISTED_KEYS = (
    "notes",
    "grades",
    "stats_config",
    "events",
    "settings",
)
```

`restore(user)` lädt die gespeicherten Werte einmal pro Anmeldung. `sync(user)` vergleicht den aktuellen Zustand mit dem letzten gespeicherten Stand und schreibt Änderungen in die Datenbank.

Datumswerte werden vor der JSON-Speicherung gekennzeichnet und beim Laden wieder in Python-Datumsobjekte umgewandelt.

Der Schlüssel `notes` ist vorbereitet. Eine eigenständige Notes-Seite ist im ZIP jedoch nicht enthalten.

#### Löschberechtigung für Dateimetadaten

```python
result = conn.execute(
    delete(files).where(
        files.c.folder == folder,
        files.c.name == name,
        files.c.uploader_id == user_id,
    )
)
```

Die Datenbankoperation berücksichtigt den Uploader. Die Benutzeroberfläche zeigt die Löschschaltfläche ebenfalls nur dem Eigentümer des Uploads.

#### Auswahl des Dateispeichers

```python
if str(cfg("TRINAPP_STORAGE", "local")).lower() == "s3":
    return S3Storage(...)
```

Die Speicherimplementierung wird über die Konfiguration ausgewählt. Die Folder-Seite verwendet dieselbe Schnittstelle für beide Backends.

### 8.4 Tests und Ergebnisse

#### Automatisierte lokale Prüfungen

Für diese Dokumentation wurden **16 lokale Prüfungen erfolgreich ausgeführt**. Die Funktionen stammen aus dem dokumentierten ZIP. Datenbankprüfungen verwendeten eine SQLite-Datenbank im Arbeitsspeicher und keine produktiven Konten.

| Prüfbereich | Ergebnis |
| :--- | :--- |
| Syntax der 16 Python-Dateien | Erfolgreich |
| Validierung und Speicherung der Semestertermine | Erfolgreich |
| Begrenzung des Semesterfortschritts | Erfolgreich |
| Exklusives Enddatum ganztägiger Ereignisse | Erfolgreich |
| Kalenderprüfung und Erhalt vorhandener IDs | Erfolgreich |
| Sommer- und Winterzeitumrechnung | Erfolgreich |
| Gewichteter Notendurchschnitt | Erfolgreich |
| Referenzwerte der Notenumrechnung | Erfolgreich |
| Registrierung und Anmeldung | Erfolgreich |
| Ablehnung ungültiger Kontodaten | Erfolgreich |
| Eindeutigkeit von E-Mail und Benutzername | Erfolgreich |
| Passwort-Hash und Passwortprüfung | Erfolgreich |
| Benutzerbezogene Datentrennung | Erfolgreich |
| Dateiduplikate und Uploader-Löschregel | Erfolgreich |
| Serialisierung von Datumswerten | Erfolgreich |
| Synchronisierung und Wiederherstellung des Benutzerzustands | Erfolgreich |

Diese Prüfungen bestätigen die getestete Logik. Die vollständige Browserbedienung und der geräteübergreifende Betrieb werden durch die folgenden Integrationsszenarien beschrieben.

#### Unit-Tests im Repository

Der Ordner `Trinapp_LS/Trinapp_LS/tests/` enthält 115 Tests mit `unittest` (Start: siehe 2.2). Ein `FakeStreamlit` ersetzt `st`, liefert die Eingaben und zeichnet auf, was eine Seite anzeigen würde; ein Streamlit-Server ist nicht nötig.

| Datei | Inhalt |
| :--- | :--- |
| `test_data.py` | Demo-Modus, Semesterfortschritt, Semestertermine, Termine, Noten, Statistik-Einstellungen |
| `test_widgets.py` | Karten-Registry, `render_card()`, Karten Semester und Today |
| `test_utils_config.py` | Menü, Demo-Schalter, Einstellungen aus Umgebung und `secrets.toml` |
| `test_storage.py` | Dateinamen, `LocalStorage`, `S3Storage` mit Fake-Client |
| `test_user_state_auth.py` | Speichern und Laden des Benutzerzustands, Login-Formular |
| `test_pages_logic.py` | Kalenderlogik, Notenumrechnung, Kontoregeln |
| `test_db.py` | Datenbank mit temporärer SQLite-Datei (benötigt SQLAlchemy) |
| `test_blackbox.py` | 8 Black-Box-Fälle aus den Akzeptanzkriterien |

Ergebnis am 02.12.2026: 109 bestanden, 5 übersprungen (Datenbanktests in einer Umgebung ohne SQLAlchemy), 1 erwarteter Fehler. Dieser Test dokumentiert einen gefundenen Fehler: `save_stats_config()` speichert die Semestertermine auch dann, wenn danach die Studienjahrdaten abgelehnt werden. Die Anweisungsabdeckung der Logikmodule liegt bei etwa 97 %.

#### Integrationstests mit erwarteten Ergebnissen

| ID | Testfall | Erwartetes Ergebnis |
| :--- | :--- | :--- |
| C2.1 | Geschützte Seite ohne Anmeldung öffnen | Loginformular erscheint; Fachinhalt bleibt gesperrt. |
| C2.2 | Mit falschem Passwort anmelden | Anmeldung wird mit einer Fehlermeldung abgelehnt. |
| C2.3 | Ereignis speichern, abmelden und erneut anmelden | Gespeichertes Ereignis wird wiederhergestellt. |
| C2.4 | Zwischen zwei Benutzerkonten wechseln | Persönliche Noten, Ereignisse und Einstellungen werden getrennt geladen. |
| C2.5 | Dasselbe Konto auf einem zweiten Gerät verwenden | Die bereits gespeicherten Daten werden geladen. |
| C2.6 | Datei mit unterstütztem Namen hoch- und herunterladen | Inhalt der heruntergeladenen Datei entspricht dem Upload. |
| C2.7 | Als anderer Benutzer eine Datei ansehen | Download ist möglich; die Löschschaltfläche fehlt. |
| C2.8 | Datei als Uploader löschen | Dateiinhalte und Metadaten werden entfernt. |
| C2.9 | Datenbankspeicherung unterbrechen | Eine Speichermeldung erscheint; die Synchronisierung kann beim nächsten Durchlauf erneut versuchen zu speichern. |
| C2.10 | Windows-Lancer mit AVG-HTTPS-Prüfung verwenden | Der S3-Zugriff verwendet die bereitgestellte Zertifikatsliste bei aktivierter HTTPS-Prüfung. |

### 8.5 Aufgetretene Probleme und Lösungen

**HTTPS-Zertifikatsprüfung**

Beim lokalen S3-Zugriff trat `CERTIFICATE_VERIFY_FAILED` auf. Die Untersuchung zeigte, dass AVG die Verbindung mit einem eigenen Zertifikat prüfte. Windows akzeptierte dessen Stammzertifikat, die verwendete Python-Zertifikatsliste jedoch nicht.

Der zusätzliche Lancer stellt dem gestarteten Prozess eine kombinierte Zertifikatsliste bereit. Ein anschließender lesender Speicherzugriff lieferte HTTP 200.

**Nicht unterstützte Dateinamen**

Der Upload von `Übung_3.pdf` wurde vom Cloud-Speicher mit `InvalidKey` abgelehnt.

Die entwickelte zusätzliche Namensbehandlung wurde auf Wunsch nicht in das dokumentierte ZIP übernommen. Der Softwarestand behält daher diese Einschränkung bei.

**Unterschiedliche Einstellungen für Home und Statistics**

Home verwendet die Semestertermine aus `settings`. Die Statistikseite verwendet ihre eigene Konfiguration in `stats_config`. Änderungen in einem Bereich übernehmen deshalb nicht automatisch die Termine des anderen Bereichs.

---

## 9. Abschluss und Ausblick

### 9.1 Abschlussarbeiten

| Task-ID | Beschreibung | Aufwand h |
| :--- | :--- | ---: |
| T3.1 | Modulübergreifende Abnahme und Prüfung der Navigation | 4 |
| T3.2 | Dokumentation und Diagramme abschließen | 6 |
| T3.3 | Installation und Startpaket prüfen | 4 |
| T3.4 | Abschließende Durchsicht und Übergabe | 2 |
| **Summe Abschluss** | | **16** |

### 9.2 Gesamte Aufwandsschätzung

| Phase | Aufwand h |
| :--- | ---: |
| Vorbereitung und Setup | 16 |
| MVP und Fachseiten | 84 |
| Konten, Serverdienste und Integration | 36 |
| Abschluss und Dokumentation | 16 |
| **Gesamt** | **152** |

Die Schätzung beschreibt den gesamten Projektumfang. Unteraufgaben sind in ihren jeweiligen Phasen enthalten und werden nicht zusätzlich gezählt.

### 9.3 Grenzen der dokumentierten Version

- Die Notenumrechnung verwendet eine fest hinterlegte Tabelle.
- Die Study-Hours-Statistik zählt Ereignisse, statt deren tatsächliche Dauer auszuwerten.
- Home und Statistics verwenden getrennte Semesterkonfigurationen.
- Einige Beschriftungen sind noch nicht auf Englisch vereinheitlicht.
- Bestimmte Sonderzeichen in Cloud-Dateinamen können Uploadfehler verursachen.
- Die Anmeldung ist an die Streamlit-Sitzung gebunden.
- Passwortzurücksetzung, E-Mail-Verifikation und Begrenzung von Anmeldeversuchen sind nicht implementiert.
- Persönliche Änderungen werden beim nächsten Aufruf der Synchronisierung gespeichert; dies ist keine kontinuierliche Echtzeitsynchronisierung.
- Gleichzeitige Änderungen aus mehreren Sitzungen werden nicht über eine eigene Konfliktverwaltung zusammengeführt.
- Der zusätzliche Zertifikats-Lancer richtet sich an Windows.

### 9.4 Mögliche Erweiterungen

- Einheitliche Semesterkonfiguration für Home und Statistics.
- Berechnung tatsächlicher Lernzeiten anhand der Ereignisdauer.
- Unterstützte Unicode-Dateinamen durch getrennte Anzeigenamen und Speicherkennungen.
- Wiederkehrende Kalenderereignisse, Erinnerungen sowie ICS-Import und -Export.
- Passwortzurücksetzung und weitere Kontofunktionen.
- Einheitliche englische Beschriftungen.
- Erweiterte Fehleranzeigen bei unterbrochenem Datenbank- oder Speicherzugriff.
- Konfliktbehandlung bei gleichzeitiger Nutzung auf mehreren Geräten.
- Reproduzierbare öffentliche Bereitstellung und automatisierte Browserprüfungen.

---

## Fazit der Arbeit

Trinapp verbindet die wichtigsten Werkzeuge zur Organisation des Studienalltags in einer gemeinsamen Streamlit-Anwendung. Home bietet einen Überblick über Semesterfortschritt und heutige Termine. Calendar ermöglicht die Terminverwaltung, Folder stellt eine gemeinsame Dateiablage bereit, und Grades & Statistics unterstützt die Erfassung und Auswertung von Noten. Settings und die Informationsseite ergänzen diese Funktionen.

Die Trennung von Fachseiten, Benutzerverwaltung, Datenbankzugriff und Dateispeicherung erleichtert die Wartung. SQLite und lokales Dateisystem können durch PostgreSQL und einen S3-kompatiblen Speicher ersetzt werden, ohne die gesamte Oberfläche neu aufzubauen.

Die dokumentierte Version enthält bereits die Anmeldung und die Speicherung persönlicher Daten pro Konto. Dies gilt auch für den Kalender, dessen Ereignisse über die gemeinsame Seiteneinrichtung geladen und synchronisiert werden.

Die lokalen Prüfungen bestätigen zentrale Berechnungs-, Validierungs- und Speicherfunktionen. Das aufgetretene HTTPS-Problem wurde durch einen zusätzlichen Windows-Lancer behandelt. Die Einschränkung bei bestimmten Dateinamen bleibt im bereitgestellten ZIP bestehen.

Für die Weiterentwicklung stehen eine einheitliche Konfiguration, präzisere Zeitstatistiken, robustere Dateinamenbehandlung und eine breitere Integrationsprüfung im Vordergrund.
