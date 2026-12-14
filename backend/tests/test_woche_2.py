"""Tests für die mitgelieferten Inhalte von Woche 2 (Backlog G10).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db


@pytest.fixture
def woche_2() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 2 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-2-funktionen-arrays-dateien")


def test_woche_2_startmaske_und_kapitel(woche_2: m.Lektion) -> None:
    """Woche 2 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_2.abschnitte.all())

    assert woche_2.woche == 2
    assert all([woche_2.ziel, woche_2.sinn, woche_2.zeit])
    assert [k.titel for k in kapitel] == [
        "Funktionen",
        "Arrays",
        "Typdeklarationen",
        "Exceptions",
        "Dateien lesen",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_2.quellen.count() >= 5
    assert all(q.url.startswith("https://www.php.net/") for q in woche_2.quellen.all())


def test_woche_2_kommt_nach_woche_1(woche_2: m.Lektion) -> None:
    """Woche 2 steht in der Phase hinter Woche 1."""
    reihenfolge = list(woche_2.phase.lektionen.values_list("woche", flat=True))

    assert reihenfolge[:2] == [1, 2]


def test_woche_2_hat_quiz_aufgaben_und_fragenpool(woche_2: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_2.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_2.test.fragen.count() == 15


def test_woche_2_projekttag_gehoert_zum_bauteil_datei_einlesen(woche_2: m.Lektion) -> None:
    """Der Projekttag zeigt auf das Bauteil „Datei einlesen, Kennzahlen“."""
    assert woche_2.projekttag.bauteil is not None
    assert woche_2.projekttag.bauteil.slug == "datei-einlesen-kennzahlen"
