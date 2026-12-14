"""Tests für die mitgelieferten Inhalte von Woche 12 (Backlog G10).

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
)


@pytest.fixture
def woche_12() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 12 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-12-transaktionen")


def test_woche_12_startmaske_und_kapitel(woche_12: m.Lektion) -> None:
    """Woche 12 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_12.abschnitte.all())

    assert woche_12.woche == 12
    assert all([woche_12.ziel, woche_12.sinn, woche_12.zeit])
    assert [k.titel for k in kapitel] == [
        "Warum ein Import ganz oder gar nicht gelten soll",
        "Eine Transaktion mit DB::transaction",
        "Einen Abbruch auslösen und abfangen",
        "Von Hand steuern und bei Deadlocks wiederholen",
        "Den ganzen Import ausfallsicher bauen",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_12.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_12.quellen.all())


def test_woche_12_steht_in_der_richtigen_reihenfolge(woche_12: m.Lektion) -> None:
    """Die Wochen der Phase sind aufsteigend sortiert, Woche 12 kommt nach Woche 11."""
    reihenfolge = [
        woche for woche in woche_12.phase.lektionen.values_list("woche", flat=True) if woche
    ]

    assert reihenfolge == sorted(reihenfolge)
    assert reihenfolge.index(12) > reihenfolge.index(11)


def test_woche_12_hat_quiz_aufgaben_und_fragenpool(woche_12: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_12.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_12.test.fragen.count() == 15


def test_woche_12_projekttag_gehoert_zum_bauteil_datenbank(woche_12: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_12.projekttag.bauteil is not None
    assert woche_12.projekttag.bauteil.slug == "datenbank-import-openapi-tests"


def test_woche_12_richtige_antwort_ist_nicht_immer_vorn(woche_12: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_12)) + list(
        woche_12.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
