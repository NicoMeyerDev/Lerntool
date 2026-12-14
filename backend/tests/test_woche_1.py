"""Tests für die mitgelieferten Inhalte von Woche 1 (Backlog G10).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db


@pytest.fixture
def woche_1() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 1 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-1-variablen-typen-vergleiche")


def test_woche_1_startmaske_und_kapitel(woche_1: m.Lektion) -> None:
    """Woche 1 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_1.abschnitte.all())

    assert woche_1.woche == 1
    assert all([woche_1.ziel, woche_1.sinn, woche_1.zeit])
    assert [k.titel for k in kapitel] == [
        "Variablen und Typen",
        "Strings und Ausgabe",
        "Vergleiche mit == und ===",
        "if, else und match",
        "Schleifen",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_1.quellen.count() >= 5
    assert all(q.url.startswith("https://www.php.net/") for q in woche_1.quellen.all())


def test_woche_1_hat_quiz_aufgaben_und_fragenpool(woche_1: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und Aufgaben, der Test dient als Pool von 15 Fragen."""
    for kapitel in woche_1.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 1
    assert woche_1.test.fragen.count() == 15


def test_woche_1_projekttag_gehoert_zum_ersten_bauteil(woche_1: m.Lektion) -> None:
    """Der Projekttag zeigt auf das erste Bauteil des Jahresprojekts."""
    assert woche_1.projekttag.bauteil is not None
    assert woche_1.projekttag.bauteil.slug == "trainingswerte-bewerten"
