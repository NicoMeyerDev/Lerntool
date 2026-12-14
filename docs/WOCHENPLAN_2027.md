# Wochenplan 2027 (48 Wochen)

Gehört zu `docs/NEUPLANUNG_2027.md`, Abschnitt 4. Start: 01.04.2027.

Grundregel: ein Thema pro Woche, 4 bis 5 Kapitel à 20 bis 30 Minuten, ein Projektschritt, freitags der Projekttag. Jede Phase endet mit einer Abschlusswoche (Review und großer Projekttag). Es gibt keine Pufferwochen. "Wiederholung" am Projekttag heißt: kein neuer Angriff, sondern Wiederholung der schwächsten Themen.

Vor dem Bau einer Stufe den Wochenplan dieser Stufe noch einmal mit dem Nutzer abstimmen (er gleicht ihn mit der Videoliste der Firma ab). Die Wochen 33 bis 48 sind aus Zwei-Wochen-Blöcken verfeinert, weil der Nutzer dann im Betrieb an echten Aufgaben arbeitet. Dort plant die App mehr unterstützend als vorgebend.

## Stufe 1: Monat 1-2, modernes PHP und Laravel-Grundlagen

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 1 | Lokale Umgebung, PHP-Grundlagen: Variablen, Typen, `==` und `===`, Kontrollstrukturen | Skript bewertet fest eingetragene Trainingswerte | Erstes Skript: Trainingswerte bewerten, Typ-Tricks bei Vergleichen |
| 2 | Funktionen, Arrays, Typdeklarationen, Exceptions, Dateien lesen | Trainingsdatei einlesen, Dauer und Durchschnittspuls berechnen | Kaputte und böswillige Dateien |
| 3 | OOP: Klassen, Interfaces, Enums, Namespaces, Composer, erste Tests | Skript in Klassen umbauen, mit Tests absichern | Verwundbares Paket finden |
| 4 | Laravel: Projektstruktur, `artisan`, Routing, Controller. Danach Lernstandsbewertung der Firma | Laravel-Projekt anlegen, erster Endpunkt. Die App zeigt die schwächsten Themen zur Wiederholung | Offene Endpunkte |
| 5 | Middleware, Ablauf einer Anfrage, Konfiguration und `.env` | Middleware für einen API-Schlüssel | Debug-Modus und Secrets, die nach außen durchsickern |
| 6 | Service Container und Dependency Injection | Berechnung in einen Service auslagern | Wiederholung |
| 7 | Anfragen und JSON-Antworten, Endpunkte dokumentieren | Endpunkt liefert Kennzahlen als JSON, Endpunkte dokumentiert | Unerwartete Eingaben: warum Validierung nötig ist |
| 8 | Phasenabschluss Monat 1-2 | Projekt-Review, Aufräumen | Großer Projekttag: alles aus Monat 1-2 |

## Stufe 2: Monat 3-4, Daten und API

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 9 | Migrationen und Modelle | Tabellen für Spieler und Einheiten | Datensparsamkeit: was nicht in die Tabelle gehört |
| 10 | Eloquent und Query Builder | Einheiten speichern und abfragen | SQL-Injection |
| 11 | Beziehungen | Spieler, Einheiten, Messwerte verknüpfen | Mass Assignment |
| 12 | Transaktionen | Import vollständig oder gar nicht speichern | Kaputte Daten nach Abbruch |
| 13 | Request-Validierung und XML einlesen | TCX-Dateien hochladen und einlesen, Eingaben prüfen | XML-Angriffe und gefährliche Uploads |
| 14 | API Resources und Fehlerbehandlung | Saubere JSON-Antworten | Fehlermeldungen, die zu viel verraten; XSS durch gespeicherte Eingaben |
| 15 | OpenAPI | API dokumentieren | Vergessene Endpunkte finden |
| 16 | Phasenabschluss, Zwischenbewertung nach Monat 4 | Review | Großer Projekttag Monat 3-4 |

