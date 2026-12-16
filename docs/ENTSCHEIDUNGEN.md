# Entscheidungen

Format: Datum – Entscheidung – Grund – Alternativen.

## 2026-11-03 – A1 Backend-Gerüst

- **Django 5.2 (LTS)** – Langzeit-Support, stabile Basis. Alternative: Django 6.x (kürzerer Support).
- **Projektname `config`, erste App `core`** – übliche Konvention, trennt Projekteinstellungen von Fach-Apps. Alternative: Projektname `backend` (doppelt mit Ordnernamen).
- **Umgebungsvariablen mit `os.environ` + `python-dotenv`, Datenbank mit `dj-database-url`** – klein, typisiert, gut dokumentiert; `.env` wird nur lokal gelesen. Alternative: `django-environ` (mehr Funktionen, schlechtere Typisierung).
- **`DJANGO_SECRET_KEY` und `DATABASE_URL` sind Pflicht, kein Standardwert im Code** – keine versehentlich unsicheren Werte in Produktion. In der CI steht ein offensichtlicher Test-Schlüssel. Alternative: Standardschlüssel im Debug-Modus.
- **PostgreSQL-Treiber `psycopg` 3 (binary)** – aktueller, von Django empfohlener Treiber. Alternative: `psycopg2`.
- **`/api/health/` prüft auch die Datenbank (`SELECT 1`), Antwort 503 bei Fehler** – Health-Check zeigt so echte Betriebsbereitschaft. Die Logik liegt im Service `core/services.py`. Endpunkt braucht keine Anmeldung. Alternative: nur statisches „ok“.
- **Werkzeug-Konfiguration in `backend/pyproject.toml`**: ruff (inkl. Docstring-Regeln, Google-Stil), mypy `strict` mit Django- und DRF-Plugin, pytest-django. Alternative: getrennte `setup.cfg`/`mypy.ini`.
- **Versionen in `requirements.txt` fest gepinnt** – reproduzierbare CI. Alternative: Bereiche (`>=`).
- **Lokale Datenbank für Tests: PostgreSQL 16 per Docker** – gleiche Version wie in der CI. Anleitung folgt mit A3.
- **Env-Helfer in `config/env.py` statt in `settings.py`** – so ohne Seiteneffekte importier- und testbar (`tests/test_env.py`). Alternative: Helfer in `settings.py` belassen.
- **Kein Django-Admin** – nicht im Backlog verlangt, spart Angriffsfläche. Kann später bei Bedarf ergänzt werden. Alternative: Admin unter `/admin/` aus der Standardvorlage behalten.

## 2026-11-03 – A2 Frontend-Gerüst

- **Projekt mit `npm create vite` (Vorlage `react-ts`) erzeugt** – offizieller Weg, wenig eigener Code. Beispiel-Dateien der Vorlage entfernt.
- **ESLint (flat config, `typescript-eslint` strictTypeChecked) statt des Vorlagen-Linters oxlint** – der Lint-Hook ruft `eslint` auf, und `typescript-eslint` verbietet `any` typgeprüft. Alternative: oxlint (schneller, weniger typgeprüfte Regeln).
- **TypeScript 6.0 statt 7.0** – `typescript-eslint` unterstützt derzeit nur TypeScript < 6.1. `strict` ist in den tsconfig-Dateien ausdrücklich gesetzt. Alternative: TypeScript 7 ohne typgeprüftes ESLint.
- **Tailwind CSS 4 mit `@tailwindcss/vite`, Design-Tokens per `@theme` in `src/index.css`** – Tokens erzeugen direkt Tailwind-Klassen (`bg-surface`, `text-accent-cyan`). Alternative: eigene CSS-Variablen plus `tailwind.config`.
- **API-Aufruf mit `fetch` und TanStack Query** – Stack laut CLAUDE.md, keine weitere Bibliothek. Antworten werden per Type Guard geprüft, `503` wird als Zustand angezeigt, nicht als Fehler.
- **React Router noch nicht eingebunden** – es gibt nur eine Seite; kommt mit der ersten weiteren Ansicht (B3). Alternative: jetzt schon einbinden (ungenutzter Code).
- **API-Adresse über `VITE_API_URL`, lokal leer mit Vite-Proxy `/api` → `http://localhost:8000`** – lokal keine CORS-Einstellungen nötig (für das Deployment abgelöst durch den Eintrag vom 2026-11-05, Render-Deployment).
- **PWA: `vite-plugin-pwa` mit `autoUpdate`, ein SVG-Icon** – genügt für A2. PNG-Icons (192/512 px) für ältere Geräte folgen bei Bedarf. Offline-Modus steht unter „Später“.
- **Prettier für `npm run format`, Tests mit Vitest + jsdom + Testing Library** – Standard im Vite-Umfeld.
- **`npm audit`: 0 Lücken in Laufzeit-Abhängigkeiten, 21 mittlere/niedrige nur in Build-Werkzeugen (workbox-Kette von `vite-plugin-pwa`)** – betreffen nicht den ausgelieferten Code. Kein `npm audit fix --force`, weil es Major-Versionen tauschen würde.

## 2026-11-03 – A3 README mit Windows-Anleitung

- **Windows-Anleitung mit PowerShell und dem Python install manager (`py install 3.12`, `py -V:3.12 -m venv`)** – laut docs.python.org der aktuelle Weg; der alte `py`-Launcher ist seit Python 3.14 veraltet. Alternative: Installer einer festen Python-Version.
- **PostgreSQL unter Windows: EDB-Installer mit pgAdmin als Hauptweg, Docker Desktop als Alternative** – kein WSL/Docker nötig, Benutzer und Datenbank per SQL im pgAdmin-Query-Tool. Benutzer bekommt `CREATEDB`, weil pytest eine Test-Datenbank anlegt.
- **`.gitattributes` mit `* text=auto eol=lf`** – Git für Windows wandelt sonst beim Auschecken in CRLF um, und `npm run format:check` (Prettier erwartet LF) schlägt fehl. Bestehende Dateien sind bereits LF, nichts ändert sich. Alternative: Prettier `endOfLine: auto` (löst das Problem nur für Prettier).
- **Geprüft:** Linux-Kurzfassung in einem frischen Klon nachgestellt (migrate, check, 18 Backend- und 15 Frontend-Tests grün). Die Windows-Schritte sind gegen die offizielle Doku (docs.python.org, postgresql.org) geprüft, aber nicht auf einem Windows-Rechner ausprobiert.

## 2026-11-03 – B1 Datenmodell

- **Neue App `lernen`** für alle Lerninhalte und den Fortschritt; `core` bleibt für technische Endpunkte. Alternative: eine App je Bereich (Inhalte, Quiz, Fortschritt) – für den Umfang zu kleinteilig.
- **Hierarchie: Thema → Phase → Lektion → Abschnitt.** Eine Lektion entspricht einem *Themenfeld* aus CLAUDE.md Abschnitt 5 (z. B. „Arrays“ in Phase 1 PHP-Basics). Alternative: eigenes Modell „Themenfeld“ zwischen Phase und Lektion – zusätzliche Ebene ohne Bedarf.
- **Quiz 1:1 Abschnitt, Test 1:1 Lektion, Projektaufgabe n:1 Phase** – bildet „Quiz nach jedem Abschnitt, Test nach jedem Themenfeld, Projekt je Phase“ (CLAUDE.md §5, Backlog C1) direkt ab.
- **Zusätzliches Modell `Quelle` (Titel, URL) je Lektion** – CLAUDE.md §5 verlangt Quellenangaben mit Link in jeder Lektion; als eigene Tabelle prüfbar und mehrfach möglich. Alternative: Freitext-Feld (nicht prüfbar).
- **`Frage` gehört über zwei optionale Fremdschlüssel zu genau einem Quiz *oder* Test** (CheckConstraint). Alternative: generische Relation (ContentType) – schwerer zu prüfen und abzufragen.
- **Antworten: höchstens eine richtige je Frage per Datenbank-Regel** (bedingter UniqueConstraint), weil Quizfragen eindeutig sein müssen. „Mindestens eine richtige“ lässt sich nicht als einfache Datenbank-Regel ausdrücken; das prüft später der Import der Inhalte (C-Aufgaben). Nur Einfachauswahl; weitere Fragetypen bei Bedarf.
- **Test-Zeitlimit 1–30 Minuten**, Standard 30, als Validator und CheckConstraint.
- **`Fortschritt` als eine Tabelle mit vier optionalen Zielen (Abschnitt, Quiz, Test, Projektaufgabe)**, genau eines gesetzt, ein Eintrag je Nutzer und Ziel, Punkte nur mit Maximum. Verweist auf Djangos Standard-Nutzer (`AUTH_USER_MODEL`), damit B2 („einfacher Zugang für einen Nutzer“) und später mehrere Nutzer ohne Umbau möglich sind. Alternative: je Ziel eine eigene Fortschrittstabelle (vier fast gleiche Modelle). Einzelne Versuche (Historie) sind nicht Teil von B1.
- **Datenbank-Regeln NULL-sicher formulieren:** SQL-CHECKs gelten bei NULL als erfüllt; deshalb prüft `fortschritt_punkte_gueltig` `max_punkte` ausdrücklich auf NOT NULL (durch einen Test aufgefallen).
- **Eindeutigkeit mit optionalen Feldern:** Bei `Frage` (Quiz/Test) und `Fortschritt` (vier Ziele) greifen die UniqueConstraints nur, wenn das Feld gesetzt ist – PostgreSQL behandelt NULL-Werte als verschieden. Das ist gewollt (z. B. Position 1 im Quiz und im Test zugleich) und getestet.
- **Nicht per Datenbank erzwingbar, sondern beim Import der Inhalte (C-Aufgaben) zu prüfen:** jede Lektion hat mindestens eine Quelle, jede Frage genau eine richtige Antwort.
- **Mehrere Projektaufgaben je Phase erlaubt** (C1 nennt „ein Projekt“) – kein Mehraufwand und kein Umbau nötig, falls eine Phase zwei kleine Projekte braucht.
- **URL-Prüfung der Quellen nur per Validierung (`full_clean`), nicht in der Datenbank** – Import (C) und API (B2) müssen vor dem Speichern validieren. Offen für B2: wann gilt ein Abschnitt als erledigt (gelesen oder Quiz bestanden)?
- **Inhalt von Abschnitten und Projektaufgaben als Markdown-Text.** Darstellung folgt in B3.
- **Migrationen sind von den Docstring-Regeln (ruff `D`, `E501`) ausgenommen** – von Django erzeugter Code.
- **Kein Django-Admin** (siehe A1). Inhalte kommen in den C-Aufgaben per Import.

## 2026-11-03 – B2 API

- **Zugang für einen Nutzer: DRF-Token-Anmeldung** (`rest_framework.authtoken`). `POST /api/auth/login/` tauscht Benutzername und Passwort gegen ein Token, das das Frontend als `Authorization: Token …` mitschickt. Der Nutzer wird mit `python manage.py createsuperuser` angelegt (kein Registrieren). Grund: eingebaut in DRF, funktioniert auch, wenn Frontend und Backend später auf verschiedenen Domains laufen, keine CSRF-/Cookie-Einstellungen nötig. Alternativen: Session-Cookies mit CSRF (sicherer gegen Token-Diebstahl per XSS, aber bei getrennten Domains aufwendiger), JWT (zusätzliche Bibliothek, für einen Nutzer überdimensioniert). Sicherheitsfrage vor dem Deployment siehe `docs/OFFEN.md`.
- **Standard: jede API braucht Anmeldung** (`IsAuthenticated`), Ausnahmen nur `/api/health/` und `/api/auth/login/`. So kann ein neuer Endpunkt nicht versehentlich offen sein.
- **Login-Bremse: 10 Versuche pro Minute** (`ScopedRateThrottle`), gegen das Durchprobieren von Passwörtern. Zählt im lokalen Cache-Speicher; bei mehreren Server-Prozessen (Deployment) wäre ein gemeinsamer Cache nötig.
- **Logout löscht das Token** – danach ist es ungültig.
- **Quiz-Serializer verraten keine Lösung:** `ist_richtig` und `erklaerung` erscheinen erst in der Auswertung nach der Abgabe. Durch einen Test abgesichert.
- **Quiz-Abgabe als Liste `{"frage", "antwort"}`**, nicht als Objekt mit Frage-IDs als Schlüssel (JSON-Schlüssel wären Texte). Unbeantwortete Fragen zählen als falsch; fremde Fragen/Antworten, doppelte Fragen und leere Quizze → 400.
- **Gespeichert wird der Bestwert** je Nutzer und Quiz (Fortschritt soll nicht sinken). Ändert sich die Fragenzahl des Quiz, ersetzt die neue Abgabe den alten Wert. Einzelne Versuche werden nicht gespeichert (bei Bedarf später für die Schwächenanalyse).
- **Wann ist ein Abschnitt erledigt? Wenn der Nutzer ihn als gelesen markiert** (`POST /api/abschnitte/<id>/gelesen/`). Das Quiz-Ergebnis steht getrennt im Fortschritt. Grund: einfach, und Lesen ohne bestandenes Quiz bleibt sichtbar (Hinweis auf Wiederholung). Alternative: erledigt erst bei bestandenem Quiz (braucht eine Bestehensgrenze, die es noch nicht gibt).
- **Tests** (`TEST`-Modell) bekommen Lesen/Abgabe erst mit B4 (Timer); die Auswertungslogik ist so gebaut, dass sie dort wiederverwendet werden kann. **Für B4 zu entscheiden:** Eine leere Abgabe zeigt alle Lösungen – beim Quiz gewollt (Lernen), beim Test mit Timer ggf. erst nach Ablauf oder nur einmal.
- **Logik in `lernen/services.py`, Views nur Ein-/Ausgabe** (CLAUDE.md §1). Abfragen mit `prefetch_related`, damit eine Lektion mit vielen Abschnitten in wenigen Datenbankabfragen lädt (Test prüft ≤ 6).
- **Tests nutzen einen schnellen Passwort-Hasher** (`MD5PasswordHasher`, nur in `tests/conftest.py`), wie die Django-Doku empfiehlt; im Betrieb bleibt der sichere Standard. Testlaufzeit 35 s → 2 s.

## 2026-11-03 – B3 Lektions- und Quiz-Ansicht

