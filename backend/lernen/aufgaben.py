"""Aufgabentypen für das „Anwenden“ im Kapitel (Backlog G4): Daten prüfen und Antworten auswerten.

Vier Typen, die Daten liegen je Aufgabe als JSON in `Aufgabe.daten`:

* `ausgabe_vorhersagen`: `{"code": str, "optionen": [str, ...], "richtig": int}`
* `code_puzzle`: `{"zeilen": [str, ...] (richtige Reihenfolge), "ablenker": [str, ...]}`
* `fehler_finden`: `{"code": [str, ...] (eine Zeile je Eintrag), "fehlerzeile": int (ab 1)}`
* `begriff_finden`: `{"modus": "auswahl" | "eingabe", "beschreibung": str, "begriff": str,
  "varianten": [str, ...], "optionen": [str, ...] (nur bei „auswahl“)}`

Die Lösung verlässt das Backend erst nach der Abgabe (`oeffentliche_daten` entfernt sie). Es gibt
keine KI-Bewertung und keine Checklisten-Bewertung (docs/ENTSCHEIDUNGEN.md, 12.12.2026).
"""

import random
import unicodedata
from dataclasses import dataclass
from typing import Any, TypeGuard

#: Kennungen der Aufgabentypen.
AUSGABE_VORHERSAGEN = "ausgabe_vorhersagen"
CODE_PUZZLE = "code_puzzle"
FEHLER_FINDEN = "fehler_finden"
BEGRIFF_FINDEN = "begriff_finden"
TYPEN = (AUSGABE_VORHERSAGEN, CODE_PUZZLE, FEHLER_FINDEN, BEGRIFF_FINDEN)
#: Modi der Aufgabe „Begriff finden“: erst per Auswahl, später als freie Eingabe.
MODUS_AUSWAHL = "auswahl"
MODUS_EINGABE = "eingabe"
#: Grenzen für Aufgabendaten (Schutz vor versehentlich riesigen Dateien).
_MAX_ZEILEN = 40
_MAX_OPTIONEN = 8


class UngueltigeAntwort(Exception):
    """Die Antwort passt nicht zum Aufgabentyp (z. B. falscher Datentyp oder fremde Zeile)."""


@dataclass(frozen=True)
class AufgabenErgebnis:
    """Auswertung einer Aufgabe.

    Attributes:
        ist_richtig: Ob die Antwort richtig ist.
        loesung: Die Lösung in der Form, die die Oberfläche anzeigen kann.
        erklaerung: Kurze Begründung (kann leer sein).
    """

    ist_richtig: bool
    loesung: Any
    erklaerung: str


def normalisiere_begriff(text: str) -> str:
    """Macht einen Begriff vergleichbar: Groß-/Kleinschreibung, Leerraum und Satzzeichen entfallen.

    Buchstaben, Ziffern und Symbole wie `$` bleiben erhalten, damit `$this` und `this`
    verschieden sind. Umlaute werden vor dem Vergleich vereinheitlicht (NFKC), `ß` und `ss`
    gelten als gleich.

    Args:
        text: Der Begriff, wie er eingegeben oder gespeichert wurde.

    Returns:
        Den Begriff in Kleinschreibung ohne Leerraum und Satzzeichen (kann leer sein).
    """
    gefaltet = unicodedata.normalize("NFKC", text).casefold()
    return "".join(
        zeichen for zeichen in gefaltet if unicodedata.category(zeichen)[0] not in ("Z", "P", "C")
    )


def _ist_text(wert: Any) -> bool:
    """Prüft, ob der Wert ein nicht leerer Text ist."""
    return isinstance(wert, str) and bool(wert.strip())


def _ist_ganzzahl(wert: Any) -> TypeGuard[int]:
    """Prüft, ob der Wert eine echte Ganzzahl ist (Wahrheitswerte zählen nicht)."""
    return isinstance(wert, int) and not isinstance(wert, bool)


def _text_liste(wert: Any, name: str, minimum: int, fehler: list[str]) -> list[str]:
    """Liest eine Liste nicht leerer Texte.

    Args:
        wert: Der Wert aus den Daten.
        name: Feldname für die Fehlermeldung.
        minimum: Mindestanzahl der Einträge.
        fehler: Liste, an die Fehlermeldungen angehängt werden.

    Returns:
        Die Texte (leer, wenn der Wert ungültig ist).
    """
    if (
        not isinstance(wert, list)
        or len(wert) < minimum
        or len(wert) > _MAX_ZEILEN
        or not all(_ist_text(eintrag) for eintrag in wert)
    ):
        fehler.append(f"„{name}“ muss eine Liste von {minimum} bis {_MAX_ZEILEN} Texten sein")
        return []
    return [str(eintrag) for eintrag in wert]


