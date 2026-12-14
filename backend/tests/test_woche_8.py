"""Tests für die mitgelieferten Inhalte von Woche 8 (Backlog G10).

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
    "https://api.laravel.com/docs/",
    "https://www.php.net/manual/",
    "https://developer.mozilla.org/",
    "https://getcomposer.org/doc/",
    "https://docs.djangoproject.com/",
    "https://docs.python.org/",
)


@pytest.fixture
def woche_8() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 8 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-8-phasenabschluss")


def test_woche_8_startmaske_und_kapitel(woche_8: m.Lektion) -> None:
    """Woche 8 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_8.abschnitte.all())

    assert woche_8.woche == 8
    assert all([woche_8.ziel, woche_8.sinn, woche_8.zeit])
    assert [k.titel for k in kapitel] == [
        "PHP im Rückblick",
        "Der Weg einer Anfrage im Rückblick",
        "Konfiguration und Geheimnisse im Rückblick",
        "Aufbau und Eingaben im Rückblick",
        "Projekt-Review und Aufräumen",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_8.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_8.quellen.all())


def test_woche_8_steht_in_der_richtigen_reihenfolge(woche_8: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 8 kommt nach Woche 7."""
    reihenfolge = [
        woche for woche in woche_8.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(8) > reihenfolge.index(7)


def test_woche_8_hat_quiz_aufgaben_und_fragenpool(woche_8: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_8.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_8.test.fragen.count() == 15


def test_woche_8_projekttag_gehoert_zum_bauteil_json_endpunkte(woche_8: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Erste Laravel-Endpunkte als JSON“."""
    assert woche_8.projekttag.bauteil is not None
    assert woche_8.projekttag.bauteil.slug == "erste-json-endpunkte"


def test_woche_8_richtige_antwort_ist_nicht_immer_vorn(woche_8: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_8)) + list(
        woche_8.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