- **React Router (`react-router`, Paket ab v7 ohne `-dom`)** für Seiten und Links: `/login`, `/`, `/themen/:slug`, `/lektionen/:id`. Geschützte Seiten leiten ohne Anmeldung auf `/login` um. Alternative: eigener Mini-Router (unüblich, mehr Code).
- **zod prüft jede API-Antwort zur Laufzeit** (`src/api/schemas.ts`); die TypeScript-Typen werden daraus abgeleitet. Grund: `strict` ohne `any` – ohne Prüfung wäre `response.json()` ein ungeprüfter Typ-Cast. Alternative: Typen von Hand plus Cast (keine echte Sicherheit).
- **Markdown mit `react-markdown`, `skipHtml`** – rohes HTML aus Lerntexten wird nicht ausgeführt (Schutz vor eingeschleustem Code). Links öffnen sich mit `rel="noopener noreferrer"` in neuem Tab. Alternative: `marked` + `dangerouslySetInnerHTML` (braucht zusätzlich einen HTML-Säuberer).
- **Token im `localStorage`** – bleibt nach Neuladen erhalten. Risiko bei XSS ist bekannt und in `docs/OFFEN.md` für das Deployment vermerkt. Antwortet die API mit 401, löscht das Frontend das Token und zeigt den Login.
- **Ein Abschnitt pro Bildschirm, Position in der URL (`?abschnitt=n`)** – kurze Lerneinheiten, Zurück-Taste und Neuladen funktionieren. Der Knopf „Gelesen – weiter“ markiert den Abschnitt als gelesen (B2-Entscheidung) und blättert weiter; der Fortschrittsbalken zeigt gelesene Abschnitte.
- **Quiz-Abgabe erst, wenn alle Fragen beantwortet sind** – vermeidet, dass ein versehentlicher Klick alle Lösungen zeigt. Danach: Punkte, Bestwert, richtige und eigene Antwort markiert, Erklärung bei falschen Antworten, „Nochmal versuchen“.
- **Neue Abhängigkeiten:** `react-router`, `zod`, `react-markdown`; für Tests `@testing-library/user-event` (realistische Klicks und Eingaben).
- **Geprüft im echten Browser** (Chrome headless, 420 px breit): Login, Themenübersicht, Lektion mit Codeblock, Quiz-Abgabe und Auswertung. Testdaten danach gelöscht.
- **Nach dem Review ergänzt:** Quellen-Links nur mit `http:`/`https:` (sonst nur Text, Schutz falls ungeprüfte Daten in die Datenbank gelangen); „nicht gefunden“ nur bei Status 404, sonst „Laden fehlgeschlagen“; ungültige Lektions-IDs lösen keine Anfrage aus; Rücklinks, Logo und „Abmelden“ mit mindestens 48 px Höhe; Tests für Fehlerfälle (Abgabe, „gelesen“, Quiz laden, letzter Abschnitt).
- **Kontraste nach WCAG gemessen:** alle Textfarben auf `bg`/`surface` mindestens 6:1 (AA verlangt 4,5:1), z. B. `text-muted` auf `surface` 6,9:1, Cyan auf `bg` 10,7:1.
- **„Stark – alles richtig!“ entscheidet das Frontend aus `punkte === max_punkte`** – reine Darstellung. Kommt eine Bestehensgrenze, liefert das Backend die Bewertung.

## 2026-11-03 – B4 Test und Projekt

- **Zeitlimit läuft auf dem Server** (`TestVersuch` mit Startzeit). `POST /api/tests/<id>/start/` startet den Versuch oder setzt den laufenden fort und liefert die Restzeit; das Frontend zählt nur von diesem Wert herunter und gibt bei 0 automatisch ab. Grund: Die Uhr des Geräts und das Neuladen der Seite dürfen das Limit nicht umgehen. Je Nutzer und Test höchstens ein laufender Versuch (bedingter UniqueConstraint). Alternative: Zeit nur im Frontend (leicht zu umgehen).
- **Kulanz 30 Sekunden** nach Ablauf (Netzwerk, automatische Abgabe). Danach: 409, nichts wird gespeichert, der Versuch ist beendet. Ein nie abgegebener, abgelaufener Versuch wird beim nächsten Start durch einen neuen ersetzt.
- **Lösungen erst nach der Abgabe** (Klärung der offenen B2-Frage): Ohne laufenden Versuch gibt es keine Auswertung (409). Jede Abgabe beendet den Versuch, ein weiterer Versuch braucht einen neuen Start. Eine ungültige Abgabe (400) beendet ihn nicht. Bekannte Eigenschaft: Wer neu startet, sieht die Lösungen des vorigen Versuchs – wie beim Quiz, für eine persönliche Lern-App akzeptabel.
- **`GET /api/tests/<id>/` liefert die Fragen auch ohne Start** (ohne Lösung). Die Zeitbegrenzung gilt für die Abgabe; das Frontend zeigt die Fragen erst nach dem Start. Alternative: Fragen erst beim Start ausliefern (mehr Aufwand, kaum Nutzen).
- **Bestwert wie beim Quiz** (Fortschritt je Nutzer und Test); die Auswertungslogik ist mit dem Quiz gemeinsam (`_werte_aus`), ebenso die Fragen-Darstellung im Frontend (`FragenListe`).
- **Bei Neuladen gehen die gewählten Antworten verloren**, die Uhr läuft weiter. Der Hinweis vor dem Start sagt das. Alternative: Antworten zwischenspeichern (nicht im Backlog).
- **Projekt-Checkliste als eigene Modelle** (`ProjektPunkt`, `ProjektPunktErledigt`). Das Projekt gilt als erledigt, wenn alle Punkte abgehakt sind; dann entsteht ein Fortschritt „n von n“. Wird ein Haken zurückgenommen, entfällt dieser Fortschritt wieder (abgeleitete Daten). Ein Projekt ohne Punkte ist nie abgeschlossen. Die „Auswertung“ ist die Rückmeldung nach Anzahl erledigter Punkte, keine Note. Alternative: Selbstbewertung mit Freitext (nicht gefordert).
- **Keine Eingabemöglichkeit für Checklisten-Punkte bis zum Inhaltsimport** (C-Aufgaben), da es keinen Django-Admin gibt (A1). Bis dahin sind sie nur über Tests und die Shell anlegbar.
- **Neue Endpunkte:** `GET /api/tests/<id>/`, `POST …/start/`, `POST …/abgabe/`, `GET /api/projekte/<id>/`, `PUT /api/projekte/<id>/punkte/<punkt_id>/`.

## 2026-11-03 – B5 Dashboard

- **Alles wird aus dem vorhandenen Fortschritt berechnet** (`lernen/dashboard.py`, `GET /api/dashboard/`), keine eigene Tabelle für XP oder Abzeichen. Grund: Es kann nie von den echten Ergebnissen abweichen, und Regeländerungen wirken sofort rückwirkend. Alternative: gespeicherte XP/Abzeichen mit Vergabezeitpunkt (nötig erst, wenn „erreicht am“ oder Serien gefragt sind).
- **XP-Regeln (Konstanten im Modul):** Abschnitt gelesen 10 XP, Quiz 5 XP je richtiger Frage (Bestwert), Test 10 XP je richtiger Frage (Bestwert), Projekt 50 XP. Tests zählen doppelt, weil sie unter Zeitdruck stehen. **Level:** alle 100 XP eins höher, Start bei Level 1. Einfach und verständlich; Zahlen sind Startwerte und lassen sich später anpassen.
- **Abzeichen** (einmalig): Erster Schritt, Volltreffer (Quiz oder Test ohne Fehler), Testlauf, Projekt geschafft, Level 3. **Meilensteine** (Zähler mit nächster Stufe): Abschnitte gelesen (10/25/50), Quizze bearbeitet (5/15/30), XP (250/500/1000). Die Auswahl ist bewusst klein; mehr bei Bedarf.
- **Nicht enthalten:** Tages-Serien (Streaks) und Zeitverläufe – dafür fehlt die Historie (`Fortschritt` speichert nur den letzten Stand), und der Wochen-/Tagesplan kommt mit B6.
- **Dashboard auf der Startseite unter den Themen** statt eigener Seite: weniger Navigation, Fortschritt ist sofort sichtbar. Das Frontend rechnet nichts, es zeigt nur an. Nach jeder Änderung des Fortschritts wird es neu geladen (gleicher Abfrage-Schlüssel wie der Fortschritt).
- **Trefferquote** = richtige Antworten / mögliche in den gespeicherten Bestwerten von Quizzen und Tests; ohne Ergebnis „noch kein Ergebnis“.
- **Folge der Berechnung aus dem Fortschritt:** Ändert sich später die Fragenzahl eines Quiz, ersetzt die neue Abgabe den Bestwert (B2); die XP können dadurch sinken. Für eine persönliche Lern-App akzeptabel und ehrlicher als veraltete Werte.

## 2026-11-03 – B6 Wochen- und Tagesplan

- **Blöcke fest im Code** (`backend/lernen/wochenplan.py`), gemäß `docs/LERNPLAN.md` („Tagesstruktur“): Montag bis Donnerstag Vormittag Theorie (ca. 3 Std.), Nachmittag Praxis und Quiz (ca. 2–3 Std.) sowie Englisch (30–45 Min.); Freitag Test, Wiederholung, Wochenauswertung und Englisch. **Keine festen Uhrzeiten**, da der Lernplan keine vorgibt. **Keine Themenzuordnung** je Block, da das Curriculum (C-Aufgaben) noch fehlt. Alternative: Blöcke in der Datenbank (ohne Eingabemöglichkeit nutzlos, mehr Aufwand).
- **Wochenauswertung aus `Fortschritt.erledigt_am`** (`auto_now`): Ein Eintrag zählt nur in der Woche seiner letzten Änderung, eine früher erledigte und später erneut bearbeitete Aufgabe wandert also in die neue Woche. Alternative: Verlaufstabelle mit jedem Ereignis (nicht im Backlog). Die Oberfläche zeigt dazu einen Hinweis.
- **Woche = Montag 0 Uhr bis Sonntag** in der Zeitzone Europe/Berlin, als halboffenes Intervall (Beginn eingeschlossen, nächster Montag ausgeschlossen). So gibt es keine Doppelzählung an der Wochengrenze.
- **Endpunkt `GET /api/wochenplan/?datum=JJJJ-MM-TT`** liefert die Woche, die das Datum enthält (ohne Angabe: heute). Erlaubt sind die Jahre 2000–2100, sonst `400` (Überlaufschutz bei Datumsrechnung).
- **Frontend:** eigene Seite `/plan`, die gewählte Woche steht in der URL (`?woche=`), damit Zurück-Taste und Neuladen funktionieren. Link „Plan“ in der Kopfzeile. Das Frontend zeigt nur an und rechnet nichts.

## 2026-11-03 – C1 Curriculum Laravel (Gliederung)

- **Laravel 13 statt 12.** Laravel 13 erschien am 17.03.2026 und benötigt PHP 8.3 oder neuer. Laravel 12 bekommt nur noch Sicherheitsfixes (bis 24.02.2027). Wer jetzt neu lernt, soll die aktuelle Version lernen. Quelle: laravel.com/docs/13.x/releases. Alternative: Laravel 12 (läuft früher aus, kein Vorteil).
- **PHP 8.5 als Lernversion statt 8.4.** PHP 8.4 verliert den aktiven Support am 31.12.2026, mitten im Lernzeitraum; 8.5 ist aktiv bis 31.12.2027. Die Lektionen vermeiden versionsspezifische Besonderheiten, sodass auch 8.4 funktioniert (der Laravel-Installationsbefehl installiert 8.4). Quelle: php.net/supported-versions.php. Alternative: 8.4 (kürzerer Support).
- **(überholt durch den Eintrag vom 2026-11-09: jetzt Phase 7 von 7)** **Abschlussprojekt Garmin-Auswertung als zweite Projektaufgabe von Phase 6.** Projektaufgaben sind im Datenmodell an eine Phase gebunden, und es soll bei 6 Phasen bleiben. Beim Import wird es daher als zweites Projekt der Phase 6 geführt. Alternative: eine siebte Phase „Abschluss“ (weicht von der Vorgabe mit 6 Phasen ab).
- **Teile 1 und 2 der Garmin-Auswertung** sind Projekte der Phasen 3 und 4.
- **(jetzt ca. 24 Wochen, siehe 2026-11-09)** **Zeitrichtwerte (20 Wochen) sind eine eigene Schätzung**, nicht aus einer Quelle belegt.
- **TCX ist nur über die Garmin-XSD belegt** (www8.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd). Eine erklärende Garmin-Dokumentation wurde nicht gefunden; Aussagen zum Format stützen sich deshalb nur auf das Schema.

## 2026-11-03 – C2 Phase 1 PHP-Basics (Inhalte und Import)

- **Inhalte liegen als YAML-Dateien** in `backend/inhalte/<thema>/<NN>-<phase>/<NN>-<lektion>.yaml`, dazu `thema.yaml` und `phase.yaml` (mit Projekt und Checkliste). Die Nummer im Namen legt die Reihenfolge fest, der Rest ist der Kurzname. Grund: Markdown-Langtexte sind in YAML-Blockscalars gut lesbar und prüfbar. Alternativen: JSON (Zeilenumbrüche mühsam zu escapen), reine Markdown-Dateien (eigener Parser nötig), Python-Dicts (Inhalt als Code).
- **Neue Abhängigkeit PyYAML 6.0.3** (ausschließlich `safe_load`) und `types-PyYAML` für mypy.
- **Befehl `python manage.py import_inhalte [Ordner]`**, Logik in `lernen/inhalte_import.py`. Zuerst wird alles geprüft: Quelle mit http(s)-Link je Lektion, je Frage genau eine richtige Antwort, Test höchstens 30 Minuten, ein Quiz je Abschnitt, ein Test je Lektion, keine doppelten Nummern oder Kurznamen. Danach wird in einer Transaktion gespeichert. Der Import ist wiederholbar und löscht nie (bei fehlenden Lektionen, Abschnitten oder Checkpunkten gibt es nur eine Warnung). Quellen, Fragen und Antworten werden ersetzt, weil daran kein Fortschritt hängt (er hängt an Abschnitt, Quiz, Test und Projekt). Beim Umsortieren werden Positionen vorübergehend verschoben, damit die Eindeutigkeits-Regeln nicht kollidieren.
- **Bekannte Einschränkung:** Abschnitte, Projekte und Checklistenpunkte werden über ihre Position erkannt. Neue also nur hinten anhängen, sonst zeigt vorhandener Fortschritt auf anderen Inhalt. Ein Import während eines laufenden Tests oder Quiz im Browser kann dessen Abgabe ablehnen, weil sich die Frage-IDs ändern.
- **`weitere_projekte` in `phase.yaml`** ist für das Abschlussprojekt (Phase 7) vorbereitet, laut `docs/CURRICULUM_LARAVEL.md`.
- **Keine Tabellen in Lerntexten**, weil die Markdown-Darstellung im Frontend keine Tabellen kann (kein `remark-gfm`). Alternative: `remark-gfm` als neue Abhängigkeit.
- **Umfang Phase 1:** 7 Themenfelder, 32 Abschnitte mit je 3 Quizfragen, 7 Tests mit je 8 Fragen (Zeitlimit 20–25 Minuten), Projekt „Trainingslog“ mit 8 Checklistenpunkten.
- **Ergebnis der Quellenprüfung:** Klassen werden nie auf den globalen Namespace zurückgeführt, nur Funktionen und Konstanten (php.net, language.namespaces.fallback.php). Der Text wurde korrigiert.