def _pruefe_ausgabe(daten: dict[str, Any], fehler: list[str]) -> None:
    """Prüft die Daten einer Aufgabe „Ausgabe vorhersagen“."""
    if not _ist_text(daten.get("code")):
        fehler.append("„code“ fehlt oder ist leer")
    optionen = _text_liste(daten.get("optionen"), "optionen", 2, fehler)
    if len(optionen) > _MAX_OPTIONEN:
        fehler.append(f"„optionen“ hat mehr als {_MAX_OPTIONEN} Einträge")
    if len(set(optionen)) != len(optionen):
        fehler.append("„optionen“ enthält doppelte Antworten")
    richtig = daten.get("richtig")
    if not _ist_ganzzahl(richtig) or not 0 <= richtig < max(len(optionen), 1):
        fehler.append("„richtig“ muss die Nummer einer Option sein (ab 0)")


def _pruefe_puzzle(daten: dict[str, Any], fehler: list[str]) -> None:
    """Prüft die Daten einer Aufgabe „Code-Puzzle“."""
    zeilen = _text_liste(daten.get("zeilen"), "zeilen", 2, fehler)
    ablenker = daten.get("ablenker", [])
    if ablenker != []:
        ablenker = _text_liste(ablenker, "ablenker", 1, fehler)
    if isinstance(ablenker, list) and set(ablenker) & set(zeilen):
        fehler.append("Ein Ablenker ist gleich einer richtigen Zeile")


def _pruefe_fehler(daten: dict[str, Any], fehler: list[str]) -> None:
    """Prüft die Daten einer Aufgabe „Fehler im Code finden“."""
    code = _text_liste(daten.get("code"), "code", 2, fehler)
    zeile = daten.get("fehlerzeile")
    if not _ist_ganzzahl(zeile) or not 1 <= zeile <= max(len(code), 1):
        fehler.append("„fehlerzeile“ muss eine Zeilennummer im Code sein (ab 1)")


def _pruefe_begriff(daten: dict[str, Any], fehler: list[str]) -> None:
    """Prüft die Daten einer Aufgabe „Begriff finden“."""
    if not _ist_text(daten.get("beschreibung")):
        fehler.append("„beschreibung“ fehlt oder ist leer")
    begriff = daten.get("begriff")
    if not _ist_text(begriff):
        fehler.append("„begriff“ fehlt oder ist leer")
    elif len(str(begriff).split()) != 1:
        fehler.append("„begriff“ muss genau ein Wort sein")
    elif not normalisiere_begriff(str(begriff)):
        fehler.append("„begriff“ enthält nur Satzzeichen")
    varianten = daten.get("varianten", [])
    if not isinstance(varianten, list) or not all(
        _ist_text(v) and normalisiere_begriff(str(v)) for v in varianten
    ):
        fehler.append("„varianten“ muss eine Liste von Begriffen sein")
    modus = daten.get("modus", MODUS_AUSWAHL)
    if modus not in (MODUS_AUSWAHL, MODUS_EINGABE):
        fehler.append(f"„modus“ muss „{MODUS_AUSWAHL}“ oder „{MODUS_EINGABE}“ sein")
    if modus == MODUS_AUSWAHL:
        optionen = _text_liste(daten.get("optionen"), "optionen", 2, fehler)
        if len(optionen) > _MAX_OPTIONEN:
            fehler.append(f"„optionen“ hat mehr als {_MAX_OPTIONEN} Einträge")
        gueltig = _akzeptierte_begriffe(daten)
        treffer = [o for o in optionen if normalisiere_begriff(o) in gueltig]
        if len(treffer) != 1:
            fehler.append("Genau eine Option muss dem Begriff oder einer Variante entsprechen")


_PRUEFER = {
    AUSGABE_VORHERSAGEN: _pruefe_ausgabe,
    CODE_PUZZLE: _pruefe_puzzle,
    FEHLER_FINDEN: _pruefe_fehler,
    BEGRIFF_FINDEN: _pruefe_begriff,
}


def pruefe_daten(typ: str, daten: Any) -> list[str]:
    """Prüft die Daten einer Aufgabe auf Form und Widersprüche.

    Args:
        typ: Kennung des Aufgabentyps.
        daten: Die Daten der Aufgabe.

    Returns:
        Die gefundenen Fehler (leer, wenn alles passt).
    """
    if typ not in TYPEN:
        return [f"unbekannter Typ „{typ}“ (erlaubt: {', '.join(TYPEN)})"]
    if not isinstance(daten, dict):
        return ["Die Daten der Aufgabe müssen ein Objekt sein"]
    fehler: list[str] = []
    _PRUEFER[typ](daten, fehler)
    return fehler


def _akzeptierte_begriffe(daten: dict[str, Any]) -> set[str]:
    """Sammelt alle akzeptierten Schreibweisen (Hauptbegriff und Varianten, normalisiert).

    Args:
        daten: Die Daten einer Aufgabe „Begriff finden“.

    Returns:
        Die normalisierten, nicht leeren Begriffe.
    """
    roh = [daten.get("begriff"), *(daten.get("varianten") or [])]
    return {normalisiere_begriff(str(b)) for b in roh if isinstance(b, str)} - {""}


