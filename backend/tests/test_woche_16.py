"""Tests für die mitgelieferten Inhalte von Woche 16 (Backlog G13).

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
def woche_16() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 16 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-16-phasenabschluss")


def test_woche_16_startmaske_und_kapitel(woche_16: m.Lektion) -> None:
    """Woche 16 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_16.abschnitte.all())

    assert woche_16.woche == 16
    assert all([woche_16.ziel, woche_16.sinn, woche_16.zeit])
    assert [k.titel for k in kapitel] == [
        "Die Datenbank im Rückblick",
        "Eingaben und Sicherheit im Rückblick",
        "Antworten, Fehler und Beschreibung im Rückblick",
        "Wenn die Teile zusammenspielen",
        "Projekt-Review Monat 3 und 4",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_16.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_16.quellen.all())


def test_woche_16_steht_in_der_richtigen_reihenfolge(woche_16: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 16 kommt nach Woche 15."""
    reihenfolge = [
        woche for woche in woche_16.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(16) > reihenfolge.index(15)


def test_woche_16_hat_quiz_aufgaben_und_fragenpool(woche_16: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_16.abschnitte.all():
        assert kapitel.quiz.fragen.count() == 3
        assert kapitel.aufgaben.count() == 3
    assert woche_16.test.fragen.count() == 15


def test_woche_16_projekttag_gehoert_zum_bauteil_datenbank(woche_16: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_16.projekttag.bauteil is not None
    assert woche_16.projekttag.bauteil.slug == "datenbank-import-openapi-tests"


def test_woche_16_richtige_antwort_ist_nicht_immer_vorn(woche_16: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_16)) + list(
        woche_16.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