## 2026-11-04 – C3 Phase 2 Laravel-Kern (Inhalte)

- **Lektionen lehren das Attribut `#[Fillable([...])]`**, weil die Laravel-13.x-Dokumentation nur dieses zeigt. Die ältere `$fillable`-Property wird nur als Hinweis erwähnt. Alternative: `$fillable` als Hauptweg (in der aktuellen Doku nicht mehr gezeigt).
- **Felder des Beispielprojekts „Trainingstagebuch“:** `datum`, `sportart`, `distanz_km`, `dauer_min`. Die Validierung nutzt die Obergrenzen `max:9999.99` und `max:1440`, passend zur Migration (Spaltengrößen). Grund: Eingaben, die die Datenbank nicht speichern kann, sollen schon bei der Validierung abgelehnt werden.
- **`response()->noContent()` ist nur in der API-Referenz belegt**, nicht im Handbuch. Deshalb steht zusätzlich api.laravel.com als Quelle in der Lektion.
- **Umfang Phase 2:** 7 Lektionen, Projekt „Trainingstagebuch“. Freigaben: `reviewer` FREIGABE, `quellenpruefer` FREIGABE.

## 2026-11-04 – C4 Englisch, Gliederung

- **Start bei Niveau A2 (aktualisiert am 2026-11-04).** Zuerst war A1 angenommen, weil „Einstieg ab SAP 2122“ unklar war. Der Lernende hat klargestellt: Gemeint ist sein heutiges Englisch, A2 (Selbsteinschätzung). Deshalb beginnt die Gliederung bei 1.3; 1.1 und 1.2 (A1) bleiben als optionale Wiederholung. Phase 1 schrumpft auf 6 Wochen (eigene Schätzung). Alternative: Einstufungstest vor dem Start (nicht im Backlog, daher nicht gebaut).
- **Drei Phasen:** Alltag und Ausland (A2, optional A1-Wiederholung), Fachenglisch IT (A2–B1), Sprachtest (optional). Entspricht dem Lernplan. B1 ist ein Wunschziel für den IT-Bereich, Zeitangaben sind eigene Schätzungen und stammen aus keiner Quelle.
- **Projekt Phase 2 knüpft an das Laravel-Projekt „Trainingstagebuch“ an**, damit Fachenglisch an echtem Material geübt wird (englische README, Pull-Request-Text). Alternative: eigenes, unabhängiges Beispiel.
- **Niveau-Zuordnung der Themenfelder ist eine eigene didaktische Einordnung**, keine offizielle Einstufung; sie wird bei der Ausarbeitung gegen die konkrete LearnEnglish-Seite geprüft.
- **Freigaben:** `quellenpruefer` NACHBESSERN (kleine Punkte, eingearbeitet), `reviewer` FREIGABE.

## 2026-11-04 – E1 AI Engineering

- **Quelle sind die Claude Docs unter platform.claude.com/docs/en** (Stand geprüft am 2026-11-04). Die alte Adresse docs.claude.com leitet dorthin um. Alternative: Quellen anderer Anbieter oder Blogs (laut Projektregeln nicht zulässig).
- **Keine Modellnamen, Preise und Limit-Zahlen in den Lektionen**, weil sie schnell veralten. Die Lektionen verweisen stattdessen auf die passenden Doku-Seiten. Alternative: konkrete Werte nennen (wären nach kurzer Zeit falsch und müssten ständig nachgepflegt werden).
- **Projekt Phase 1 ist ohne echten API-Aufruf lösbar**, weil Aufrufe Kosten und einen API-Schlüssel brauchen (siehe `docs/OFFEN.md`). Alternative: Projekt mit echten Aufrufen (erst nach Entscheidung des Lernenden zu Kosten und Schlüssel).
- **Phasen 2 bis 6 sind nur grob gegliedert**, die Ausarbeitung folgt in späteren Aufgaben. Grund: Die Doku ändert sich schnell, Details sollen erst kurz vor dem Lernen geprüft werden. Alternative: alle Phasen sofort ausarbeiten (höheres Risiko veralteter Inhalte).
- **(Reihenfolge geändert am 2026-11-09)** **`thema.yaml` hat `reihenfolge: 3`** (PHP/Laravel 1, Englisch 2 reserviert). Alternative: 2 vergeben und Englisch später verschieben (würde die Reihenfolge nachträglich ändern).
- **Freigaben:** `quellenpruefer` FREIGABE, `reviewer` FREIGABE.

## 2026-11-04 – Antworten des Lernenden zu C4/E1

- **Audio für Hörübungen (C4):** Eigene, gut verständliche Aufnahmen sind erlaubt. Ob echte Aufnahme oder Sprachausgabe, wird erst bei der Ausarbeitung der Hörlektionen entschieden, ohne Kosten und mit sauberer Lizenz. Grund: Fremde Audios dürfen nicht kopiert werden, Kosten sollen vermieden werden. Alternativen: Hörtexte nur verlinken (z. B. British Council LearnEnglish), Sprachausgabe im Browser, kostenpflichtige Sprachdienste (nicht gewollt).
- **API-Schlüssel (E1):** Der Lernende legt vorerst keinen API-Schlüssel an. Phase 1 kommt ohne Aufruf aus; Phasen mit echten Aufrufen sind bis zu einer neuen Entscheidung zurückgestellt. Grund: Kosten und Sicherheit des Schlüssels. Alternative: Schlüssel mit niedrigem Ausgabenlimit anlegen (aktuell nicht gewünscht).

## 2026-11-04 – C5 Englisch Phase 1

- **Entscheidung:** Phase 1 „Alltag und Ausland“ ab 1.3 (A2) ist in `backend/inhalte/englisch/` ausgearbeitet: 3 Lektionen mit Tests und das Projekt „Reiseplan“. Es gilt nur, was eine geprüfte Quelle (fast ausschließlich British Council LearnEnglish) hergibt; alles andere bleibt offen (siehe `OFFEN.md`, Abschnitt „Englisch (C5): Lücken in Phase 1“, und Backlog C6).
- **Grund:** CLAUDE.md Abschnitt 5: nichts erfinden, nur belegbare Aussagen. Lieber eine Lücke als ein unbelegter Inhalt.
- **Alternativen:** Lücken aus eigenem Wissen füllen (verworfen, kein Beleg); die ganze Aufgabe zurückstellen (verworfen, der belegte Teil ist sofort nutzbar).

Abweichungen von `docs/CURRICULUM_ENGLISCH.md`:

- **(a) 1.3.5 Hören ausgelassen.** Die Audio-Umsetzung steht aus (Backlog „Audio-Umsetzung“).
- **(b) 1.4.1 Reisen** (Bahn, Bus, Flug, Durchsagen) ausgelassen: keine belegte Quelle gefunden.
- **(c) 1.4.4 Restaurant und Arzt** ausgelassen: keine belegte Quelle.
- **(d) 1.5.5 Texte überfliegen** ausgelassen: keine belegte Quelle.
- **(e) 1.5.3 „Would you mind“ ausgelassen.** Die Gliederung erlaubt es nur bei Beleg; die LearnEnglish-Seite „Requests, offers and invitations“ nennt es nicht.
- **(f) 1.4.2 Wegbeschreibung** stützt sich auf ein LearnEnglish-Kids-PDF (British Council, Kinderniveau). Eine Erwachsenenseite wurde nicht gefunden.
- **(g) Zusätzlich aufgenommen, weil die Quelle es hergibt:** Abschnitt „Zwei Vergangenheiten zusammen“ (past continuous und past simple, A2-Seite) und „Ein Formular für die Unterkunft ausfüllen“ (A2-Aufgabe „An accommodation form“; in der Gliederung eigentlich 1.1.3, A1).
- **(h) Wortschatz** kommt nur als Teil der Lektionen vor, es gibt keinen eigenen Wortschatzabschnitt.
- **(i) „Persönliche E-Mails beginnen“** stützt sich auf eine B1-Seite; im Text als unsicher gekennzeichnet.
- **(j) Quellenlage:** Die Quelle ist fast nur British Council LearnEnglish. Für die Rechtschreibung der -ing-Form gibt es keine zweite unabhängige Quelle; sie ist als eigene Erklärung gekennzeichnet.
- **(k) Lektionsnamen:** `01-gerade-jetzt-und-vergangenes`, `02-unterwegs-im-ausland`, `03-schriftlicher-alltag`; `thema.yaml` hat `reihenfolge: 2`. Das Projekt „Reiseplan“ läuft in der App ohne Hörteil und mit 8 Punkten.

## 2026-11-04 – D1 Backend-Wiederholung, Teil 1

- **(a) Aufteilung:** D1 wird in mehrere kleine Teile zerlegt, Reihenfolge nach der Priorität im Backlog. Teil 1: Themen 3 Django, 4 Datenbanken, 5 DRF mit Testing, 6 Auth. Teil 2: 8 DevOps/CI/CD, 9 Monitoring. Teil 3: 1 HTTP, 2 Python, 7 erweiterte Konzepte, 10 SQL. Alternative: alles in einem Schritt (zu groß für eine Prüfung und ein Review).
- **(b) Quelle:** Die versionierte Django-Doku unter `/en/5.2/`, weil das Projekt Django 5.2 nutzt und die Seite „stable“ inzwischen Django 6.1 zeigt. Die DRF-Doku ist unversioniert; Stand geprüft am 2026-11-04. Alternative: „stable“ verlinken (würde Funktionen beschreiben, die im Projekt nicht gelten).
- **(c) Struktur (Reihenfolge geändert am 2026-11-09):** `thema.yaml` hat `reihenfolge: 4`. Die Phasen-Ordner tragen die Nummer des Themas aus dem Lernplan (03 bis 06). Lücken in der Nummerierung sind gewollt und vom Importer erlaubt. Alternative: fortlaufend 01 bis 04 nummerieren (Bezug zum Lernplan ginge verloren).
- **(d) Form:** Als Wiederholung formuliert, je Themenfeld ein bis drei Lektionen mit drei Abschnitten, je Phase ein kleines Projekt. Alternative: ausführliche Einführung (nicht nötig, Vorwissen ist laut Lernplan vorhanden).
- **(e) Umfang Thema 5:** „DRF“ umfasst Serializer, Views und Router, Pagination und Filter sowie Tests. Themen aus 7 (Caching, Task-Queues, Dateimanagement) kommen bewusst erst in Teil 3. Alternative: alles zu 7 jetzt mitnehmen (Teil 1 würde zu groß).
- **(f) Antwortreihenfolge:** Die richtige Antwort ist gleichmäßig auf die Positionen verteilt, weil die App die Antworten nicht mischt (siehe `OFFEN.md`). Alternative: immer an erster Stelle (würde erratbar).
- **Freigaben:** `quellenpruefer` und `reviewer` (Runde 2) stehen vor dem Merge noch aus.

## 2026-11-04 – D1 Backend-Wiederholung, Teil 2 (DevOps und Monitoring)

- **(a) Projekte auf Papier:** Die Projekte der Phasen 08 und 09 werden auf Papier bearbeitet. Es wird kein Konto, kein Server und keine kostenpflichtige Leistung eingerichtet (CLAUDE.md Abschnitt 7: Kosten und Sicherheit). Alternative: echtes Deployment bei Render (Kosten, Zugangsdaten).
- **(b) Nur erklärt, nicht eingerichtet:** Render, Sentry und Prometheus werden in den Lektionen erklärt, aber nicht eingerichtet. Alternative: Konten anlegen (siehe a).
- **(c) Eigene Regeln gekennzeichnet:** Regeln aus diesem Projekt (z. B. keine Secrets im Code, Zugangsdaten nur über Umgebungsvariablen) und eigene Ratschläge sind in den Lektionen als „Eigene Regel“ bzw. „Eigener Rat“ markiert und nicht als Aussage der Quelle dargestellt.
- **(d) Sentry SDK 3.0:** Die Lektion weist darauf hin, dass sich Einrichtung und Optionen mit SDK 3.0 ändern können; maßgeblich ist die aktuelle Sentry-Doku. Alternative: nur die ältere Variante zeigen (würde veralten).
- **Freigaben:** `quellenpruefer`: FREIGABE (alle Quellen erreichbar). `reviewer`: FREIGABE nach 2 Runden.

## 2026-11-05 – Render-Deployment vorbereitet

- **Frontend und Backend als getrennte Render-Dienste** (statische Seite + Web-Service), Verbindung per CORS (`django-cors-headers`) und `VITE_API_URL`. Grund: Architektur aus CLAUDE.md bleibt strikt getrennt. Alternative: Rewrite `/api/*` auf das Backend (braucht die Backend-Adresse schon in `render.yaml`) oder Frontend über Django ausliefern.
- **Migration, Inhalts-Import und Nutzeranlage im `startCommand`** statt `preDeployCommand`. Grund: Die Render-Doku nennt für den kostenlosen Tarif keine Zusage für Pre-Deploy-Befehle und keinen Shell-Zugang. Alle drei Befehle sind wiederholbar. Alternative: `preDeployCommand` (bezahlter Tarif).
- **Befehl `anlegen_nutzer`** legt den einzigen Nutzer aus `LERNTOOL_BENUTZER`/`LERNTOOL_PASSWORT` an, nur wenn noch keiner existiert. Grund: ohne Shell kein `createsuperuser`. Alternative: `createsuperuser --noinput` (schlägt beim zweiten Start fehl).
- **HTTPS-Absicherung nur mit `DJANGO_HTTPS_ERZWINGEN=True`**, nicht an `DEBUG` gekoppelt. Grund: Tests und CI laufen ohne HTTPS. Der Health-Check ist von der Umleitung ausgenommen. HSTS nur 1 Stunde, ohne Subdomains/Preload, weil `onrender.com` nicht dir gehört.
- **Kein `whitenoise`**, keine statischen Dateien aus Django: Die API liefert nur JSON.
- **Kostenlose Datenbank läuft nach 30 Tagen ab** (Render-Doku, Stand 2026-11-05). Entscheidung über einen bezahlten Tarif liegt beim Nutzer, siehe `docs/OFFEN.md`.

## 2026-11-05 – D1 Backend-Wiederholung, Teil 3 (HTTP, Python, erweiterte Konzepte, SQL)

