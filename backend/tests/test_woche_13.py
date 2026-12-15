"""Tests für die mitgelieferten Inhalte von Woche 13 (Backlog G10).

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
)


@pytest.fixture
def woche_13() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 13 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-13-validierung-xml")


def test_woche_13_startmaske_und_kapitel(woche_13: m.Lektion) -> None:
    """Woche 13 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_13.abschnitte.all())

    assert woche_13.woche == 13
    assert all([woche_13.ziel, woche_13.sinn, woche_13.zeit])
    assert [k.titel for k in kapitel] == [
        "Warum Eingaben geprüft werden müssen",
        "Eingaben mit validate() prüfen",
        "Datei-Uploads sicher annehmen",
        "XML mit SimpleXML einlesen",
        "XML-Angriffe und gefährliche Uploads",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_13.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_13.quellen.all())


def test_woche_13_steht_in_der_richtigen_reihenfolge(woche_13: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 13 kommt nach Woche 12."""
    reihenfolge = [
        woche for woche in woche_13.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(13) > reihenfolge.index(12)


def test_woche_13_hat_quiz_aufgaben_und_fragenpool(woche_13: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_13.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_13.test.fragen.count() == 15


def test_woche_13_projekttag_gehoert_zum_bauteil_datenbank(woche_13: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_13.projekttag.bauteil is not None
    assert woche_13.projekttag.bauteil.slug == "datenbank-import-openapi-tests"


def test_woche_13_richtige_antwort_ist_nicht_immer_vorn(woche_13: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_13)) + list(
        woche_13.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
