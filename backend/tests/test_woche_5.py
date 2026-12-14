"""Tests für die mitgelieferten Inhalte von Woche 5 (Backlog G10).

Modelle werden als Modul `m` importiert, damit pytest das Modell `Test` nicht sammelt.
"""

from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db

QUELLEN_PRAEFIXE = (
    "https://laravel.com/docs/",
    "https://www.php.net/manual/",
    "https://developer.mozilla.org/",
    "https://docs.djangoproject.com/",
)


@pytest.fixture
def woche_5() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 5 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-5-middleware-konfiguration")


def test_woche_5_startmaske_und_kapitel(woche_5: m.Lektion) -> None:
    """Woche 5 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_5.abschnitte.all())

    assert woche_5.woche == 5
    assert all([woche_5.ziel, woche_5.sinn, woche_5.zeit])
    assert [k.titel for k in kapitel] == [
        "Der Weg einer Anfrage",
        "Eine Middleware schreiben",
        "Middleware anwenden",
        "Konfiguration und .env",
        "Den Endpunkt mit einem API-Schlüssel schützen",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_5.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_5.quellen.all())


def test_woche_5_steht_in_der_richtigen_reihenfolge(woche_5: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 5 kommt nach Woche 4."""
    reihenfolge = [
        woche for woche in woche_5.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(5) > reihenfolge.index(4)


def test_woche_5_hat_quiz_aufgaben_und_fragenpool(woche_5: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_5.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_5.test.fragen.count() == 15


def test_woche_5_projekttag_gehoert_zum_bauteil_json_endpunkte(woche_5: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Erste Laravel-Endpunkte als JSON“."""
    assert woche_5.projekttag.bauteil is not None
    assert woche_5.projekttag.bauteil.slug == "erste-json-endpunkte"


def test_woche_5_richtige_antwort_ist_nicht_immer_vorn(woche_5: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_5)) + list(
        woche_5.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