- **(a) Versionen der Quellen:** Python-Quellen sind auf Version 3.13 festgelegt (`/3.13/`), Django auf 5.2. Grund: `/3/` zeigt auf 3.14, und dort ist `except` ohne Klammern erlaubt (PEP 758); das hätte eine Quizfrage mehrdeutig gemacht. Alternative: `/3/` ohne Version.
- **(b) Nur Theorie und Papier:** Redis, Celery und PostgreSQL werden nur erklärt und im Projekt auf Papier bearbeitet. Es wird kein Dienst eingerichtet, es entstehen keine Kosten. Alternative: Dienste lokal oder gehostet einrichten (Aufwand, Kosten).
- **(c) Celery unter Windows:** Laut Doku wird Celery unter Windows nicht offiziell unterstützt. Die Lektion enthält einen Hinweis; die Empfehlung WSL oder Docker ist eine eigene Empfehlung und als solche gekennzeichnet.

## 2026-11-05 – D2 DevSecOps-Wiederholung

- **(a) Labs nur Theorie:** Die praktischen Labs (Kali, Metasploitable, Juice Shop) werden nur als Theorie und Quiz behandelt, nichts wird eingerichtet oder angegriffen (CLAUDE.md Abschnitt 7: Sicherheit). Alternative: Labs lokal aufbauen (Aufwand, Risiko bei Fehlbedienung).
- **(b) Quellen:** BSI (Grundschutz und Veröffentlichungen), KRITISDachG, NIST SP 800-63B-4 (Passwörter) und OWASP Top 10 2025. Nur offizielle Quellen, keine Foren oder Blogs.
- **(c) Keine Rechtsberatung:** Die Lektionen zu Datenschutz und Recht erklären nur Grundlagen und sind keine Rechtsberatung. Alternative: Rechtsthemen weglassen (wäre für den Kurs zu lückenhaft).
- **Freigaben:** `quellenpruefer`: Nachbesserungen in Runde 1, KRITIS-Quelle korrigiert. `reviewer`: FREIGABE in Runde 2 (nur Nachprüfung).

## 2026-11-05 – Quizqualität (Antwortlänge und Position)

- **Falschantworten als plausible Verwechslungen, richtige Antwort zyklisch auf Position 1/2/3** – verhindert, dass die Länge oder Position die Lösung verrät. Alternative: Mischen im Frontend (bleibt als Idee im Backlog).
- **Ausnahmen:** Bei Codeantworten und Fachdefinitionen bleibt die richtige Antwort teils die längste. Bei Grammatikfragen sind falsche Antworten bewusst Fehlerformen.
- **Umfang:** Nur Antworttexte, keine Fakten geändert. `reviewer`: FREIGABE nach zwei Runden.

## 2026-11-05 – D3 Konzept-Vergleiche Django und Laravel

- **(a) Aufbau:** Neues Thema `django-laravel-vergleich` (Reihenfolge damals 6, seit 2026-11-09 3) mit einer Phase und sechs Vergleichs-Lektionen: Anmeldung und Passwörter, Datenbank und Migrationen, API, Tests, Docker, CI/CD. Jede Lektion zeigt dieselbe Aufgabe in Django und Laravel. Alternative: getrennte Lektionen je Framework (verdeckt die gemeinsame Idee).
- **(b) PHP-CI-Schritte (2026-11-05 belegt):** Die Schritte für PHP/Laravel in GitHub Actions stützen sich jetzt auf die `setup-php`-README, die Composer-Doku und die Laravel-Testing-Doku statt auf php.net. Grund: php.net beschreibt keine CI-Abläufe. Alternative: Abschnitt weglassen (Vergleich unvollständig).
- **(c) Nur Theorie:** Es wird nichts eingerichtet, keine Konten, keine Kosten.

## 2026-11-05 – Quizqualität D2/D3

- **Vorgehen:** Die Antwortzeilen wurden skriptgestützt ersetzt. Falsche Antworten sind typische Verwechslungen in ähnlicher Länge wie die richtige Antwort. Die richtige Antwort wird gleichmäßig auf Position 1, 2 und 3 gedreht (zyklisch). Alternative: nur im Frontend mischen (löst die Längenauffälligkeit nicht).
- **Grenze:** Bei Fachdefinitionen und Rechtstexten bleibt die richtige Antwort oft die längste, weil Genauigkeit Länge braucht. Das wurde nicht künstlich erzwungen, um keine Fakten zu verfälschen.
- **Freigabe:** `reviewer`: FREIGABE (nur Hinweise, behoben).

## 2026-11-09 – Einheitenlänge: 20 bis 30 Minuten statt kurzer Lektionen

- **Entscheidung:** Eine Einheit soll **mindestens 20 Minuten** (Wunsch des Lernenden), höchstens rund 30 Minuten beschäftigen (Lesen, Aufgaben, Quiz). **Einheit ist ein Abschnitt samt Quiz**, denn die App zeigt eine Lektion Abschnitt für Abschnitt. Eine Lektion hat meist 3 bis 4 Abschnitte und dauert entsprechend länger. Dafür bekommt jeder Abschnitt etwas mehr Erklärung, eine Merkhilfe oder typische Fehler, mindestens eine „Probier es selbst“-Aufgabe mit Kontrolle und zusätzliche Quizfragen.
- **Abweichung vom Lernplan:** Der Lernstil in `docs/LERNPLAN.md` nennt „kurze bildliche Erklärung“ und „nur wenige Kernpunkte pro Lektion“. Das bleibt der Stil jedes Abschnitts (einfache Sprache, Bilder, Beispiele). Neu ist die Dauer der Einheit. Auslöser: Der Nutzer fand die Einheiten beim Ausprobieren zu kurz (rund 3 bis 5 Minuten Text plus Quiz).
- **Umsetzung:** Die Aufgaben stehen als Markdown im Lektionstext (Überschrift „Probier es selbst“), das Frontend rendert Markdown schon. Kein neues Datenfeld, keine Änderung an Import oder Frontend. Alternative: eigenes Feld `aufgaben` im Schema (bessere Auswertung, aber Änderungen an Import, API und Frontend, nicht gefordert).
- **Kontrolle der Aufgaben:** Jede Aufgabe nennt die erwartete Ausgabe. Es gibt keine automatische Auswertung. Alternative: Aufgaben im Browser ausführen (Kosten und Sicherheit, nicht im Backlog).
- **Vorgehen:** Erst eine Musterlektion, dann Freigabe durch den Nutzer, dann Thema für Thema. Jede Lektion geht durch `quellenpruefer` und `reviewer`.

## 2026-11-09 – Qualifizierungsplan des künftigen Arbeitgebers als Orientierung

- **Entscheidung:** Der Plan des künftigen Arbeitgebers (Schwerpunkt PHP und Laravel) dient als Orientierung für die Reihenfolge und die Themen des Laravel-Curriculums. Er ersetzt `docs/LERNPLAN.md` nicht, sondern ergänzt ihn. Fehlende Themen stehen im Backlog unter F2.
- **Datenschutz:** Namen von Firma und Betreuern und andere persönliche Angaben aus dem Plan stehen nicht im Repository, nur die Themen. Grund: Das Repository liegt auf GitHub. Alternative: Plan im Wortlaut ablegen (unnötig, enthält Personendaten).
- **Reihenfolge (umgesetzt am 2026-11-09, siehe unten):** Laut Plan folgen auf Laravel-Grundlagen zuerst Datenbank, API, Auth, Queues, Tests und Performance. Docker, Kubernetes und AWS kommen im Plan nicht vor und rücken im Curriculum hinter diese Themen. Die Änderung ist mit dem Eintrag vom 2026-11-09 umgesetzt.

## 2026-11-09 – F3 Wochenplan zum Abarbeiten

- **Fester Plan ab Lernstart:** Die Zuteilung hängt nur vom Datum ab, nicht vom Fortschritt. Tag *n* (Montag bis Donnerstag, gezählt ab dem Lernstart) bekommt die Abschnitte *4n* bis *4n+3* der Lernreihenfolge. Was nicht erledigt wird, bleibt an seinem Tag und erscheint unter „Nachholen“. Grund: Wunsch des Lernenden („was ich an einem Tag nicht schaffe, muss ich nachholen“), er bleibt dadurch gefordert. Alternative: Plan rutscht nach (nimmt den Druck).
- **Lernreihenfolge:** Nach Thema, Phase, Lektion und Abschnitt, Englisch ausgenommen. Englisch hat einen eigenen täglichen Block (Montag bis Freitag, ein Abschnitt am Tag, eigene Zählung). Freitag hat keine neue Theorie (Test, Wiederholung, Wochenauswertung). Alternative: Englisch in die Theorie mischen (verträgt sich nicht mit dem festen Englisch-Block aus dem Lernplan).
- **Erledigt:** Abschnitt gelesen **und** Quiz abgegeben. Hat ein Abschnitt kein Quiz, genügt das Lesen. Alternative: nur lesen (Quiz würde nicht erzwungen).
- **Lernstart:** Einstellung `LERNTOOL_LERNSTART` (Standard 2026-11-16, ein Montag). Vor dem Start sind keine Abschnitte zugeteilt, die Planseite nennt das Startdatum. Liegt der Start am Wochenende oder mitten in der Woche, ist der nächste Lerntag der erste. Der Wunsch war „ab 13.11.“; der 13.11.2026 ist ein Freitag, der Nutzer hat den Montag bestätigt.
- **Nachholen-Liste begrenzt:** Höchstens 20 Einträge einzeln (`MAX_NACHHOLEN`), die Gesamtzahl steht daneben. Grund: Nach langer Pause bliebe die Seite sonst endlos.
- **Anzahl 4 pro Tag:** Richtwert nach dem Beispiel des Lernenden; mit Abschnitten von mindestens 20 Minuten sind das gut 1,5 Stunden Theorie am Vormittag (Lernplan: ca. 3 Std. Theorie). Änderbar über `THEORIE_PRO_TAG`.
- **Grenze:** Die Zuteilung ist nur so lang wie die vorhandenen Abschnitte. Sind alle zugeteilt, bleiben die Tage leer. Der Plan wird nicht gespeichert, sondern bei jedem Aufruf berechnet.

## 2026-11-09 – Lernreihenfolge und Curriculum-Umbau

- **Themenreihenfolge:** PHP/Laravel (1), Englisch (2), Django-Laravel-Vergleich (3), DevSecOps-Wiederholung (4), AI-Engineering (5), Backend-Wiederholung (6). Die Django-Wiederholung rückt ans Ende, weil sie Bekanntes auffrischt und der Einstieg beim Arbeitgeber über Laravel läuft. Der Vergleich folgt direkt nach Laravel, solange das Gelernte frisch ist. Alternative: alte Reihenfolge (Django früher) – brächte weniger für den Start.
- **Neue Phase 4 „Fortgeschrittenes Laravel“:** DI/Service-Container, Transaktionen, Events, Scheduler, Cache, N+1, Logging, OpenAPI, Yii2-Überblick (Themen aus dem Qualifizierungsplan, Backlog F2). Docker, Kubernetes und AWS/Cloudflare werden dadurch Phase 5 bis 7 und kommen nach allen Laravel-Themen. Das Projekt „Garmin-Auswertung“ hat nun drei Teile (Phasen 3, 4, 5). Gesamtrichtwert steigt von ca. 20 auf ca. 24 Wochen.
- **Hinweis:** Der Vergleich (Anmeldung, API, Docker) setzt Inhalte aus Phase 3 und 5 voraus; er ist erst sinnvoll, wenn diese Phasen ausgearbeitet sind (siehe `docs/OFFEN.md`).
- **Quellen für Yii2 und OpenAPI:** nur offizielle Seiten (Yii 2.0 Guide, OpenAPI Specification); Seiten werden bei der Ausarbeitung vom `quellenpruefer` geprüft.

## 2026-12-12 – Neuplanung 2027 (G1)

Grundlage: `docs/NEUPLANUNG_2027.md`. Sie ergänzt die `CLAUDE.md`. Wo beide sich widersprechen (XP und Level in Abschnitt 4, Offline-Modus im Backlog, Wochenplan mit Vormittag/Nachmittag), gilt die Neuplanung. Alternativen wurden mit dem Lernenden besprochen und verworfen; hier stehen die festen Ergebnisse.

1. **Rolle der App:** Übungsplatz zu den Firmenvideos. Die Videos folgen der Reihenfolge des Qualifizierungsplans (feste Annahme, beim Betreuergespräch im Januar abgleichen).
2. **Nutzung:** 1 bis 2 Stunden pro Tag in der Arbeitszeit nach den Videos, abends optional.
3. **Aufbau:** Woche = Modul mit Startmaske (Thema, Ziel, Sinn und Zweck, Zeit, Quellen), darin 4 bis 5 Kapitel à 20 bis 30 Minuten mit steigender Schwierigkeit. Freitag Projekttag.
4. **Voraussetzungsregel:** Jeder Projektschritt und jeder Meilenstein nutzt nur, was vorher gelernt wurde (Login erst in Woche 17).
5. **Spielerisch statt Punkte:** keine XP, keine Level, keine Tages-Serie. Sichtbar ist echter Fortschritt (Kapitel, Bauteile, Meilensteine). Abzeichen nur für echte Meilensteine.
6. **Kein Offline-Modus, kein Service Worker.** Die App bleibt installierbar (Web-Manifest und HTTPS). Das Minispiel braucht Internet.
7. **Kein automatisches Kürzen, keine Pufferwochen.** Liegengebliebenes landet im Bereich „Nachholen“. Die Wochenauswertung zeigt die Anzahl. Das ersetzt den festen Wochenplan aus F3 in seiner jetzigen Form (G5).
8. **Keine KI-Bewertung von Freitext, keine Checklisten-Bewertung.** Stattdessen Minispiele (Ausgabe vorhersagen, Code-Puzzle, Fehler finden, Begriff finden, Heimweg-Quiz).
9. **Kein Eingangstest.**
10. **Pausiert:** Englisch, AI Engineering, Django- und Backend-Wiederholung. Inhalte bleiben im Repo, werden nicht mehr angezeigt oder weitergebaut. Betrifft auch den Django-Laravel-Vergleich.
11. **Daten:** Entwickeln und Testen nur mit erfundenen Beispieldaten. Datenbank und `.env` nie ins Repo.
12. **Neueste Laravel-Version** als Annahme für alle Inhalte. Version vor jeder Lektion auf laravel.com/docs prüfen.
13. **Backlog F1 und F2 sind ersetzt durch Abschnitt G.** Die Themen aus F2 gehen in die Stufen 1 bis 4 auf.
14. **Rollen:** Die Lern-App baut Claude Code komplett. Im Jahresprojekt-Repo baut der Lernende das Backend selbst, Claude ist dort Mentor (Vorlage `CLAUDE_JAHRESPROJEKT.md`).

## 2026-12-14 – G2 Aufräumen

