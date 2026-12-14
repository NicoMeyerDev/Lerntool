"""Tests für die mitgelieferten Inhalte von Woche 9 (Backlog G10).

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
    "https://docs.djangoproject.com/",
    "https://docs.python.org/",
)


@pytest.fixture
def woche_9() -> m.Lektion:
    """Importiert alle mitgelieferten Inhalte und gibt Woche 9 zurück."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")
    return m.Lektion.objects.get(slug="woche-9-migrationen-modelle")


def test_woche_9_startmaske_und_kapitel(woche_9: m.Lektion) -> None:
    """Woche 9 hat Startmaske, fünf Kapitel mit steigender Schwierigkeit und Quellen."""
    kapitel = list(woche_9.abschnitte.all())

    assert woche_9.woche == 9
    assert all([woche_9.ziel, woche_9.sinn, woche_9.zeit])
    assert [k.titel for k in kapitel] == [
        "Was eine Migration ist",
        "Tabellen und Spalten beschreiben",
        "Modelle, eine Klasse pro Tabelle",
        "Migrationen sicher ausführen",
        "Datensparsamkeit, was nicht in die Tabelle gehört",
    ]
    stufen = [k.schwierigkeit for k in kapitel]
    assert stufen == sorted(stufen)
    assert woche_9.quellen.count() >= 5
    assert all(q.url.startswith(QUELLEN_PRAEFIXE) for q in woche_9.quellen.all())


def test_woche_9_steht_in_der_richtigen_reihenfolge(woche_9: m.Lektion) -> None:
    """Woche 9 beginnt Stufe 2 und liegt in einer Phase nach der Stufe 1."""
    stufe_1 = m.Lektion.objects.get(phase__thema=woche_9.phase.thema, woche=8).phase

    assert woche_9.phase.reihenfolge > stufe_1.reihenfolge
    assert woche_9.phase.monate == "3–4"


def test_woche_9_hat_quiz_aufgaben_und_fragenpool(woche_9: m.Lektion) -> None:
    """Jedes Kapitel hat ein Quiz und mindestens zwei Aufgaben, der Test hat 15 Fragen."""
    for kapitel in woche_9.abschnitte.all():
        assert kapitel.quiz.fragen.count() >= 3
        assert kapitel.aufgaben.count() >= 2
    assert woche_9.test.fragen.count() == 15


def test_woche_9_projekttag_gehoert_zum_bauteil_datenbank(woche_9: m.Lektion) -> None:
    """Der Projekttag gehört zum Bauteil „Datenbank, TCX-Import, OpenAPI und erste Tests“."""
    assert woche_9.projekttag.bauteil is not None
    assert woche_9.projekttag.bauteil.slug == "datenbank-import-openapi-tests"


def test_woche_9_richtige_antwort_ist_nicht_immer_vorn(woche_9: m.Lektion) -> None:
    """Die richtige Antwort steht in Quiz und Test nicht immer an derselben Stelle.

    Das Backend mischt diese Antworten nicht. Stünde die richtige immer vorn, wäre sie erratbar.
    """
    fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=woche_9)) + list(
        woche_9.test.fragen.all()
    )
    stellen = [next(i for i, a in enumerate(f.antworten.all()) if a.ist_richtig) for f in fragen]

    assert len(stellen) == 30
    assert set(stellen) == {0, 1, 2}
    assert stellen.count(0) <= 12
