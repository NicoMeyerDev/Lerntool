"""Tests für die Aufgabentypen (Backlog G4): Vergleichslogik, Prüfung, API und Import.

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.urls import reverse
from rest_framework.test import APIClient

from lernen import models as m
from lernen.aufgaben import (
    UngueltigeAntwort,
    normalisiere_begriff,
    oeffentliche_daten,
    pruefe_daten,
    werte_aufgabe_aus,
)
from lernen.inhalte_import import importiere_inhalte
from tests.fabrik import Inhalte
from tests.test_inhalte_import import fehler_von, lektion_daten, schreibe

pytestmark = pytest.mark.django_db

AUSGABE: dict[str, Any] = {
    "code": 'var_dump("1" == "01");',
    "optionen": ["bool(true)", "bool(false)", 'string(2) "01"'],
    "richtig": 0,
}
PUZZLE: dict[str, Any] = {
    "zeilen": ["$a = 1;", "$b = 2;", "echo $a + $b;"],
    "ablenker": ["echo $c;"],
}
FEHLER: dict[str, Any] = {"code": ["$a = 1;", "$b = '2'", "echo $a + $b;"], "fehlerzeile": 2}
BEGRIFF: dict[str, Any] = {
    "modus": "eingabe",
    "beschreibung": "Ein Werkzeug, das PHP-Pakete verwaltet.",
    "begriff": "Composer",
    "varianten": ["der Composer", "Paketmanager"],
}


# --- Vergleich für „Begriff finden“ ---------------------------------------------


@pytest.mark.parametrize(
    ("eingabe", "erwartet"),
    [
        ("Composer", "composer"),
        ("  COMPOSER  ", "composer"),
        ("Com-poser!", "composer"),
        ("der  Composer.", "dercomposer"),
        ("Straße", "strasse"),
        ("$this", "$this"),
        ("::", ""),
        ("Ärger", "ärger"),
    ],
)
def test_normalisierung(eingabe: str, erwartet: str) -> None:
    """Groß-/Kleinschreibung, Leerzeichen und Satzzeichen werden ignoriert."""
    assert normalisiere_begriff(eingabe) == erwartet


def test_zusammengesetzte_und_zerlegte_umlaute_sind_gleich() -> None:
    """„ä“ als ein Zeichen und als „a“ plus Punkte zählen gleich."""
    assert normalisiere_begriff("\u00e4rger") == normalisiere_begriff("a\u0308rger")


@pytest.mark.parametrize(
    ("antwort", "richtig"),
    [
        ("composer", True),
        (" Composer. ", True),
        ("der Composer", True),
        ("Der-Composer", True),
        ("Paketmanager", True),
        ("npm", False),
        ("", False),
        ("compose", False),
    ],
)
def test_begriff_eingabe(antwort: str, richtig: bool) -> None:
    """Hauptbegriff und Varianten gelten, Tippfehler nicht."""
    ergebnis = werte_aufgabe_aus("begriff_finden", BEGRIFF, antwort, "Erklärung")

    assert ergebnis.ist_richtig is richtig
    assert ergebnis.loesung == "Composer"
    assert ergebnis.erklaerung == "Erklärung"


def test_begriff_auswahl_vergleicht_den_text() -> None:
    """Im Auswahl-Modus wird der gewählte Text mit derselben Toleranz verglichen."""
    daten = {**BEGRIFF, "modus": "auswahl", "optionen": ["Composer", "Artisan", "Blade"]}

    assert werte_aufgabe_aus("begriff_finden", daten, "composer", "").ist_richtig
    assert not werte_aufgabe_aus("begriff_finden", daten, "Artisan", "").ist_richtig


def test_begriff_antwort_muss_text_sein() -> None:
    """Eine Zahl als Antwort auf „Begriff finden“ ist ungültig, nicht falsch."""
    with pytest.raises(UngueltigeAntwort):
        werte_aufgabe_aus("begriff_finden", BEGRIFF, 3, "")


# --- Auswerten der übrigen Typen ------------------------------------------------


def test_ausgabe_vorhersagen() -> None:
    """Die richtige Option zählt, eine andere nicht; außerhalb ist ungültig."""
    assert werte_aufgabe_aus("ausgabe_vorhersagen", AUSGABE, 0, "").ist_richtig
    falsch = werte_aufgabe_aus("ausgabe_vorhersagen", AUSGABE, 1, "")
    assert (falsch.ist_richtig, falsch.loesung) == (False, 0)
    for ungueltig in (3, -1, "0", True, None):
        with pytest.raises(UngueltigeAntwort):
            werte_aufgabe_aus("ausgabe_vorhersagen", AUSGABE, ungueltig, "")


def test_code_puzzle_reihenfolge_und_ablenker() -> None:
    """Nur die richtige Reihenfolge ohne Ablenker ist richtig."""
    richtig = ["$a = 1;", "$b = 2;", "echo $a + $b;"]

    assert werte_aufgabe_aus("code_puzzle", PUZZLE, richtig, "").ist_richtig
    assert not werte_aufgabe_aus("code_puzzle", PUZZLE, richtig[::-1], "").ist_richtig
    assert not werte_aufgabe_aus("code_puzzle", PUZZLE, [*richtig, "echo $c;"], "").ist_richtig
    assert not werte_aufgabe_aus("code_puzzle", PUZZLE, richtig[:2], "").ist_richtig


def test_code_puzzle_fremde_zeile_ist_ungueltig() -> None:
    """Eine Zeile, die nicht zur Aufgabe gehört, ist keine gültige Antwort."""
    with pytest.raises(UngueltigeAntwort):
        werte_aufgabe_aus("code_puzzle", PUZZLE, ["echo 'fremd';"], "")
    with pytest.raises(UngueltigeAntwort):
        werte_aufgabe_aus("code_puzzle", PUZZLE, "$a = 1;", "")


def test_code_puzzle_mit_doppelten_zeilen() -> None:
    """Gleiche Zeilen (z. B. „}“) sind erlaubt, die Reihenfolge entscheidet."""
    daten = {"zeilen": ["if ($x) {", "echo 1;", "}", "echo 2;", "}"]}

    assert werte_aufgabe_aus("code_puzzle", daten, daten["zeilen"], "").ist_richtig


def test_fehler_finden() -> None:
    """Die Zeilennummer ab 1 muss stimmen und im Code liegen."""
    assert werte_aufgabe_aus("fehler_finden", FEHLER, 2, "").ist_richtig
    assert not werte_aufgabe_aus("fehler_finden", FEHLER, 3, "").ist_richtig
    for ungueltig in (0, 4, "2", None):
        with pytest.raises(UngueltigeAntwort):
            werte_aufgabe_aus("fehler_finden", FEHLER, ungueltig, "")


# --- Prüfung der Daten ----------------------------------------------------------


@pytest.mark.parametrize(
    ("typ", "daten"),
    [
        ("ausgabe_vorhersagen", AUSGABE),
        ("code_puzzle", PUZZLE),
        ("code_puzzle", {"zeilen": ["a", "b"]}),
        ("fehler_finden", FEHLER),
        ("begriff_finden", BEGRIFF),
        (
            "begriff_finden",
            {**BEGRIFF, "modus": "auswahl", "optionen": ["Composer", "Artisan"]},
        ),
    ],
)
def test_gueltige_daten(typ: str, daten: dict[str, Any]) -> None:
    """Vollständige Aufgaben haben keine Fehler."""
    assert pruefe_daten(typ, daten) == []


@pytest.mark.parametrize(
    ("typ", "daten", "teil"),
    [
        ("unbekannt", {}, "unbekannter Typ"),
        ("code_puzzle", [], "Objekt"),
        ("ausgabe_vorhersagen", {**AUSGABE, "richtig": 3}, "richtig"),
        ("ausgabe_vorhersagen", {**AUSGABE, "richtig": True}, "richtig"),
        ("ausgabe_vorhersagen", {**AUSGABE, "optionen": ["a", "a"]}, "doppelte"),
        ("ausgabe_vorhersagen", {**AUSGABE, "code": " "}, "code"),
        ("code_puzzle", {"zeilen": ["nur eine"]}, "zeilen"),
        ("code_puzzle", {**PUZZLE, "ablenker": ["$a = 1;"]}, "Ablenker"),
        ("fehler_finden", {**FEHLER, "fehlerzeile": 4}, "fehlerzeile"),
        ("fehler_finden", {**FEHLER, "fehlerzeile": 0}, "fehlerzeile"),
        ("begriff_finden", {**BEGRIFF, "begriff": "zwei Wörter"}, "genau ein Wort"),
        ("begriff_finden", {**BEGRIFF, "begriff": "::"}, "Satzzeichen"),
        ("begriff_finden", {**BEGRIFF, "varianten": ["!!"]}, "varianten"),
        ("begriff_finden", {**BEGRIFF, "modus": "raten"}, "modus"),
        (
            "begriff_finden",
            {**BEGRIFF, "modus": "auswahl", "optionen": ["Artisan", "Blade"]},
            "Genau eine Option",
        ),
        (
            "begriff_finden",
            {**BEGRIFF, "modus": "auswahl", "optionen": ["Composer", "composer."]},
            "Genau eine Option",
        ),
    ],
)
def test_fehlerhafte_daten(typ: str, daten: Any, teil: str) -> None:
    """Fehlerhafte Aufgaben werden mit einer verständlichen Meldung abgelehnt."""
    assert any(teil in meldung for meldung in pruefe_daten(typ, daten))


# --- Öffentliche Daten ----------------------------------------------------------


def test_oeffentliche_daten_verraten_keine_loesung() -> None:
    """Weder `richtig`, `fehlerzeile`, `zeilen`, `ablenker` noch `begriff` sind sichtbar."""
    daten = {**BEGRIFF, "modus": "auswahl", "optionen": ["Composer", "Artisan"]}
    gesehen = [
        oeffentliche_daten(1, "ausgabe_vorhersagen", AUSGABE),
        oeffentliche_daten(1, "code_puzzle", PUZZLE),
        oeffentliche_daten(1, "fehler_finden", FEHLER),
        oeffentliche_daten(1, "begriff_finden", daten),
        oeffentliche_daten(1, "begriff_finden", BEGRIFF),
    ]

    schluessel = {k for eintrag in gesehen for k in eintrag}
    assert schluessel.isdisjoint({"richtig", "fehlerzeile", "zeilen", "ablenker", "begriff"})
    assert "varianten" not in schluessel


def test_puzzle_teile_enthalten_alle_zeilen_und_sind_stabil_gemischt() -> None:
    """Die Teile sind vollständig, für dieselbe Aufgabe gleich und nicht in Lösungsreihenfolge."""
    erster = oeffentliche_daten(7, "code_puzzle", PUZZLE)["teile"]
    zweiter = oeffentliche_daten(7, "code_puzzle", PUZZLE)["teile"]

    assert erster == zweiter
    assert sorted(erster) == sorted([*PUZZLE["zeilen"], *PUZZLE["ablenker"]])
    assert any(
        oeffentliche_daten(nr, "code_puzzle", PUZZLE)["teile"][: len(PUZZLE["zeilen"])]
        != PUZZLE["zeilen"]
        for nr in range(1, 20)
    )


# --- API ------------------------------------------------------------------------


def lege_aufgabe(inhalte: Inhalte, typ: str, daten: dict[str, Any]) -> m.Aufgabe:
    """Legt eine Aufgabe im Kapitel der Test-Inhalte an.

    Args:
        inhalte: Die Test-Inhalte.
        typ: Aufgabentyp.
        daten: Typdaten.

    Returns:
        Die gespeicherte Aufgabe.
    """
    return m.Aufgabe.objects.create(
        abschnitt=inhalte.abschnitt,
        typ=typ,
        anweisung="Löse die Aufgabe.",
        daten=daten,
        erklaerung="Darum.",
        reihenfolge=m.Aufgabe.objects.filter(abschnitt=inhalte.abschnitt).count() + 1,
    )


def test_api_liste_ohne_loesung(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Die Liste zeigt Typ, Anweisung und Daten, aber keine Lösung."""
    lege_aufgabe(inhalte, "fehler_finden", FEHLER)
    lege_aufgabe(inhalte, "ausgabe_vorhersagen", AUSGABE)

    antwort = client_angemeldet.get(
        reverse("abschnitt-aufgaben", kwargs={"pk": inhalte.abschnitt.pk})
    )

    assert antwort.status_code == 200
    assert [a["typ"] for a in antwort.json()] == ["fehler_finden", "ausgabe_vorhersagen"]
    assert "fehlerzeile" not in antwort.content.decode()
    assert '"richtig"' not in antwort.content.decode()