- **XP, Level und Level-3-Abzeichen entfernt**, ebenso der XP-Meilenstein. Die API `/api/dashboard/` liefert die Felder `xp`, `level`, `xp_im_level` und `xp_pro_level` nicht mehr. Eine Tages-Serie gab es im Code nie. Übrig bleiben Statistik, Themenfortschritt, vier Abzeichen für echte Meilensteine und zwei Meilenstein-Zähler. Alternative: Felder leer weiterliefern (toter Code).
- **Pausierte Themen per Feld `aktiv` am Thema** (Migration `0003_thema_aktiv`, Standard `true`). Im `thema.yaml` steht `aktiv: false` bei Englisch, AI Engineering, Backend-Wiederholung, DevSecOps-Wiederholung und Django-Laravel-Vergleich. Der Import liest das Feld. Themenliste, Themen-Detail, Dashboard und Wochenplan zeigen nur aktive Themen. Die Inhalte bleiben in Repo und Datenbank. Alternative: Konstante mit Slugs im Code (nicht pro Thema pflegbar). Direkte Adressen einzelner Lektionen sind noch erreichbar, G3 legt die Struktur neu an.
- **Service Worker entfernt, Manifest behalten:** `vite-plugin-pwa` ist deinstalliert, das Manifest liegt als `frontend/public/manifest.webmanifest` und ist in `index.html` verlinkt. Die App bleibt installierbar (Manifest und HTTPS), es gibt keinen Offline-Modus. Der Build erzeugt kein `sw.js`. Noch nicht getestet: die Installation auf einem echten Gerät, weil es kein Hosting mit HTTPS gibt.
- **`CLAUDE.md` angepasst** (Abschnitt 1 und 4): kein `vite-plugin-pwa`, keine XP und Level mehr.

## 2026-12-14 – G3 Datenmodell Stufe, Woche, Kapitel, Projekttag

- **Bestehende Modelle bleiben, nur die Anzeigenamen ändern sich:** Phase = Stufe, Lektion = Woche, Abschnitt = Kapitel (`verbose_name`). Grund: API, Fortschritt, Wochenplan und Frontend hängen an diesen Namen; ein Umbenennen brächte viel Risiko und keinen Nutzen für den Lernenden. Alternative: Modelle umbenennen (große Migration, Fortschritt müsste mit).
- **Neue Felder:** `Phase.monate` (Text, z. B. „1–2“), `Lektion.woche` (Nummer 1 bis 48, optional), `Lektion.ziel`, `.sinn`, `.zeit` (Startmaske; das Thema der Woche ist `titel`, die Quellen sind die vorhandenen `Quelle`), `Abschnitt.schwierigkeit` (1 bis 5, Standard 1, per Datenbank-Regel begrenzt). Alle neuen Textfelder sind optional, damit alte Inhalte gültig bleiben.
- **Steigende Schwierigkeit prüft der Import:** Innerhalb einer Woche darf die Schwierigkeit nicht sinken (Fehler). Wochennummern sind je Thema eindeutig. Alternative: Prüfung nur als Warnung (würde das Ziel „steigend“ nicht sichern).
- **Neues Modell `Projekttag`** (1:0..1 zur Woche, Titel und Beschreibung als Markdown). Fortschritt zum Projekttag und die Verknüpfung mit den Bauteilen des Jahresprojekts kommen mit G7. Alternative: Projekttag als Projektaufgabe der Stufe modellieren (Projektaufgaben hängen an der Stufe, nicht an der Woche, und haben eine Checkliste, die der Projekttag nicht braucht).
- **Migration der bestehenden PHP-Inhalte:** Die 16 PHP-Wochen bekommen `schwierigkeit` in den YAML-Dateien (Kapitel 1 = 1, Kapitel 2 = 2, … höchstens 5). Das ist eine Starthilfe nach Position, keine inhaltliche Bewertung. Startmasken und Wochennummern bleiben leer, sie entstehen in G10 mit den Wochen aus dem Plan. Die vorhandenen Phasen sind noch nicht die sechs Stufen des Plans.
- **Stand der Prüfung:** Import der kompletten Inhalte gegen eine frische Datenbank getestet (24 Phasen, 71 Lektionen, 211 Abschnitte). Das Frontend zeigt die neuen Felder noch nicht an (G8).

## 2026-12-14 – G4 Aufgabentypen

- **Ein Modell `Aufgabe` je Kapitel mit `typ` und JSON-Feld `daten`** statt vier Tabellen. Der Aufbau je Typ steht in `lernen/aufgaben.py` und wird beim Import und in den Tests geprüft. Grund: vier sehr ähnliche Typen, neue Typen ohne Migration. Alternative: je Typ ein Modell (mehr Code, nur für einen Lernenden kein Gewinn). Die Datenbank prüft den Inhalt von `daten` nicht, deshalb läuft jeder Inhalt über den Import.
- **Lösung nie in der Liste:** `GET /api/abschnitte/<id>/aufgaben/` liefert nur, was zum Lösen nötig ist. Puzzle-Teile und Auswahl-Optionen sind mit der Aufgaben-ID als Startwert gemischt (bei jedem Abruf gleich, nicht in Lösungsreihenfolge). Die Lösung kommt erst mit der Antwort auf `POST /api/aufgaben/<id>/pruefen/`.
- **Ohne Fortschrittsspeicherung:** Die Prüfung speichert nichts. Rückblick, Nachholen und das Heimweg-Quiz (G5 und G6) entscheiden, was gespeichert wird. Alternative: jetzt schon Versuche speichern (ohne Verwendung unnötige Daten).
- **Begriff finden:** Der Hauptbegriff ist **genau ein Wort**, Varianten (mit Artikel, Deutsch oder Englisch) dürfen mehrere Wörter haben. Verglichen wird nach Kleinschreibung, ohne Leerraum und ohne Satzzeichen (Unicode-Kategorien Z, P, C); Symbole wie `$` bleiben, damit `$this` und `this` verschieden sind. Umlaute werden vereinheitlicht (NFKC), `ß` gilt als `ss`. Im Modus „auswahl“ prüft der Import, dass genau eine Option passt. Kein „ungefähr richtig“ bei Tippfehlern: Das wäre eine unscharfe Bewertung ohne Beleg.
- **Code-Puzzle:** Die Antwort ist die Liste der gewählten Zeilen als Text in Reihenfolge. Ablenker dürfen keiner richtigen Zeile gleichen. Gleiche Zeilen wie `}` sind erlaubt.
- **Pausierte Themen:** Aufgaben pausierter Themen sind nicht abrufbar und nicht prüfbar (404).
- **Nicht in G4:** Die Oberfläche der Aufgaben (G8) und echte Aufgaben für die Wochen (G10, mit `quellenpruefer`). Die Aufgabentypen sind bisher nur mit erfundenen Testdaten geprüft.
## 2026-12-14 – G5 Rückblick und Nachholen

- **Rückblick = fünf zufällige Fragen aus dem Quiz des vorigen Kapitels** in der Lernreihenfolge aktiver Themen (über Wochengrenzen hinweg, pausierte Themen übersprungen). Beim ersten Kapitel und bei einem Vorgänger ohne Quiz ist die Liste leer. Die Auswertung speichert **nichts** und ändert keinen Fortschritt; die Wiederholung über Zeit übernimmt das Heimweg-Quiz (G6). Alternative: Rückblick-Ergebnisse speichern (würde mit G6 doppelt gezählt).
- **Nachholen nach Kalender:** Eine Woche (Lektion) je Kalenderwoche in Lernreihenfolge, Woche 1 ist die Woche des Lernstarts. Kapitel *n* ist am *n*-ten Wochentag dran, ab Kapitel 5 am Freitag (Projekttag), frühestens am ersten Lerntag. Beginnt der Lernstart mitten in der Woche (01.04.2027 ist ein Donnerstag), sind die ersten Kapitel am Lernstart dran. Alternative: fünf Lerntage ab Lernstart zählen (würde den Freitag verschieben). Nachholen heißt: Tag vorbei, Kapitel nicht erledigt (gelesen und Quiz abgegeben). Das Kapitel von heute zählt nicht. Der Plan rutscht nie nach, es gibt kein Kürzen.
- **Liste begrenzt:** höchstens 20 Einträge, die Gesamtzahl steht daneben (wie bisher). Die Wochenauswertung (G9) nutzt dieselbe Zahl.
- **Standard-Lernstart ist jetzt 2027-04-01** (`LERNTOOL_LERNSTART`, Einstellung bleibt änderbar).
- **Der alte Wochenplan (F3, `/api/wochenplan/`) bleibt vorerst**, weil die heutige Oberfläche ihn noch nutzt. Er wird mit der neuen Oberfläche (G8) abgelöst und dann entfernt. Die Entscheidung zu F3 („Plan teilt je vier Abschnitte pro Tag zu“) gilt damit nicht mehr für neue Arbeit.
- **Nicht in G5:** Oberfläche für Rückblick und Nachholen (G8). Beides ist nur mit erfundenen Testdaten geprüft.

## 2026-12-14 – G6 Heimweg-Quiz mit Leitner

- **Leitner-Regeln:** Fünf Fächer mit den Abständen 1, 3, 7, 14 und 30 Tagen. Richtig = ein Fach höher (Fach 5 bleibt), falsch = zurück in Fach 1. Die Karte ist nach dem Abstand ihres **neuen** Fachs fällig. Eine neue Frage startet in Fach 1, eine richtige erste Antwort bringt sie in Fach 2 (3 Tage). Alternative: richtige neue Fragen sofort höher einstufen (würde Unsicheres überspringen).
- **Fragenpool = die vorhandenen Quiz- und Testfragen aktiver Themen.** Ein eigener Pool je Woche mit Quelle je Frage kommt mit den Wochen-Inhalten (G10), dann lässt sich der Pool über ein weiteres Feld an `Frage` ergänzen. Fehlerhafte Fragen (nicht genau eine richtige und mindestens zwei Antworten) kommen nie in eine Runde.
- **Voraussetzungsregel auch hier:** Neue Fragen kommen nur aus Kapiteln, die der Lernende gelesen hat, und aus Tests, die er abgegeben hat. Fällige Karten haben Vorrang (niedrige Fächer, älteste zuerst), dann Neues in Lernreihenfolge; gemischt wird erst danach.
- **Runde:** Standard 15, auf Wunsch bis 20 Fragen (`anzahl`). Gibt es weniger passende Fragen, wird die Runde kürzer; gibt es keine, antwortet die API mit 409. Antworten werden **einzeln** abgegeben und sofort ausgewertet (Lösung, Erklärung, neues Fach, Serie), damit die Rückmeldung direkt kommt. Jede Frage zählt je Runde einmal, eine beendete Runde nimmt nichts mehr an. Alternative: ganze Runde auf einmal abgeben (spätere Rückmeldung).
- **Trefferserie nur in der Runde** (`HeimwegRunde.serie`, `beste_serie`), keine Serie über Tage (Entscheidung 5 der Neuplanung). Die Statistik nennt die beste Serie einer Runde, keine Tages-Serie.
- **Statistik je Thema:** Richtig und falsch (Summe über die Karten), Trefferquote, Karten je Fach, fällige Karten. Pausierte Themen fehlen. Einzelne Antworten werden nicht als Verlauf gespeichert, nur Zähler je Karte.
- **Nicht in G6:** Oberfläche (G8) und der Pool je Woche (G10). Nur mit erfundenen Testdaten geprüft.

## 2026-12-14 – G7 Jahresprojekt-Ansicht

- **Acht Bauteile, abgeleitet aus der Stufentabelle der Neuplanung:** drei in Stufe 1 (Trainingswerte bewerten, Datei einlesen und Kennzahlen, erste JSON-Endpunkte) und je eines für die Stufen 2 bis 6 (Datenbank mit TCX-Import, OpenAPI und Tests; Login, Rollen, Queue und Wochenbericht; Testsuite, Performance, CI und Deployment; Funktion umbauen; Zusatz-Feature mit Datenschutz-Check). Die Zeitangaben stammen aus der Tabelle (Woche 1, Wochen 2 bis 3, Wochen 4 bis 7, danach Monate je Stufe), nichts ist erfunden. **Das ist meine Aufteilung, weil der vollständige Plan nicht im Repo liegt:** bitte mit dem Wochenplan der Stufe (`docs/WOCHENPLAN_STUFE_<n>.md`) abgleichen. Geändert wird nur `backend/inhalte/jahresprojekt.yaml`, danach `import_inhalte`.
- **Inhalte im YAML, nicht im Code:** Gesamtsteckbrief (Titel, Ziel, Sinn, Umfang) und Bauteile (Kennung, Titel, Ziel, Sinn, Abdeckung, Zeit, Stufe) in einer Datei. Die Reihenfolge der Liste ist die Reihenfolge der Bauteile. Der Import löscht kein Bauteil, das in der Datei fehlt (Fortschritt hängt daran), und warnt stattdessen.
- **Alle Karten lesbar, bearbeitbar erst nach Erfüllung der Voraussetzung:** Bauteil 1 ist immer bearbeitbar, jedes weitere erst, wenn das vorherige **abgeschlossen** ist. Abgeschlossene bleiben bearbeitbar. Status je Bauteil: `abgeschlossen`, `offen`, `gesperrt`.
- **Abschluss macht der Lernende selbst** (`PUT …/abschluss/`), ohne automatische oder KI-Bewertung und ohne Checkliste (Entscheidung 8 der Neuplanung). Zurücknehmen geht, solange das nächste Bauteil nicht abgeschlossen ist (sonst 409), damit keine Lücke entsteht. Alternative: Abschluss automatisch aus erledigten Projekttagen (würde Bauteile ohne Projekttag nie abschließen).
- **Fortschritt pro Bauteil = erledigte von allen Projekttagen des Bauteils.** `Projekttag.bauteil` ist optional (YAML: `bauteil: <kennung>` im Projekttag der Wochendatei, der Import prüft die Kennung). Projekttage eines gesperrten Bauteils sind lesbar, aber nicht erledigbar (409); Projekttage ohne Bauteil sind nie gesperrt.
- **Nicht in G7:** Oberfläche (G8) und die Zuordnung echter Projekttage zu Bauteilen (G10). Aktuell hat noch keine Woche einen Projekttag, deshalb zeigen alle Bauteile 0 von 0. Nur mit erfundenen Testdaten geprüft.

## 2026-12-14 – G8 Neue Oberfläche

