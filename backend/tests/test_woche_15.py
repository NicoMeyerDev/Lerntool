"""Tests für die mitgelieferten Inhalte von Woche 15 (Backlog G10).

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
    "https://eur-lex.europa.eu/",
    "https://owasp.org/",
    "https://cheatsheetseries.owasp.org/",
    "https://docs.djangoproject.com/",
    "https://docs.python.org/",
    "https://www8.garmin.com/xmlschemas/",
    "https://www.w3.org/TR/",
    "https://react.dev/",
    "https://spec.openapis.org/",
    "https://learn.openapis.org/",
    "https://api-security.owasp.org/",
    "https://yaml.org/",
    "https://community.owasp.org/",
    "https://www.django-rest-framework.org/",
)


@pytest.fixture
def woche_15() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 15 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-15-openapi")


def test_woche_15_startmaske_und_kapitel(woche_15: m.Lektion) -> None:
    """Woche 15 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_15.abschnitte.all())

    assert woche_15.woche == 15
    assert all([woche_15.ziel, woche_15.sinn, woche_15.zeit])
    assert [k.titel for k in kapitel] == [
        "Warum eine API beschrieben wird",
        "Das Grundgerüst einer OpenAPI-Datei",
        "Pfade, Parameter und Antworten",
        "Bausteine wiederverwenden und Anmeldung beschreiben",
        "Vergessene Endpunkte finden",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_15.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_15.quellen.all())


def test_woche_15_steht_in_der_richtigen_reihenfolge(woche_15: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 15 kommt nach Woche 14."""
    reihenfolge = [
        woche for woche in woche_15.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(15) > reihenfolge.index(14)


def test_woche_15_hat_quiz_aufgaben_und_fragenpool(woche_15: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_15.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_15.test.fragen.count() == 15


def test_woche_15_projekttag_gehoert_zum_bauteil_datenbank(woche_15: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_15.projekttag.bauteil is not None
    assert woche_15.projekttag.bauteil.slug == "datenbank-import-openapi-tests"


def test_woche_15_richtige_antwort_ist_nicht_immer_vorn(woche_15: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_15)) + list(
        woche_15.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
