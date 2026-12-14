"""Tests für das Datenmodell Stufe, Woche, Kapitel und Projekttag (Backlog G3).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml
from django.db import IntegrityError, transaction
from django.urls import reverse
from rest_framework.test import APIClient

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte
from tests.fabrik import Inhalte
from tests.test_inhalte_import import fehler_von, lektion_daten, schreibe

pytestmark = pytest.mark.django_db


def woche_daten() -> dict[str, Any]:
    """Baut eine Woche mit Startmaske, steigender Schwierigkeit und Projekttag.

    Returns:
        Die Wochendatei als Dictionary für die YAML-Datei.
    """
    daten = copy.deepcopy(lektion_daten())
    daten.update(
        {
            "woche": 1,
            "ziel": "Du liest einfache PHP-Skripte.",
            "sinn": "Ohne Grundlagen kein Laravel.",
            "zeit": "5 Tage, 1–2 Std.",
            "projekttag": {"titel": "Trainingswerte bewerten", "beschreibung": "Baue ein Skript."},
        }
    )
    daten["abschnitte"][0]["schwierigkeit"] = 1
    daten["abschnitte"][1]["schwierigkeit"] = 3
    return daten


def test_import_speichert_startmaske_schwierigkeit_und_projekttag(tmp_path: Path) -> None:
    """Die neuen Felder der Woche, des Kapitels und der Stufe kommen in die Datenbank."""
    schreibe(tmp_path, woche_daten())
    phase_datei = tmp_path / "php-laravel" / "01-php-basics" / "phase.yaml"
    phase = yaml.safe_load(phase_datei.read_text(encoding="utf-8"))
    phase["monate"] = "1–2"
    phase_datei.write_text(yaml.safe_dump(phase, allow_unicode=True), encoding="utf-8")

    importiere_inhalte(tmp_path)

    woche = m.Lektion.objects.get(slug="variablen")
    assert (woche.woche, woche.ziel, woche.sinn, woche.zeit) == (
        1,
        "Du liest einfache PHP-Skripte.",
        "Ohne Grundlagen kein Laravel.",
        "5 Tage, 1–2 Std.",
    )
    assert list(woche.abschnitte.values_list("schwierigkeit", flat=True)) == [1, 3]
    assert woche.projekttag.titel == "Trainingswerte bewerten"
    assert woche.phase.monate == "1–2"


def test_neue_felder_sind_optional(tmp_path: Path) -> None:
    """Alte Dateien ohne die neuen Felder lassen sich weiter importieren."""
    schreibe(tmp_path)

    importiere_inhalte(tmp_path)

    woche = m.Lektion.objects.get(slug="variablen")
    assert (woche.woche, woche.ziel, woche.zeit) == (None, "", "")
    assert not m.Projekttag.objects.exists()
    assert set(woche.abschnitte.values_list("schwierigkeit", flat=True)) == {1}


def test_projekttag_wird_beim_erneuten_import_entfernt(tmp_path: Path) -> None:
    """Steht der Projekttag nicht mehr in der Datei, verschwindet er aus der Datenbank."""
    schreibe(tmp_path, woche_daten())
    importiere_inhalte(tmp_path)
    datei = tmp_path / "php-laravel" / "01-php-basics" / "01-variablen.yaml"
    daten = yaml.safe_load(datei.read_text(encoding="utf-8"))
    del daten["projekttag"]
    datei.write_text(yaml.safe_dump(daten, allow_unicode=True), encoding="utf-8")

    importiere_inhalte(tmp_path)

    assert not m.Projekttag.objects.exists()


@pytest.mark.parametrize("wert", [0, 6, "schwer", True, 2.5])
def test_ungueltige_schwierigkeit(tmp_path: Path, wert: Any) -> None:
    """Die Schwierigkeit muss eine Zahl von 1 bis 5 sein."""
    daten = woche_daten()
    daten["abschnitte"][1]["schwierigkeit"] = wert
    schreibe(tmp_path, daten)

    meldungen = fehler_von(tmp_path)

    assert any("schwierigkeit" in meldung for meldung in meldungen)


def test_schwierigkeit_darf_nicht_sinken(tmp_path: Path) -> None:
    """Innerhalb einer Woche steigt die Schwierigkeit oder bleibt gleich."""
    daten = woche_daten()
    daten["abschnitte"][0]["schwierigkeit"] = 4
    daten["abschnitte"][1]["schwierigkeit"] = 2
    schreibe(tmp_path, daten)

    assert any("nicht sinken" in meldung for meldung in fehler_von(tmp_path))


@pytest.mark.parametrize("wert", [0, 49, "eins", True])
def test_ungueltige_wochennummer(tmp_path: Path, wert: Any) -> None:
    """Die Wochennummer liegt zwischen 1 und 48."""
    daten = woche_daten()
    daten["woche"] = wert
    schreibe(tmp_path, daten)

    assert any("„woche“" in meldung for meldung in fehler_von(tmp_path))


def test_wochennummer_nur_einmal_je_thema(tmp_path: Path) -> None:
    """Zwei Wochen mit derselben Nummer im selben Thema werden abgelehnt."""
    schreibe(tmp_path, woche_daten())
    zweite = woche_daten()
    zweite["titel"] = "Zweite Woche"
    phase = tmp_path / "php-laravel" / "01-php-basics"
    (phase / "02-zweite.yaml").write_text(yaml.safe_dump(zweite, allow_unicode=True), "utf-8")

    assert any("Woche 1 kommt mehrfach vor" in meldung for meldung in fehler_von(tmp_path))


def test_projekttag_braucht_titel_und_beschreibung(tmp_path: Path) -> None:
    """Ein unvollständiger Projekttag wird gemeldet, nichts wird gespeichert."""
    daten = woche_daten()
    daten["projekttag"] = {"titel": "Nur Titel"}
    schreibe(tmp_path, daten)

    assert any("Projekttag" in meldung for meldung in fehler_von(tmp_path))
    assert not m.Lektion.objects.exists()


def test_datenbank_lehnt_schwierigkeit_ausserhalb_ab(inhalte: Inhalte) -> None:
    """Die Datenbank erzwingt 1 bis 5 auch ohne Import."""
    with pytest.raises(IntegrityError), transaction.atomic():
        m.Abschnitt.objects.filter(pk=inhalte.abschnitt.pk).update(schwierigkeit=6)


def test_api_liefert_startmaske_schwierigkeit_und_projekttag(
    client_angemeldet: APIClient, inhalte: Inhalte
) -> None:
    """Die Woche zeigt Startmaske, Kapitel zeigen die Schwierigkeit, der Projekttag ist da."""
    lektion = inhalte.lektion
    lektion.ziel, lektion.sinn, lektion.zeit, lektion.woche = "Ziel", "Sinn", "Zeit", 3
    lektion.save()
    m.Projekttag.objects.create(lektion=lektion, titel="Freitag", beschreibung="Bauen")
    m.Abschnitt.objects.filter(pk=inhalte.abschnitt.pk).update(schwierigkeit=2)

    daten = client_angemeldet.get(reverse("lektion", kwargs={"pk": lektion.pk})).json()

    assert (daten["woche"], daten["ziel"], daten["sinn"], daten["zeit"]) == (
        3,
        "Ziel",
        "Sinn",
        "Zeit",
    )
    projekttag = daten["projekttag"]
    assert (projekttag["titel"], projekttag["beschreibung"]) == ("Freitag", "Bauen")
    assert (projekttag["bauteil"], projekttag["erledigt"]) == (None, False)
    assert daten["abschnitte"][0]["schwierigkeit"] == 2


def test_api_ohne_projekttag_liefert_null(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Eine Woche ohne Projekttag zeigt `null`, keinen Fehler."""
    daten = client_angemeldet.get(reverse("lektion", kwargs={"pk": inhalte.lektion.pk})).json()

    assert daten["projekttag"] is None


def test_api_stufe_zeigt_monate(client_angemeldet: APIClient, inhalte: Inhalte) -> None:
    """Die Themen-Gliederung nennt die Monate der Stufe."""
    m.Phase.objects.filter(pk=inhalte.phase.pk).update(monate="1–2")

    daten = client_angemeldet.get(reverse("thema", kwargs={"slug": "php-laravel"})).json()

    assert daten["phasen"][0]["monate"] == "1–2"