- **Reiterleiste unten, fünf Reiter** (Start, Lernen, Lernpfad, Projekt, Auswertung), mobil-first, mindestens 56 px hoch. Kopfzeile behält nur Logo und Abmelden.
- **Design-Tokens zentral in `frontend/src/index.css`:** Hintergrund `#070B16`, Karten `#111830`, Cyan und Violett, Schriftfamilien Space Grotesk, Inter, JetBrains Mono als Schrift-Stapel mit Systemschrift als Rückfall. **Die Schriften werden nicht geladen**, weil ein Google-Fonts-Aufruf die IP an Dritte sendet (Datenschutz). Eigenes Einbinden der Schriftdateien ist offen (docs/OFFEN.md).
- **Wochenplan-Seite entfernt** (F3 war durch die Neuplanung ersetzt). Der Backend-Endpunkt `/api/wochenplan/` bleibt vorerst bestehen, hat aber keine Oberfläche mehr; Entfernen ist eine eigene kleine Aufgabe.
- **Start:** Der große Knopf führt zum ältesten liegengebliebenen Kapitel (aus `/api/nachholen/`), sonst zu „Lernen“. Der Spruch ist ein fester Satz, keine Zufallsauswahl.
- **Nachtrag (G8b):** Oberflächen für Rückblick, Aufgabentypen und Heimweg-Quiz sind nachgereicht. Rückblick und Aufgaben blenden sich bei leeren Daten oder Fehlern still aus (sie sind Zusatz, keine Pflicht). Weiterhin offen: „zuletzt abgeschlossenes Kapitel“ im Hub, Wochenzusammenfassung und PDF (G9). Die Backend-Endpunkte dafür stehen (G4 bis G6). Auch der klickbare Entwurf war nicht lesbar, die Gestaltung folgt dem Text von Abschnitt 10; ein Abgleich mit dem Entwurf steht aus.

## 2026-12-14 – G9 Auswertung

- **Lernprotokoll als druckbare Seite statt serverseitigem PDF:** Die Seite zeigt den Entwurf, der Lernende ergänzt ihn und speichert ihn über den Druckdialog des Browsers als PDF. Grund: keine neue Abhängigkeit, kein Dateispeicher auf dem Server, und der Lernende prüft und ergänzt ohnehin vor der Abgabe. Alternative: PDF-Erzeugung im Backend (z. B. mit einer PDF-Bibliothek), würde den Stack erweitern. Die Ergänzungen werden **nicht gespeichert**, sie gehen beim Verlassen der Seite verloren.
- **Erreichtes Ziel = Quiz oder Test mit mindestens 70 % der Punkte** (`ZIEL_PROZENT`), darunter Verbesserungsbedarf. Die Schwelle ist meine Annahme, bitte bestätigen. Beleg ist immer das gespeicherte Ergebnis. Erledigte Projekttage und abgeschlossene Bauteile zählen als Ziele ohne Schwelle.
- **Zeitstempel sind „zuletzt bearbeitet“:** `Fortschritt.erledigt_am` wird bei jeder neuen Abgabe überschrieben, ein früherer Monat kann deshalb ein Ergebnis verlieren, wenn das Quiz später wiederholt wird. Ein Verlaufsprotokoll gibt es nicht.
- **„Liegen geblieben“ nur für die laufende Woche und den laufenden Monat,** weil der Stand der Vergangenheit nicht rückwirkend berechnet wird.
- **Trefferquote pro Thema:** liefert weiter das Heimweg-Quiz (`/api/heimweg/statistik/`) und die Gesamt-Trefferquote das Dashboard; die Wochenzusammenfassung zeigt die Trefferquote der Woche aus Quiz und Test.

## 2026-12-14 – G10 Woche 1

- **Nur Woche 1 gebaut.** Für Woche 1 nennt die Neuplanung Kapitel und Projekttag genau (Abschnitt 4). Für die Wochen 2 bis 8 steht nur die grobe Stufentabelle im Repo, der Wochenplan fehlt (`docs/WOCHENPLAN_STUFE_1.md` soll vor dem Bau der Stufe abgestimmt werden). Die Themen der Wochen zu erfinden, würde von den Firmenvideos abweichen. Deshalb Stopp, Eintrag in `docs/OFFEN.md`.
- **Fragenpool = Test der Woche** mit 15 Fragen. Das Heimweg-Quiz zieht seine Fragen aus Quizzen und Tests abgegebener Kapitel (G6). Ein eigener Pool je Woche mit Quelle je Frage bleibt offen.
- **Prüfung:** Quellenprüfung durch einen allgemeinen Agenten nach den Regeln aus `.claude/agents/quellenprüfer.md` (der Projekt-Agent war in dieser Sitzung nicht startbar). Ergebnis FREIGABE. Zusätzlich wurden alle Code-Ausgaben mit PHP 8.5 ausgeführt. **Stichproben durch den Lernenden stehen aus**, und die Mehr-KI-Prüfung aus Abschnitt 11 der Neuplanung ist nicht erfolgt.
- **Alte Lektionen bleiben:** `01-variablen-und-typen` und `02-operatoren-und-kontrollstrukturen` decken ähnlichen Stoff ab und erscheinen neben Woche 1. Der Import löscht nichts. Zusammenführen siehe OFFEN.
- **Security-Video** zu Typ-Tricks (Stufe 1) ist nicht gebaut (Audio-Werkzeug offen); ein Abschnitt zum Thema steht im Kapitel „Vergleiche“.

## 2026-12-14 – G11 Rollen-Durchläufe

- **Playwright mit erfundenen API-Antworten** (Abfangen von `/api/…` im Browser) statt voller Stack mit Datenbank: schnell, ohne echte Daten und ohne Geheimnisse in der CI. Der Vite-Entwicklungsserver wird dabei gestartet. Alternative: Backend und Datenbank in der CI starten (echter Ende-zu-Ende-Test, mehr Aufwand), siehe unten.
- **Rollen:** neuer Lernender (Start, alle fünf Bereiche, Projekt mit Sperre), Lernender mit Rückstand (Weiter-Knopf und Nachholen), Bedienung (Reiter mindestens 44 px hoch, kein seitliches Überlaufen), ohne Anmeldung. Je als PC (Desktop Chrome) und Handy (Pixel 7).
- **Nicht abgedeckt:** Lesen eines Kapitels, Quiz, Aufgaben, Heimweg-Quiz und Lernprotokoll im Browser; echte Anbindung ans Backend. Das sind sinnvolle nächste Durchläufe.
- **Neue Abhängigkeit:** `@playwright/test` (nur Entwicklung). Der Browser wird in der CI mit `playwright install` geladen.

## 2026-12-14 – Navigation oben, Start nach Entwurf

- **Auf Wunsch des Lernenden** steht die Navigation oben (Logo, fünf Bereiche, Abmelden), auf dem Handy in einer zweiten Zeile. Sie ersetzt die Reiterleiste unten aus G8.
- **Entwurf jetzt gelesen** (Dateien `Hub.dc.html` und `Main.dc.html` des Artefakts). Übernommen: Farbwerte, Kopfzeile mit Logo, die Karte „Wo du stehst“, der Spruch, „Liegen geblieben“. **Noch nicht übernommen:** der Hub mit großem Titel und Fortschrittsring am PC, die Kacheln „Deine Bereiche“, die Wochenübersicht „Diese Woche“ (Montag bis Freitag), die Symbole in den Listen und die Handy-Ansichten von Kapitel, Aufgaben und Auswertung. Zu klären: Wochenübersicht Montag bis Freitag setzt einen festen Tagesplan voraus, den die Neuplanung nicht vorsieht.
- **Neuer Endpunkt `/api/start/`:** Die Auswahl der aktuellen Woche und des nächsten Kapitels gehört ins Backend. Die aktuelle Woche ist die erste Woche aktiver Themen mit einem offenen Kapitel.
- **Name:** Der Entwurf grüßt mit „Hallo Nico“. Die App kennt keinen Vornamen, deshalb „Willkommen zurück“.
## 2026-12-14 – Alte Lektionen entfernt

- **Entscheidung des Lernenden:** Neustart zum 01.04.2027. Aus `backend/inhalte/php-laravel` sind alle alten Lektionen, die Phasen `02-laravel-kern` und `03-api-und-authentifizierung` sowie das alte Projekt „Trainingslog“ (es setzte Klassen und Composer voraus, die Woche 1 nicht kennt) gelöscht. Übrig ist Stufe 1 mit Woche 1. Die Dateien bleiben in der Git-Historie.
- **Datenbank:** Der Import löscht nie. In einer Datenbank, in der die alten Lektionen schon stehen, bleiben sie samt Fortschritt, bis sie von Hand entfernt werden. Betrifft nur eine lokale Entwicklungsdatenbank, ein Server ist noch nicht in Betrieb.
- **Vite-Proxy:** `BACKEND_URL` stellt die Backend-Adresse ein (Standard `http://localhost:8000`), weil der Port 8000 lokal von einem anderen Projekt belegt sein kann.

## 2026-12-14 – G10 Woche 4

- **Entscheidung:** Woche 4 (Laravel, Routing, Controller) wird ohne neue Funktion „Schwächste Themen“ gebaut. Der Projekttag verweist auf die vorhandene Auswertung „Trefferquote pro Thema“ (Neuplanung, Abschnitt 15). Die Frage an den Lernenden steht in `docs/OFFEN.md`.
- **Antwortreihenfolge:** Die richtige Antwort steht in Quiz, Test und Vorhersage-Aufgaben nicht mehr immer an erster Stelle, sondern unregelmäßig verteilt, weil das Backend diese Antworten nicht mischt.
- **Versionsfrage entfernt:** Eine Frage nach der aktuellen Laravel-Version veraltet. Stattdessen wird gefragt, wo man die Version prüft.
- **Reihenfolge:** Woche 4 setzt Klassen, Namensräume und Composer aus Woche 3 voraus. Woche 3 ist mit PR #55 in `main`, `main` wurde in diesen Branch übernommen.
- **Alternativen:** Zentrales Mischen im Backend (würde auch Woche 1 und 2 betreffen) bleibt als Verbesserung offen.

## 2026-12-14 – G10 Woche 5

- **Voraussetzungen (Regel aus „Voraussetzungen vor Verwendung“):** Woche 5 nutzt nur Gelerntes aus Woche 1 bis 4: Klassen, Namensräume und `use` (Woche 3), Artisan, Routen, Controller, `curl`, `.env` und `APP_DEBUG` (Woche 4). Neu eingeführt und erklärt: Middleware, `handle` mit `$next`, Alias in `bootstrap/app.php`, `config()` und `env()`, `.env.example`, `hash_equals`, Status 401.
- **Alias statt Klassenname:** Die Middleware wird in `bootstrap/app.php` mit einem Alias registriert, weil das die aktuelle Struktur von Laravel ist. Der Klassenname als Alternative wird genannt.
- **Quellen:** Neben laravel.com wird das PHP-Handbuch für `hash_equals` genutzt (offizielle Sprachdokumentation). Die Python-Brücken zu Django sind Eigenerklärungen, keine Doku-Aussagen.
- **Antwortverteilung und Länge:** Die richtige Antwort ist über die Positionen verteilt, und die falschen Antworten haben ähnliche Länge, damit die richtige nicht an der Länge erkennbar ist.

## 2026-12-14 – G10 Woche 6

- **Voraussetzungen:** Woche 6 nutzt Klassen, Constructor Promotion, Interfaces und Namensräume (Woche 3), Controller und Routen (Woche 4) sowie Middleware und `.env` (Woche 5). Neu erklärt: Abhängigkeit, Dependency Injection, Service, Service Container, `bind`, `singleton`, `instance` im Test und `intdiv` (mit Quelle). Der Service rechnet mit `foreach`, damit nur Gelerntes aus Woche 1 und 2 vorkommt. Vollständige Laravel-Tests (Anfrage senden, Antwort prüfen) folgen laut Wochenplan in Woche 23. Woche 6 zeigt nur das Prinzip mit `instance`.
- **Ordner:** `app/Services` und `app/Contracts` sind Konventionen, keine Vorgabe von Laravel. Das steht so im Text.
- **Projekttag „Wiederholung“:** Laut Wochenplan kein neuer Angriff. Der Projekttag wiederholt die Prüfliste aus Woche 4 und 5 am umgebauten Endpunkt.
- **Test-Ersatz:** Der Test trägt den Ersatz mit `$this->app->instance(...)` ein. Der Text warnt, dass ein Ersatz nie in die echte Anwendung gelangen darf.

## 2026-12-14 – G10 Woche 7

- **Voraussetzungen:** Woche 7 nutzt `Request $request` und Controller (Woche 4), Header und 401 (Woche 5), `(int) "abc"`, `filter_var` und `FILTER_VALIDATE_INT` (Woche 2) sowie `if`-Bedingungen (Woche 1). Neu erklärt: Query-String, Body, `query`, `input`, `header`, Standardwert, Statuscodes 200, 201, 400, 404, 500, Doku-Tabelle. `min` und `max` kommen bewusst nicht vor, die Grenzen werden mit `if` geprüft.
- **Validierung:** Laravel-Validierung (`validate`) folgt laut Wochenplan in Woche 13. Woche 7 prüft von Hand mit `filter_var` und zeigt, warum Validierung nötig ist.
- **Projekttag:** Aufgabe 1 baut den Parameter `tage` mit Handprüfung, Aufgabe 2 und 3 sind das Stören und Protokollieren, Aufgabe 4 dokumentiert den Endpunkt in `docs/API.md` und Aufgabe 5 prüft, dass nichts nach außen dringt. Der Doku-Abgleich steht im Projekttag, weil der Wochenplan „Endpunkte dokumentiert“ verlangt. Alles nur im eigenen Projekt auf dem eigenen Rechner.
- **Doku-Tabelle:** Die Endpunkte werden zuerst als Tabelle in `docs/API.md` des Lernprojekts dokumentiert. OpenAPI folgt in Woche 15.

## 2026-12-14 – G10 Woche 8

- **Aufbau:** Woche 8 ist der Phasenabschluss. Die fünf Kapitel wiederholen Woche 1 bis 7 (PHP, Weg einer Anfrage, Konfiguration und Geheimnisse, Aufbau und Eingaben) und führen das Projekt-Review ein. Neue Begriffe: Review, Befund, Schwere, Ort.
- **Projekttag:** Der große Projekttag ist eine Prüfliste über alle Wochen, ein Bericht (Befund, Ort, Schwere, Maßnahme) und das Aufräumen der Befunde mit Schwere hoch. Das entspricht der Wochenplan-Zeile 8.
- **Schwere:** Die Stufen hoch, mittel und niedrig sind eine Lernkonvention dieser App, kein Standard. Die Lektion kennzeichnet das.
- **Aufgabentypen:** Nur `fehler_finden`, `begriff_finden`, `ausgabe_vorhersagen` (nur wo Code eine Ausgabe liefert) und `code_puzzle`. Bewertungsfragen („welche Schwere?“, „welche Datei gehört nicht ins Repository?“) sind `fehler_finden`.
- **Zwischenbewertung:** Der Wochenplan nennt für Woche 8 keine Zwischenbewertung. Die Lektion erwähnt keine.

## 2026-12-14 – G13 Woche 9 (Stufe 2)