## Stufe 3: Monat 5-6, Login, Rechte, Hintergrundjobs

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 17 | Authentifizierung mit Tokens | Login für Spieler und Trainer | Brute Force und Rate Limiting |
| 18 | Policies und Gates | Trainer sieht Team, Spieler nur sich | Fremde Daten abrufen (IDOR) |
| 19 | Events und Listener | Ereignis "Einheit importiert" | Wiederholung |
| 20 | Queues und Jobs | Belastung im Hintergrund berechnen | Fehlgeschlagene Jobs sicher behandeln |
| 21 | Caching | Wochenwerte zwischenspeichern | Cache, der fremde Daten zeigt |
| 22 | Scheduler | Wochenbericht automatisch erstellen | Gestohlene Tokens |
| 23 | Unit-, Feature- und Integrationstests | Testsuite ausbauen | Sicherheitstests schreiben |
| 24 | Phasenabschluss Monat 5-6 | Review, Berechtigungskonzept dokumentieren | Großer Projekttag Monat 5-6 |

## Stufe 4: Monat 7-8, Qualität und Betrieb

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 25 | Teststrategie und Regressionstests | Tests für gefundene Fehler | Wiederholung |
| 26 | Debugging und Logging | Sinnvolles Logging einbauen | Gesundheitsdaten im Log |
| 27 | Profiling und Query-Optimierung | Langsame Abfragen beschleunigen, Performance-Analyse dokumentieren | Wiederholung |
| 28 | Monitoring | Fehlerüberwachung einrichten | Angriffe im Log erkennen |
| 29 | CI/CD | Pipeline mit Tests | Secrets im Repo |
| 30 | Security-Checks in der Pipeline | Code- und Paket-Scan einbauen | Verwundbare Pakete |
| 31 | Docker und Deployment-Grundlagen | App im Container, Deployment | Debug-Modus und fehlende Header |
| 32 | Phasenabschluss, Zwischenbewertung nach Monat 8 | Review | Großer Projekttag Monat 7-8 |

## Stufe 5: Monat 9-10, Umbau mit Bestand

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 33 | Fremden Code lesen | Eigene App wie Altcode analysieren: was sollte umgebaut werden? | Code-Review mit Security-Checkliste |
| 34 | Überblick Yii2 (nur offizielle Doku), Umbau planen | Tickets für den Umbau schreiben | Unsichere Muster in älterem Code |
| 35 | Refactoring | Eine Funktion umbauen | Wiederholung |
| 36 | API-Kompatibilität und Versionierung | Die bisherige API bleibt kompatibel | Vergessene alte Endpunkte |
| 37 | Datenkonsistenz | Daten sauber migrieren | Wiederholung |
| 38 | Integration und Integrationstests | Integrationstests für den Umbau | KI beim Umbau: was du immer selbst prüfen musst |
| 39 | Integrationsdokumentation | Umbau dokumentieren | Wiederholung |
| 40 | Phasenabschluss Monat 9-10 | Review | Großer Projekttag Monat 9-10 |

## Stufe 6: Monat 11-12, Abschlussprojekt

| Woche | Thema (passend zu den Videos) | Projektschritt | Projekttag am Freitag |
|---|---|---|---|
| 41 | Abschlussprojekt planen: Anforderungen und Architektur | Zusatz-Feature auswählen und planen, Methode wählen | Bedrohungsmodell der eigenen App |
| 42 | Abschlussprojekt: Datenmodell und Endpunkte | Feature: Datenmodell und Endpunkte | Wiederholung |
| 43 | Abschlussprojekt: bauen und testen | Feature bauen und testen | Sicherheits-Check des neuen Features |
| 44 | Abschlussprojekt: fertigstellen | Feature fertig bauen, Zwischenreview | KI-Risiken im Bedrohungsmodell |
| 45 | Betriebsvorbereitung | Feature für den Betrieb vorbereiten | Wiederholung |
| 46 | Architektur- und Testdokumentation | Projekt dokumentieren | Datenschutz-Check für Gesundheitsdaten |
| 47 | Präsentation vorbereiten | Präsentation erstellen | Abschluss-Check nach OWASP-Checkliste |
| 48 | Abschlusspräsentation und Kompetenzbewertung | Präsentation halten, Abschluss-Retrospektive | - |
