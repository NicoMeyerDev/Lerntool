"""Tests für die mitgelieferten Inhalte von Woche 4 (Backlog G10).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db


@pytest.fixture
def woche_4() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 4 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-4-laravel-routing-controller")


def test_woche_4_startmaske_und_kapitel(woche_4: m.Lektion) -> None:
    """Woche 4 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_4.abschnitte.all())

    assert woche_4.woche == 4
    assert all([woche_4.ziel, woche_4.sinn, woche_4.zeit])
    assert [k.titel for k in kapitel] == [
        "Projekt anlegen und Ordner",
        "Artisan",
        "Routing",
        "Controller",
        "Dein erster JSON-Endpunkt",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_4.quellen.count() >= 5
    assert all(q.url.startswith("https://laravel.com/docs/") for q in woche_4.quellen.all())


def test_woche_4_steht_in_der_richtigen_reihenfolge(woche_4: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 4 kommt nach Woche 1."""
    reihenfolge = [
        woche for woche in woche_4.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(4) > reihenfolge.index(1)


def test_woche_4_hat_quiz_aufgaben_und_fragenpool(woche_4: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_4.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_4.test.fragen.count() == 15


def test_woche_4_projekttag_gehoert_zum_bauteil_json_endpunkte(woche_4: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Erste Laravel-Endpunkte als JSON“."""
    assert woche_4.projekttag.bauteil is not None
    assert woche_4.projekttag.bauteil.slug == "erste-json-endpunkte"


def test_woche_4_richtige_antwort_ist_nicht_immer_vorn(woche_4: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_4)) + list(
        woche_4.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