- **Phase:** Stufe 2 liegt in `inhalte/php-laravel/02-daten-und-api/` (Monate 3 bis 4). Das Projektbauteil ist `datenbank-import-openapi-tests`.
- **Modellnamen englisch:** Das Lernprojekt nennt Modelle `Player` und `TrainingSession`. Laravel bildet die Mehrzahl des Tabellennamens standardmäßig nach englischen Regeln und unterstützt kein Deutsch. Deutsche Modellnamen ergäben falsche Tabellennamen.
- **Datensparsamkeit:** Die Lektion erklärt Datenminimierung (DSGVO Art. 5 Abs. 1 lit. c) und weist auf Gesundheitsdaten (Art. 9) hin. Sie ist eine Einführung, keine Rechtsberatung. Praxisregeln ohne Doku-Beleg (Migrationen nach dem Lauf nicht mehr ändern, Datenbank sichern, keine Geheimnisse im Klartext) sind in den Texten gekennzeichnet.
- **Aufgabenregel:** Jede Aufgabe nutzt nur Begriffe, die in früheren Kapiteln oder Wochen eingeführt wurden. Befehls- und Dateiaufgaben ohne Code-Ausgabe sind `fehler_finden`, nicht `ausgabe_vorhersagen`.

## 2026-12-14 – G13 Woche 10 (Stufe 2)

- **Speichern ohne Mass Assignment:** Woche 10 speichert mit `new Modell()`, Eigenschaften und `save()`. Die Kurzform mit Array folgt in Woche 11.
- **SQL-Injection-Übung:** Die absichtlich unsichere Übung läuft nur lokal mit erfundenen Daten und hat Leitplanken (nur lesende Werte, Route nur in der lokalen Umgebung, danach entfernen, `git status` prüfen). Spaltennamen nur aus fester Liste, Parameterbindung mit `?`.

## 2026-12-14 – G13 Woche 11 (Stufe 2)

- **Mass Assignment nach Laravel 13:** Die 13.x-Doku zeigt die Liste erlaubter Felder als Attribut `#[Fillable([...])]` (Namensraum `Illuminate\Database\Eloquent\Attributes`). Die klassische Eigenschaft `$fillable` steht laut API-Referenz weiterhin (GuardsAttributes), die Eloquent-Seite erwähnt sie nicht. Die Lektion nennt das Attribut als Hauptform und die Eigenschaft als zweite Schreibweise.
- **Schlüsselname bei `belongsTo`:** Laravel leitet den Fremdschlüssel aus dem Methodennamen ab. Das Beispiel nutzt `session()` bei der Spalte `training_session_id`, damit das zweite Argument nötig ist.
- **`constrained()`:** Die Lektion sagt, es lege eine Fremdschlüssel-Regel an. Dass die Datenbank sie durchsetzt, ist in der Laravel-Doku nicht ausdrücklich belegt.
- **Faustregeln gekennzeichnet:** „Nie `$request->all()` an `create`“, „`with` meistens besser“ und „Rechte setzt nur eigener Code“ stehen als Faustregel ohne Doku-Beleg.
- **Prüfung:** Drei Review-Runden, `quellenpruefer` und `reviewer` haben freigegeben.

## 2026-12-15 – G13 Woche 12 (Stufe 2)

- **Projekttag-Leitplanken:** Nur lokale Übungs-Datenbank mit erfundenen Daten. `migrate:fresh` erst nach Prüfung der Konfiguration. Der Endpunkt ohne Eingabeprüfung läuft nur lokal und wird danach entfernt (`git status` prüfen). Tests, die Tabellen leeren, laufen nur gegen eine eigene Test-Datenbank.
- **Namensräume:** Aufgaben und Beispiele nennen die nötigen `use`-Zeilen (`RuntimeException`, `Exception`, `DB`) beziehungsweise `\RuntimeException`.
- **Gekennzeichnete Folgerungen:** „Verschluckter Fehler schreibt fest“ gilt für PHP-Exceptions. Für abgefangene SQL-Fehler (zum Beispiel PostgreSQL) ist es nicht belegt und im Text so vermerkt. Faustregeln ohne Doku-Beleg sind markiert.
- **curl-Beispiel:** Formularfelder mit doppelten Anführungszeichen, feste lokale Adresse und `curl.exe` (in Windows PowerShell ist `curl` ein Alias). Frühere Wochen nutzen noch `curl`, siehe OFFEN.md.
- **Prüfung:** `quellenpruefer` hat freigegeben. Der `reviewer` hat in Runde 1 (Namensräume, curl, Doku) ÜBERARBEITEN verlangt. Runde 2: nur kleine Lücken (`curl.exe`, `use` für `Fillable`), umgesetzt. Runde 3: `reviewer` hat freigegeben.

## 2026-12-15 – G13 Woche 13 (Stufe 2)

- **Projekttag-Leitplanken:** Nur lokale Dateien mit erfundenen Inhalten. Die Angriffsdatei zeigt nur auf eine selbst angelegte, harmlose Textdatei, nie auf Systemdateien oder Adressen im Netz. `LIBXML_NOENT` und `LIBXML_DTDLOAD` werden nie gesetzt, eine Billion-Laughs-Datei wird nicht gebaut. Endpunkt und Test-Uploads werden danach entfernt.
- **Nicht belegt, als Beobachtung formuliert:** Welchen Typ `mimes` für eine TCX-Datei erkennt, steht nicht in der Laravel-Doku. Der Projekttag lässt das beobachten.
- **Faustregeln gekennzeichnet:** Die eigenen Grenzen (Puls 30 bis 250), die `<!DOCTYPE`-Sperre mit `str_contains` (eigene zusätzliche Schicht, OWASP empfiehlt DTDs abzuschalten) und der Hinweis, dass die Sperre allein nicht reicht, sind als Einschätzung ohne Doku-Beleg markiert.
- **TCX-Pfad:** Pfad und Namensraum stammen aus dem offiziellen Garmin-Schema. Die Namensraum-Aussage zu XPath ist mit dem XPath-1.0-Standard (W3C) belegt.
- **Prüfung:** `quellenpruefer`: keine fachlichen Fehler, Punkte zu Quellenliste und Formulierung umgesetzt. `reviewer` Runde 1: ÜBERARBEITEN (DTD-Vorlage, `use`-Zeilen), umgesetzt. Runde 2: `reviewer` und `quellenpruefer` haben freigegeben.

## 2026-12-15 – G13 Woche 14 (Stufe 2)

- **Projekttag-Leitplanken:** Nur lokale Übungs-Datenbank mit erfundenen Daten. `APP_DEBUG=true` nur lokal und nur zum Beobachten, danach zurücksetzen, die `.env` ändert der Lernende selbst. Der XSS-Teststring ist harmlos (`<b>fett</b>`). Fehler-Route und Blade-Seite werden danach entfernt.
- **Nicht aufgenommen, weil nicht belegt:** Ob eine Resource `$hidden`-Felder automatisch ausblendet, der Text bei Debug aus („Server Error“) und das Verhalten von `ModelNotFoundException`. Die Lektion sagt dazu nichts.
- **Faustregeln gekennzeichnet:** Wenig Felder nach außen, Details ins Log statt in die Antwort, Rechte zusätzlich im eigenen Code prüfen, 500er bei `APP_DEBUG=false` nur mit allgemeiner Meldung.
- **React-Aussage:** „Werte in JSX werden automatisch kodiert“ stammt aus MDN, die Warnung zu `dangerouslySetInnerHTML` aus der React-Doku. Beide Quellen stehen in der Liste.
- **Prüfung:** `quellenpruefer`: FREIGABE, Feinschliff umgesetzt. `reviewer` Runde 1: ÜBERARBEITEN (`getFile` ohne Einführung ersetzt, Hinweise zu `use`, Route und Debug-Bildern), umgesetzt. Runde 2: `reviewer` hat freigegeben.

## 2026-12-15 – G13 Woche 15 (Stufe 2)

- **Projekttag-Leitplanken:** Nur lokales Übungsprojekt mit erfundenen Daten. Die OpenAPI-Datei wird von Hand geschrieben, ohne zusätzliche Pakete, und nicht in Online-Dienste hochgeladen (OWASP rät, die Dokumentation nur Berechtigten zugänglich zu machen). Test-Routen aus den Wochen 12 bis 14 werden bei der Inventur gefunden und entfernt.
- **Nicht aufgenommen, weil nicht belegt:** Die Spaltennamen von `route:list`, ob `security: []` an einer Operation einen Endpunkt als öffentlich kennzeichnet, und wie eine hochgeladene Datei im Request Body beschrieben wird. Die Lektion verweist dafür auf die Spezifikation.
- **Versionsangabe:** Die Beispiele nutzen `openapi: 3.1.0` aus der Lernseite der OpenAPI-Initiative. Welche Version die neueste ist, steht auf der Spezifikationsseite und wird nicht im Text festgeschrieben.
- **Faustregeln gekennzeichnet:** Test- und Debug-Routen nach dem Üben löschen. Dass Werkzeuge aus der Datei Seiten oder Tests erzeugen können, ist als Folgerung markiert.
- **Prüfung:** `quellenpruefer`: FREIGABE nach zwei Korrekturen (YAML-Aussage, Sanctum-Folgerung). `reviewer` Runde 1: ÜBERARBEITEN (geplanter Endpunkt, Aufräumregel, Inventar eingeführt), umgesetzt. Runde 2: FREIGABE.

## 2026-12-15 – G13 Woche 16 (Stufe 2)

- **Aufbau:** Woche 16 ist der Phasenabschluss, aufgebaut wie Woche 8. Drei Rückblick-Kapitel (Datenbank, Eingaben und Sicherheit, Antworten, Fehler und Beschreibung), ein Kapitel zum Zusammenspiel der Schritte eines Datei-Imports und ein Kapitel zum Projekt-Review mit Prüfliste für Monat 3 und 4.
- **Nur Geprüftes wiederholt:** Der Rückblick nennt nur Aussagen, die in den Wochen 9 bis 15 schon vom `quellenpruefer` freigegeben wurden. Neue Fakten gibt es keine. Die Quellenliste führt alle Quellen, auf die sich der Rückblick stützt (auch Blade, Requests, Filesystem, Konfiguration und das File Upload Cheat Sheet aus Woche 13 und 14). Faustregeln und Folgerungen sind im Text wie in Woche 12 bis 14 gekennzeichnet.
- **Projekttag:** Der große Projekttag ist eine Prüfliste über Woche 9 bis 15, ein Bericht (Befund, Ort, Schwere, Maßnahme), das Aufräumen der Befunde mit Schwere hoch und ein Durchlauf des ganzen Weges mit einer gültigen und einer kaputten Datei.
- **Schwere:** Hoch, mittel und niedrig bleiben eine Lernkonvention dieser App, kein Standard (wie in Woche 8).
- **Zwischenbewertung:** Die Zwischenbewertungen nach Monat 4 und 8 macht der Lernende mit seinem Betreuer. Die App baut dafür nichts und die Lektion erwähnt keine Bewertung.
- **Prüfung:** `quellenpruefer`: FREIGABE (auch nach den Ergänzungen). `reviewer` Runde 1: ÜBERARBEITEN (Quellenliste, Aufgabe 4 des Projekttags lauffähig, Prüfliste und Aufräumen vollständig, Faustregeln gekennzeichnet), umgesetzt. Runde 2: FREIGABE.

## 2026-12-15 – Videoliste und Stufe 3

- **Entscheidung des Lernenden:** Die Videoliste der Firma wird vorerst nicht beachtet, weil er sie noch nicht kennt. Der Wochenplan gilt unverändert. Der Abgleich folgt, sobald die Liste bekannt ist.
- **Folge:** Stufe 3 (Woche 17 bis 24) wird nach `docs/WOCHENPLAN_2027.md` gebaut, ohne vorherige Abstimmung mit der Videoliste.

## 2026-12-15 – G14 Woche 17 (Stufe 3)

- **Neue Phase:** `03-login-rechte-jobs` (Monate 5 bis 6) mit `phase.yaml`. Bauteil des Projekttags ist `login-rollen-queue-wochenbericht` aus `jahresprojekt.yaml`.
- **Quellen:** Laravel 13.x (Sanctum, Hashing, Authentifizierung, Routing, Rate Limiting) und OWASP (Authentication, Password Storage, Blocking Brute Force Attacks, Brute Force Attack). Die Seiten wurden vor dem Schreiben gelesen. Nicht in den Quellen belegt und deshalb weggelassen: die Syntax `throttle:6,1`, die Header `Retry-After` und `X-RateLimit-*`, ein eingebauter `api`-Limiter und der Standard-Statuscode einer Login-Ablehnung.
- **Statuscode 401:** Der Code der Login-Ablehnung ist eine Wahl der Lektion und im Text so gekennzeichnet. Die Lektion verlangt nur, dass beide Fehlerfälle gleich antworten.
- **SPA-Hinweis:** Die Sanctum-Doku rät für die eigene SPA von API-Tokens ab. Die Lektion übt Tokens trotzdem, weil Skripte und `curl.exe` sie nutzen, und sagt das offen.
- **Zeitunterschied:** Das Login-Beispiel rechnet ohne User keinen Hash. Die Lektion weist darauf hin, statt es zu verschweigen.
- **Prüfung Runde 1:** `quellenpruefer` NACHBESSERN (Formulierungen zu Brute Force, Argon2id und 72 Byte, Limiter-Text), `reviewer` ÜBERARBEITEN (use-Zeilen, Beispiel lauffähig, Projekttag mit Abmelde-Route und Ablauf, Hash-Cast nicht behauptet). Umgesetzt. Die Seite `/rate-limiting` (nur die `RateLimiter`-Fassade) wurde aus der Quellenliste genommen. Runde 2: `quellenpruefer` und `reviewer` haben freigegeben.

## 2026-12-15 – G14 Woche 18 (Stufe 3)

- **Quellen:** Laravel 13.x Autorisierung (Gates, Policies, Antworten, `before`) und OWASP (IDOR Prevention, Authorization Cheat Sheet, API1:2023 BOLA, API5:2023 BFLA). Die Seiten wurden vor dem Schreiben gelesen.
- **Weggelassen, weil nicht belegt:** `$this->authorize(...)` im Controller und `authorizeResource` (in den gelesenen Abschnitten nicht dokumentiert) sowie ein Laravel-Beispiel für „nur eigene Datensätze abfragen“. Die Übertragung des OWASP-Beispiels (Rails) auf Laravel ist im Text als Folgerung gekennzeichnet.
- **Annahmen der Lektion:** Die Rollen `trainer` und `spieler` liegen in einer Spalte `role` am User, die Tabelle der Einheiten hat eine Spalte `user_id`. Beides ist im Text als Annahme gekennzeichnet und wird im Projekttag per Migration angelegt.
- **Projekttag:** Die Lücke wird nur lokal und nur kurz mit einer unsicheren Route gezeigt, dann mit einer Policy geschlossen, die Route wieder entfernt und alles aufgeräumt.
- **Prüfung Runde 1:** `quellenpruefer` NACHBESSERN (OWASP-Formulierungen zu Tests, BOLA und BFLA, Status 403 nur bei `authorize`), `reviewer` ÜBERARBEITEN (nicht eingeführter Begriff, Spalte `user_id` im Projekttag, use-Zeilen und Namespaces, Gate `view-team` im Projekttag). Umgesetzt. Runde 2: `quellenpruefer` und `reviewer` haben freigegeben.