def test_api_pruefen_richtig_und_falsch(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Die Prüfung liefert Ergebnis, Lösung und Erklärung."""
    aufgabe = lege_aufgabe(inhalte, "fehler_finden", FEHLER)
    adresse = reverse("aufgabe-pruefen", kwargs={"pk": aufgabe.pk})

    falsch = client_angemeldet.post(adresse, {"antwort": 1}, format="json")
    richtig = client_angemeldet.post(adresse, {"antwort": 2}, format="json")

    assert falsch.json() == {"ist_richtig": False, "loesung": 2, "erklaerung": "Darum."}
    assert richtig.json()["ist_richtig"] is True


def test_api_pruefen_begriff_freitext(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Freitext wird tolerant verglichen."""
    aufgabe = lege_aufgabe(inhalte, "begriff_finden", BEGRIFF)

    antwort = client_angemeldet.post(
        reverse("aufgabe-pruefen", kwargs={"pk": aufgabe.pk}),
        {"antwort": " der COMPOSER! "},
        format="json",
    )

    assert antwort.json()["ist_richtig"] is True


@pytest.mark.parametrize("koerper", [{}, {"antwort": "x"}, {"antwort": None}, ["x"]])
def test_api_pruefen_ungueltig_ist_400(
    client_angemeldet: APIClient, inhalte: Inhalte, koerper: Any
) -> None:
    """Fehlende oder unpassende Antwort ergibt 400 statt 500."""
    aufgabe = lege_aufgabe(inhalte, "fehler_finden", FEHLER)

    antwort = client_angemeldet.post(
        reverse("aufgabe-pruefen", kwargs={"pk": aufgabe.pk}), koerper, format="json"
    )

    assert antwort.status_code == 400


def test_api_verlangt_anmeldung_und_kennt_unbekannte(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Ohne Anmeldung 401, für unbekannte Aufgaben 404."""
    aufgabe = lege_aufgabe(inhalte, "fehler_finden", FEHLER)

    ohne = APIClient().post(reverse("aufgabe-pruefen", kwargs={"pk": aufgabe.pk}), {"antwort": 1})
    unbekannt = client_angemeldet.post(
        reverse("aufgabe-pruefen", kwargs={"pk": 99999}), {"antwort": 1}, format="json"
    )

    assert (ohne.status_code, unbekannt.status_code) == (401, 404)
    assert (
        APIClient()
        .get(reverse("abschnitt-aufgaben", kwargs={"pk": inhalte.abschnitt.pk}))
        .status_code
        == 401
    )


def test_api_pausiertes_thema(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Aufgaben pausierter Themen sind weder in der Liste noch prüfbar."""
    aufgabe = lege_aufgabe(inhalte, "fehler_finden", FEHLER)
    m.Thema.objects.filter(pk=inhalte.thema.pk).update(aktiv=False)

    liste = client_angemeldet.get(
        reverse("abschnitt-aufgaben", kwargs={"pk": inhalte.abschnitt.pk})
    )
    pruefen = client_angemeldet.post(
        reverse("aufgabe-pruefen", kwargs={"pk": aufgabe.pk}), {"antwort": 2}, format="json"
    )

    assert liste.json() == []
    assert pruefen.status_code == 404


# --- Import ---------------------------------------------------------------------


def daten_mit_aufgaben() -> dict[str, Any]:
    """Baut eine Woche, deren erstes Kapitel zwei Aufgaben hat.

    Returns:
        Die Wochendatei als Dictionary für die YAML-Datei.
    """
    daten = copy.deepcopy(lektion_daten())
    daten["abschnitte"][0]["aufgaben"] = [
        {
            "typ": "fehler_finden",
            "anweisung": "Finde den Fehler.",
            "erklaerung": "Strichpunkt.",
            **FEHLER,
        },
        {"typ": "begriff_finden", "anweisung": "Wie heißt es?", **BEGRIFF},
    ]
    return daten


def test_import_speichert_und_ersetzt_aufgaben(tmp_path: Path) -> None:
    """Aufgaben entstehen beim Import und werden beim nächsten Import ersetzt."""
    schreibe(tmp_path, daten_mit_aufgaben())
    importiere_inhalte(tmp_path)

    kapitel = m.Abschnitt.objects.get(titel="Erster")
    assert [a.typ for a in kapitel.aufgaben.all()] == ["fehler_finden", "begriff_finden"]
    assert kapitel.aufgaben.first().daten == FEHLER  # type: ignore[union-attr]

    datei = tmp_path / "php-laravel" / "01-php-basics" / "01-variablen.yaml"
    neu = yaml.safe_load(datei.read_text(encoding="utf-8"))
    neu["abschnitte"][0]["aufgaben"] = neu["abschnitte"][0]["aufgaben"][:1]
    datei.write_text(yaml.safe_dump(neu, allow_unicode=True), encoding="utf-8")
    importiere_inhalte(tmp_path)

    assert kapitel.aufgaben.count() == 1


def test_import_lehnt_fehlerhafte_aufgabe_ab(tmp_path: Path) -> None:
    """Eine Aufgabe mit Fehler verhindert den ganzen Import und nennt die Stelle."""
    daten = daten_mit_aufgaben()
    daten["abschnitte"][0]["aufgaben"][0]["fehlerzeile"] = 9
    schreibe(tmp_path, daten)

    meldungen = fehler_von(tmp_path)

    assert any("Aufgabe 1" in meldung and "fehlerzeile" in meldung for meldung in meldungen)
    assert not m.Lektion.objects.exists()


@pytest.mark.parametrize("roh", ["keine Liste", [1], [{"typ": "unbekannt", "anweisung": "x"}]])
def test_import_formfehler_bei_aufgaben(tmp_path: Path, roh: Any) -> None:
    """Falsche Formen bei `aufgaben` werden gemeldet, nichts wird gespeichert."""
    daten = copy.deepcopy(lektion_daten())
    daten["abschnitte"][0]["aufgaben"] = roh
    schreibe(tmp_path, daten)

    assert fehler_von(tmp_path)
    assert not m.Aufgabe.objects.exists()
