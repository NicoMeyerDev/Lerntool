"""Prüft, dass die richtige Antwort in den mitgelieferten Inhalten nicht erratbar vorn steht.

Das Backend und das Frontend mischen die Antworten nicht. Stünde die richtige Antwort in einer
Lektion fast immer an erster Stelle, könnte man sich durchraten (Issue #79).
"""

from collections import Counter
from pathlib import Path

import pytest
from django.conf import settings

from lernen import models as m
from lernen.inhalte_import import importiere_inhalte

pytestmark = pytest.mark.django_db

# Ab dieser Zahl von Fragen je Lektion wird die Verteilung geprüft.
MINDEST_FRAGEN = 10
# Höchstanteil der Fragen, bei denen die richtige Antwort an erster Stelle steht.
HOECHSTANTEIL_VORN = 0.6


def test_richtige_antwort_steht_nicht_fast_immer_vorn() -> None:
    """In keiner Lektion steht die richtige Antwort bei über 60 % der Fragen an erster Stelle."""
    importiere_inhalte(Path(settings.BASE_DIR) / "inhalte")

    zu_auffaellig: list[str] = []
    for lektion in m.Lektion.objects.all():
        fragen = list(m.Frage.objects.filter(quiz__abschnitt__lektion=lektion))
        fragen += list(m.Frage.objects.filter(test__lektion=lektion))
        stellen = Counter(
            next(i for i, antwort in enumerate(frage.antworten.all()) if antwort.ist_richtig)
            for frage in fragen
        )
        gesamt = sum(stellen.values())
        if gesamt >= MINDEST_FRAGEN and stellen[0] / gesamt > HOECHSTANTEIL_VORN:
            zu_auffaellig.append(f"{lektion.slug}: {stellen[0]} von {gesamt} an erster Stelle")

    assert zu_auffaellig == []