## 2026-12-15 – G14 Woche 19 (Stufe 3)

- **Quellen:** Laravel 13.x Events und Logging, dazu Datenbank (Transaktionen), Service Container und das PHP-Handbuch (Constructor Promotion) für Verweise auf frühere Wochen. Die Events- und Logging-Seiten wurden vor dem Schreiben gelesen.
- **Weggelassen, weil nicht belegt:** der Standardpfad der Logdatei (die Doku nennt `storage_path('logs/laravel.log')` nur für den Kanal `single`), `LOG_CHANNEL`, die Namen `ShouldHandleEventsAfterCommit` und `afterCommit` sowie der Helfer `event(...)`. Die Lektion verweist für die Logdatei auf `config/logging.php`.
- **Queue:** `ShouldQueue` wird nur als Ausblick auf Woche 20 erwähnt.
- **Projekttag:** Der Wochenplan nennt „Wiederholung“. Es gibt keinen neuen Angriff. Der Projekttag lässt die schwächsten Themen aus der Auswertung wiederholen und prüft den Projektschritt (Event nach dem Commit, Typhinweis, keine Geheimnisse im Event oder Log).
- **Prüfung Runde 1:** `quellenpruefer` FREIGABE (sechs kleine Präzisierungen umgesetzt, u. a. „beginnt mit `handle`“), `reviewer` ÜBERARBEITEN (use-Zeilen im Transaktionsbeispiel, Projekttag mit fehlgeschlagenem Import und `ShouldDispatchAfterCommit`, Test mit genauer Schwierigkeitsfolge). Umgesetzt. Runde 2: `reviewer` hat freigegeben, der `quellenpruefer` hatte schon in Runde 1 freigegeben.

## 2026-12-15 – G14 Woche 20 (Stufe 3)

- **Quellen:** Laravel 13.x Queues (Einleitung, Jobs erstellen, Auslösen, Worker, fehlgeschlagene Jobs, Testen) sowie Events, Datenbank, Service Container und Konfiguration für Verweise. Die Queues-Seite wurde vor dem Schreiben gelesen.
- **Weggelassen, weil nicht belegt oder unklar:** Job-Middleware, Batching, Supervisor und Horizon (nicht gelesen), der Befehl `queue:table` (die Doku nennt `make:queue-table`), `ShouldQueueAfterCommit` auf der Queues-Seite sowie Aussagen dazu, welche Daten in `failed_jobs` stehen. Die Lektion lässt den Lernenden die Tabelle selbst ansehen.
- **Folgerungen und Faustregeln:** Gekennzeichnet sind unter anderem „Job sieht den Stand von dann“, „unbegrenzte Versuche sind riskant“, „Job vor dem Commit abholbar“ und die Datensparsamkeit im Job.
- **Projekttag:** Ein Job scheitert absichtlich, landet in `failed_jobs`, wird geprüft, repariert und per `queue:retry` erneut ausgeführt. Danach wird aufgeräumt (Worker beenden, `queue:flush`).
- **Prüfung Runde 1:** `quellenpruefer` NACHBESSERN (Aufgabe zu `failed`, kleine Präzisierungen zu Queue-Empfehlung, `ModelNotFoundException`, `queue:restart` und PCNTL), `reviewer` ÜBERARBEITEN (falsche `failed`-Aufgabe, Reihenfolge im Projekttag, Aufräumen, Transaktionsbeispiel mit Woche 12, Listener und Job). Umgesetzt. Runde 2: `quellenpruefer` und `reviewer` haben freigegeben.

## 2026-12-16 – G14 Woche 21 (Stufe 3)

- **Quellen:** Laravel 13.x Cache (vollständig gelesen bis „Cache Failover“), dazu Konfiguration, Queues und Autorisierung für Verweise sowie OWASP Top 10 A01 für die Einordnung.
- **Weggelassen, weil nicht belegt:** `php artisan cache:clear`, die Variable `CACHE_STORE`, Standardwert und Einstellung des Prefix (der Standard-Treiber `database` ist dagegen belegt), Schlüsselschemata, `serializable_classes`, Failover, eigene Treiber und Cache-Events (der Rest der Seite lag nur als Zusammenfassung vor). `make:cache-table` statt `cache:table`.
- **Folgerungen und Faustregeln:** Gekennzeichnet sind die Schlüsselbildung mit Spieler-ID und Woche, „Autorisieren vor dem Cache-Zugriff“ und „nur berechnete Zahlen ablegen“. Die Doku sagt dazu nichts.
- **Projekttag:** Ein fester Schlüssel lässt Ben die Werte von Anna sehen. Der Schlüssel wird repariert, `Gate::authorize` steht vor dem Cache-Zugriff, `CalculateLoadJob` nutzt `Cache::forget` statt `flush`.
- **Prüfung:** `quellenpruefer`: FREIGABE (alle Doku-Aussagen gegen die Cache-Seite belegt). `reviewer`: Runde 1 ÜBERARBEITEN (zu lange richtige Antworten, schwache Treiber-Optionen, Gesundheitsdaten als Einschätzung kennzeichnen, Hilfsfunktion für den Schlüssel im Projekttag, Schlüssel im Puzzle mit Woche, Formulierung `flexible`), Runde 2 FREIGABE. Die Änderungen nach der Quellenprüfung betrafen nur Antwortformulierungen.

## 2026-12-16 – G14 Woche 22 (Stufe 3)

- **Quellen:** Laravel 13.x Task Scheduling (vollständig gelesen), dazu Queues, Sanctum und Autorisierung für Verweise (Inhalte aus Woche 17, 18 und 20) sowie das OWASP Authentication Cheat Sheet als weiterführender Verweis.
- **Weggelassen, weil nicht belegt:** `schedule:test` (steht nicht in der Doku), Windows-Aufgabenplanung statt Cron, Dateirechte und sensible Inhalte bei `sendOutputTo`, Schutz vor Shell-Injection bei `exec`.
- **Folgerungen und Faustregeln:** Gekennzeichnet sind „Schedule::job für den Wochenbericht“, „kein Gate und keine Policy läuft von selbst im Scheduler“, „nie Tokens, Passwörter oder Gesundheitsdaten in die Ausgabe schreiben“ und das Planen von `sanctum:prune-expired` (der Befehl stammt aus Woche 17).
- **Projekttag:** Ein Token wird „gestohlen“, mit `curl.exe` benutzt, eingegrenzt, widerrufen und das Aufräumen als geplante Aufgabe eingerichtet. Danach werden Ausgaben und Job-Konstruktor auf Geheimnisse geprüft.
- **Fehler beim Bau:** Eine Zeile mit Backtick am Anfang ohne Anführungszeichen ließ den Import scheitern. Der Test hat es gezeigt, behoben.
- **Prüfung:** `quellenpruefer`: Runde 1 NACHBESSERN (9 kleine Punkte: Zuschreibung „laut Doku“, prune-expired-Wortlaut, Ausgabe-Methoden nur bei command/exec, withoutOverlapping bei Jobs, Accept-Header), Runde 2 FREIGABE; die Closure ohne Namen bei `onOneServer` ist wörtlich belegt. `reviewer`: Runde 1 ÜBERARBEITEN (fehlender `WochenberichtJob` im Projekttag, zu simple Ausgabe-Aufgaben, schwache Antwortoptionen, Test zu schwach auf Kapitel 5), Runde 2 FREIGABE.

## 2026-12-16 – H1 Anzeigefehler aus dem manuellen Test

- **#77:** Das Backend liefert die Lösung als Index (Ausgabe vorhersagen) oder als Zeilennummer ab 1 (Fehler finden). Das Frontend übersetzt sie in Text. Das Backend blieb unverändert, weil die API-Antwort genutzt wird, wie dokumentiert.
- **#78:** Neue Komponente `InlineText` stellt nur Inline-Code in Backticks dar. Bewusst nicht der volle Markdown-Renderer, weil Fragen und Antworten kurz sind und keine Absätze, Listen oder Links brauchen.
- **#79:** Ursache waren die Inhalte, nicht das Frontend: In Woche 1 bis 3 stand die richtige Antwort bei allen 90 Fragen an erster Stelle (alle anderen Dateien sind verteilt). Die Antworten wurden dort umsortiert (je ein Drittel auf Platz 1, 2, 3), Fragen und Antworten blieben unverändert. Der neue Test `test_antwortpositionen.py` verlangt für jede Lektion ab 10 Fragen höchstens 60 % an erster Stelle. Mischen im Frontend bleibt ein Wunsch im Backlog („Später“).
- **Nicht angefasst:** #80 (Daten des Nutzers) und die Verbesserungsvorschläge #81 bis #86.

## 2026-12-16 – H3a Lernen-Seite

- **Anlass:** Zwei Screenshots des Nutzers (Lehrplan und Projekt-Übersicht einer Kursplattform) und Issue #84. Übernommen werden nur die Muster (großer Weiter-Knopf, Fortschritt, Status), nicht Optik oder Logo.
- **Daten:** Die Karte nutzt `GET /api/start/` (`naechstes`, `woche`), keine neue API. Die Heimweg-Karte nennt die fälligen Karten aus der Statistik.
- **Weggelassen:** Zahl der Fragen und Dauer einer Heimweg-Runde. Die Rundengröße steht nur im Backend (`heimweg.py`); sie im Frontend zu doppeln wäre Geschäftslogik im Frontend. Eine Anzeige bräuchte ein Feld in der Statistik-API (Vorschlag für später, Backend-Änderung).

## 2026-12-16 – H3b Projekt-Übersicht

- **Entscheidung:** Neue Komponente `FortschrittsRing` (SVG, ohne Bibliothek, ohne Animation) und eine Kachelliste je Bauteil über den bestehenden Karten. Die Karten bleiben unverändert und bekommen nur eine Anker-ID, damit die Kacheln dorthin springen.
- **Daten:** Nur `GET /api/jahresprojekt/` (`abgeschlossen`, `gesamt`, `status`). Die Prozentzahl ist reine Darstellung.
- **Barrierefreiheit:** Der Ring hat einen Text für Screenreader. Der Status steht in den Kacheln zusätzlich als Wort und Zeichen, nicht nur als Farbe.
- **Weggelassen:** Abzeichen („Deine Erfolge“) – dafür gibt es noch keine Meilenstein-Daten. Streak bleibt ausgeschlossen (Neuplanung 2027).

## 2026-12-16 – H3c Lernpfad mit Status je Woche

- **Entscheidung:** `GET /api/themen/<slug>/` liefert je Woche `kapitel_gesamt` und `kapitel_erledigt` für den angemeldeten Nutzer. Die Regel „erledigt = gelesen und Quiz abgegeben“ bleibt die vorhandene `erledigte_abschnitte` (dieselbe wie auf der Startseite). Der View berechnet die Menge einmal je Anfrage und gibt sie im Serializer-Kontext weiter. Die Kapitel werden vorgeladen (`lektionen__abschnitte`), es gibt keine Abfrage je Woche (Test dazu).
- **Keine Migration, kein neues Modell:** Alles wird beim Lesen berechnet.
- **„Als Nächstes“:** Das Frontend nutzt die Woche aus `GET /api/start/` (`woche.lektion_id`) und rechnet nichts selbst aus. Fehlt der Stand, wird keine Woche markiert.
- **Alternative verworfen:** Eigener Endpunkt für den Stand. Mehr Aufrufe, doppelte Regel, kein Vorteil.
- **Kompatibilität:** Die Felder sind neu und additiv, bestehende Felder bleiben unverändert.

## 2026-12-16 – G14 Woche 23

- **Inhalt:** Fünf Kapitel (Unit und Feature, erster Test und Datenbank, HTTP-Tests, Fakes, Sicherheitstests), Projekttag „Sicherheitstests schreiben“ (Bauteil `login-rollen-queue-wochenbericht`).
- **Begriff „Integrationstest“:** Laravel kennt nur die Ordner `tests/Unit` und `tests/Feature`. Der Integrationstest wird im Text als Folgerung eingeordnet (mehrere echte Teile zusammen, in Laravel typischerweise ein Feature-Test) und nicht als Doku-Aussage dargestellt.
- **Pest oder PHPUnit:** Die Beispiele zeigen PHPUnit-Klassen (`test_…`). Der Text nennt, dass Laravel beides unterstützt. Pest-Seiten sind keine zugelassene Quelle (`QUELLEN_PRAEFIXE`), deshalb steht nur die Laravel-Doku in den Quellen.
- **Faustregeln gekennzeichnet:** „Vorbereiten, Ausführen, Prüfen“, die Gegenprobe und „zuerst der rote Test“ sind als Faustregel oder Folgerung markiert, nicht als Doku.
- **Weitere Quelle:** OWASP Authorization Testing Automation Cheat Sheet. Es belegt nur das Prinzip, Zugriffsregeln automatisiert zu testen, nicht die Statuscodes oder IDOR. Die Codes stammen aus der Laravel-Doku (HTTP-Tests).
- **Quellenprüfung:** Runde 1 NACHBESSERN (keine sachlichen Fehler), Runde 2 FREIGABE. Gestrichen oder als Folgerung gekennzeichnet: die Option `--filter` (nicht in der Testing-Doku, jetzt nur „Argumente werden an Pest oder PHPUnit weitergereicht“), die Aussage zum Accept-Header, die Reihenfolge Fake, Aktion, Prüfung, die Zeitreise für Tokens und Caches. Die Fakes stehen in den Doku-Seiten zu Queues, Events, Mail, Benachrichtigungen, Dateispeicher und HTTP-Client, nicht auf der Mocking-Seite; deshalb stehen diese Seiten in der Quellenliste.
- **Review:** `reviewer` FREIGABE. Eingearbeitet: Beispielnamen aus den Wochen 19 und 20 (`SessionImported`, `CalculateLoadJob`), Faustregel zur Testdatenbank in `phpunit.xml`, Hinweis auf `git diff` bei der Gegenprobe. Die Ergänzungen nach der Quellenprüfung sind Kennzeichnungen als Folgerung oder Faustregel und Namen aus früheren Wochen, keine neuen Doku-Aussagen.