def _gemischt(eintraege: list[str], schluessel: int) -> list[str]:
    """Mischt Einträge reproduzierbar, damit die Reihenfolge nicht die Lösung verrät.

    Args:
        eintraege: Die Einträge.
        schluessel: Startwert des Mischens (die ID der Aufgabe), damit jeder Abruf gleich ist.

    Returns:
        Eine neue, gemischte Liste.
    """
    kopie = list(eintraege)
    random.Random(schluessel).shuffle(kopie)  # noqa: S311 (kein Sicherheitszweck)
    return kopie


def oeffentliche_daten(aufgabe_id: int, typ: str, daten: dict[str, Any]) -> dict[str, Any]:
    """Liefert, was die Oberfläche vor der Abgabe sehen darf: nie die Lösung.

    Args:
        aufgabe_id: ID der Aufgabe (Startwert für das Mischen).
        typ: Kennung des Aufgabentyps.
        daten: Die vollständigen Daten der Aufgabe.

    Returns:
        Die Daten ohne Lösung; Puzzle-Teile und Optionen sind gemischt.
    """
    if typ == AUSGABE_VORHERSAGEN:
        return {"code": daten["code"], "optionen": daten["optionen"]}
    if typ == CODE_PUZZLE:
        return {"teile": _gemischt([*daten["zeilen"], *daten.get("ablenker", [])], aufgabe_id)}
    if typ == FEHLER_FINDEN:
        return {"code": daten["code"]}
    modus = daten.get("modus", MODUS_AUSWAHL)
    oeffentlich: dict[str, Any] = {"modus": modus, "beschreibung": daten["beschreibung"]}
    if modus == MODUS_AUSWAHL:
        oeffentlich["optionen"] = _gemischt(daten["optionen"], aufgabe_id)
    return oeffentlich


def _liste_von_texten(antwort: Any) -> list[str]:
    """Prüft, dass die Antwort eine Liste von Texten ist.

    Raises:
        UngueltigeAntwort: Bei anderem Datentyp.
    """
    if not isinstance(antwort, list) or not all(isinstance(e, str) for e in antwort):
        raise UngueltigeAntwort("Erwartet wird eine Liste von Zeilen.")
    return list(antwort)


def werte_aufgabe_aus(
    typ: str, daten: dict[str, Any], antwort: Any, erklaerung: str
) -> AufgabenErgebnis:
    """Wertet die Antwort auf eine Aufgabe aus.

    Args:
        typ: Kennung des Aufgabentyps.
        daten: Die vollständigen Daten der Aufgabe.
        antwort: Die Antwort des Lernenden: Nummer der Option (Ausgabe vorhersagen), Liste der
            Zeilen in gewählter Reihenfolge (Puzzle), Zeilennummer ab 1 (Fehler finden) oder
            Text (Begriff finden).
        erklaerung: Die Erklärung der Aufgabe.

    Returns:
        Ob richtig, die Lösung und die Erklärung.

    Raises:
        UngueltigeAntwort: Wenn die Antwort nicht zum Typ passt.
    """
    if typ == AUSGABE_VORHERSAGEN:
        if not _ist_ganzzahl(antwort) or not 0 <= antwort < len(daten["optionen"]):
            raise UngueltigeAntwort("Erwartet wird die Nummer einer Option.")
        loesung: Any = daten["richtig"]
        richtig = antwort == loesung
    elif typ == CODE_PUZZLE:
        gewaehlt = _liste_von_texten(antwort)
        erlaubt = [*daten["zeilen"], *daten.get("ablenker", [])]
        if any(zeile not in erlaubt for zeile in gewaehlt):
            raise UngueltigeAntwort("Die Antwort enthält eine Zeile, die nicht zur Aufgabe gehört.")
        loesung = list(daten["zeilen"])
        richtig = gewaehlt == loesung
    elif typ == FEHLER_FINDEN:
        if not _ist_ganzzahl(antwort) or not 1 <= antwort <= len(daten["code"]):
            raise UngueltigeAntwort("Erwartet wird eine Zeilennummer im Code.")
        loesung = daten["fehlerzeile"]
        richtig = antwort == loesung
    elif typ == BEGRIFF_FINDEN:
        if not isinstance(antwort, str):
            raise UngueltigeAntwort("Erwartet wird ein Text.")
        loesung = daten["begriff"]
        richtig = normalisiere_begriff(antwort) in _akzeptierte_begriffe(daten)
    else:
        raise UngueltigeAntwort(f"Unbekannter Aufgabentyp „{typ}“.")
    return AufgabenErgebnis(ist_richtig=richtig, loesung=loesung, erklaerung=erklaerung)
