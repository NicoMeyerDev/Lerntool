"""Tests für die mitgelieferten Inhalte von Woche 3 (Backlog G10).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db


@pytest.fixture
def woche_3() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 3 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-3-klassen-enums-composer-tests")


def test_woche_3_startmaske_und_kapitel(woche_3: m.Lektion) -> None:
    """Woche 3 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_3.abschnitte.all())

    assert woche_3.woche == 3
    assert all([woche_3.ziel, woche_3.sinn, woche_3.zeit])
    assert [k.titel for k in kapitel] == [
        "Klassen und Objekte",
        "Interfaces",
        "Enums",
        "Namespaces und Composer",
        "Erste Tests",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_3.quellen.count() >= 5
    erlaubt = (
        "https://www.php.net/",
        "https://getcomposer.org/",
        "https://docs.phpunit.de/",
        "https://laravel.com/docs/",
    )
    assert all(q.url.startswith(erlaubt) for q in woche_3.quellen.all())


def test_woche_3_steht_in_der_richtigen_reihenfolge(woche_3: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 3 kommt nach Woche 1."""
    reihenfolge = [
        woche for woche in woche_3.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(3) > reihenfolge.index(1)


def test_woche_3_hat_quiz_aufgaben_und_fragenpool(woche_3: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_3.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_3.test.fragen.count() == 15


def test_woche_3_projekttag_gehoert_zum_bauteil_datei_einlesen(woche_3: m.Lektion) -> None:
    """Der Projekttag setzt das Bauteil „Datei einlesen, Kennzahlen“ fort."""
    assert woche_3.projekttag.bauteil is not None
    assert woche_3.projekttag.bauteil.slug == "datei-einlesen-kennzahlen"
