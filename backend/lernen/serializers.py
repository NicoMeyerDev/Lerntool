"""Serializer der Lern-API: wandeln Modelle in JSON um und prüfen Eingaben.

Wichtig: Quiz-Serializer geben **nie** preis, welche Antwort richtig ist. Das
erfährt der Nutzer erst in der Auswertung nach der Abgabe.
"""

from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from rest_framework import serializers

from lernen.aufgaben import oeffentliche_daten
from lernen.models import (
    Abschnitt,
    Antwort,
    Aufgabe,
    Fortschritt,
    Frage,
    HeimwegRunde,
    Lektion,
    Phase,
    Projektaufgabe,
    Projektbauteil,
    ProjektPunkt,
    Projekttag,
    Quelle,
    Quiz,
    Test,
    Thema,
)


class ThemaSerializer(serializers.ModelSerializer[Thema]):
    """Kurzform eines Themas für die Übersicht."""

    class Meta:
        """Felder der Kurzform."""

        model = Thema
        fields = ["id", "titel", "slug", "beschreibung", "reihenfolge"]


class LektionKurzSerializer(serializers.ModelSerializer[Lektion]):
    """Kurzform einer Lektion für die Gliederung einer Phase.

    Enthält den Stand des angemeldeten Nutzers: Zahl der Kapitel und der erledigten Kapitel.
    Ein Kapitel ist erledigt, wenn es gelesen und sein Quiz abgegeben ist (wie auf der Startseite).
    """

    kapitel_gesamt = serializers.SerializerMethodField()
    kapitel_erledigt = serializers.SerializerMethodField()

    def _erledigt(self) -> set[int]:
        """Liest die erledigten Kapitel des Nutzers aus dem Kontext.

        Der View legt die Menge einmal je Anfrage unter `erledigte_kapitel` ab.

        Returns:
            Die IDs der erledigten Kapitel. Fehlt der Eintrag, eine leere Menge.
        """
        erledigt: set[int] = self.context.get("erledigte_kapitel", set())
        return erledigt

    def get_kapitel_gesamt(self, lektion: Lektion) -> int:
        """Zählt die Kapitel der Woche.

        Args:
            lektion: Die Woche.

        Returns:
            Die Zahl ihrer Kapitel.
        """
        return len(lektion.abschnitte.all())

    def get_kapitel_erledigt(self, lektion: Lektion) -> int:
        """Zählt die erledigten Kapitel der Woche für den angemeldeten Nutzer.

        Args:
            lektion: Die Woche.

        Returns:
            Die Zahl der erledigten Kapitel.
        """
        erledigt = self._erledigt()
        return sum(1 for abschnitt in lektion.abschnitte.all() if abschnitt.pk in erledigt)

    class Meta:
        """Felder der Kurzform."""

        model = Lektion
        fields = [
            "kapitel_gesamt",
            "kapitel_erledigt",
            "id",
            "titel",
            "slug",
            "zusammenfassung",
            "woche",
            "ziel",
            "sinn",
            "zeit",
            "reihenfolge",
        ]


class ProjektaufgabeKurzSerializer(serializers.ModelSerializer[Projektaufgabe]):
    """Kurzform einer Projektaufgabe für die Gliederung einer Phase."""

    class Meta:
        """Felder der Kurzform."""

        model = Projektaufgabe
        fields = ["id", "titel", "reihenfolge"]


class PhaseSerializer(serializers.ModelSerializer[Phase]):
    """Phase mit ihren Lektionen und Projektaufgaben."""

    lektionen = LektionKurzSerializer(many=True, read_only=True)
    projektaufgaben = ProjektaufgabeKurzSerializer(many=True, read_only=True)

    class Meta:
        """Felder der Phase."""

        model = Phase
        fields = [
            "id",
            "titel",
            "slug",
            "beschreibung",
            "monate",
            "reihenfolge",
            "lektionen",
            "projektaufgaben",
        ]


class ThemaDetailSerializer(serializers.ModelSerializer[Thema]):
    """Thema mit vollständiger Gliederung (Phasen, Lektionen, Projektaufgaben)."""

    phasen = PhaseSerializer(many=True, read_only=True)

    class Meta:
        """Felder der Detailansicht."""

        model = Thema
        fields = ["id", "titel", "slug", "beschreibung", "reihenfolge", "phasen"]


class QuelleSerializer(serializers.ModelSerializer[Quelle]):
    """Quellenangabe mit Link."""

    class Meta:
        """Felder der Quelle."""

        model = Quelle
        fields = ["titel", "url"]


class AbschnittSerializer(serializers.ModelSerializer[Abschnitt]):
    """Abschnitt mit Lerntext und der ID seines Quiz (falls vorhanden)."""

    quiz_id = serializers.SerializerMethodField()

    class Meta:
        """Felder des Abschnitts."""

        model = Abschnitt
        fields = ["id", "titel", "inhalt", "schwierigkeit", "reihenfolge", "quiz_id"]

    def get_quiz_id(self, abschnitt: Abschnitt) -> int | None:
        """Liefert die ID des Quiz zum Abschnitt.

        Args:
            abschnitt: Der Abschnitt.

        Returns:
            Die Quiz-ID oder None, wenn der Abschnitt (noch) kein Quiz hat.
        """
        try:
            return abschnitt.quiz.id
        except ObjectDoesNotExist:
            return None


class ProjekttagSerializer(serializers.ModelSerializer[Projekttag]):
    """Projekttag einer Woche mit Bauteil und Erledigt-Stand des angemeldeten Nutzers."""

    bauteil = serializers.SlugRelatedField[Projektbauteil](slug_field="slug", read_only=True)
    erledigt = serializers.SerializerMethodField()

    class Meta:
        """Felder des Projekttags."""

        model = Projekttag
        fields = ["id", "titel", "beschreibung", "bauteil", "erledigt"]

    def get_erledigt(self, projekttag: Projekttag) -> bool:
        """Prüft, ob der angemeldete Nutzer den Projekttag erledigt hat.

        Args:
            projekttag: Der Projekttag.

        Returns:
            True, wenn erledigt; False, auch ohne Anfrage im Kontext.
        """
        anfrage = self.context.get("request")
        if anfrage is None or not anfrage.user.is_authenticated:
            return False
        return projekttag.erledigt.filter(nutzer=anfrage.user).exists()


class WochentexteSerializer(serializers.Serializer[dict[str, str]]):
    """Eingabe der Freitexte einer Woche."""

    lief_gut = serializers.CharField(allow_blank=True, max_length=2000, required=False, default="")
    lief_schlecht = serializers.CharField(
        allow_blank=True, max_length=2000, required=False, default=""
    )
    eigener_satz = serializers.CharField(
        allow_blank=True, max_length=2000, required=False, default=""
    )


class SchalterSerializer(serializers.Serializer[dict[str, bool]]):
    """Eingabe eines Wahr/Falsch-Schalters, z. B. „abgeschlossen“ oder „erledigt“."""

    abgeschlossen = serializers.BooleanField(required=False)
    erledigt = serializers.BooleanField(required=False)


class AufgabeSerializer(serializers.ModelSerializer[Aufgabe]):
    """Übungsaufgabe **ohne** Lösung (Puzzle-Teile und Optionen sind gemischt)."""

    daten = serializers.SerializerMethodField()

    class Meta:
        """Felder der Aufgabe."""

        model = Aufgabe
        fields = ["id", "typ", "anweisung", "daten", "reihenfolge"]

    def get_daten(self, aufgabe: Aufgabe) -> dict[str, Any]:
        """Liefert die Daten ohne Lösung.

        Args:
            aufgabe: Die Aufgabe.

        Returns:
            Die öffentlichen Daten der Aufgabe.
        """
        return oeffentliche_daten(aufgabe.pk, aufgabe.typ, aufgabe.daten)


class LektionDetailSerializer(serializers.ModelSerializer[Lektion]):
    """Lektion mit Abschnitten, Quellen und der ID ihres Tests (falls vorhanden)."""

    abschnitte = AbschnittSerializer(many=True, read_only=True)
    quellen = QuelleSerializer(many=True, read_only=True)
    projekttag = ProjekttagSerializer(read_only=True, allow_null=True)
    test_id = serializers.SerializerMethodField()

    class Meta:
        """Felder der Lektion."""

        model = Lektion
        fields = [
            "id",
            "phase",
            "titel",
            "slug",
            "zusammenfassung",
            "woche",
            "ziel",
            "sinn",
            "zeit",
            "reihenfolge",
            "abschnitte",
            "quellen",
            "projekttag",
            "test_id",
        ]

    def get_test_id(self, lektion: Lektion) -> int | None:
        """Liefert die ID des Tests zur Lektion.

        Args:
            lektion: Die Lektion.

        Returns:
            Die Test-ID oder None, wenn die Lektion (noch) keinen Test hat.
        """
        try:
            return lektion.test.id
        except ObjectDoesNotExist:
            return None


class AntwortOhneLoesungSerializer(serializers.ModelSerializer[Antwort]):
    """Antwortmöglichkeit **ohne** Angabe, ob sie richtig ist."""

    class Meta:
        """Felder ohne `ist_richtig`."""

        model = Antwort
        fields = ["id", "text", "reihenfolge"]


class FrageOhneLoesungSerializer(serializers.ModelSerializer[Frage]):
    """Frage mit Antwortmöglichkeiten, ohne Lösung und ohne Erklärung."""

    antworten = AntwortOhneLoesungSerializer(many=True, read_only=True)

    class Meta:
        """Felder ohne `erklaerung`."""

        model = Frage
        fields = ["id", "text", "reihenfolge", "antworten"]


class HeimwegRundeSerializer(serializers.ModelSerializer[HeimwegRunde]):
    """Runde des Heimweg-Quiz: Fragen **ohne** Lösung und Stand der Beantwortung."""

    fragen = serializers.SerializerMethodField()
    beantwortet = serializers.SerializerMethodField()

    class Meta:
        """Felder der Runde."""

        model = HeimwegRunde
        fields = [
            "id",
            "gestartet_am",
            "beendet_am",
            "serie",
            "beste_serie",
            "beantwortet",
            "fragen",
        ]

    def get_beantwortet(self, runde: HeimwegRunde) -> int:
        """Zählt die beantworteten Fragen der Runde.

        Args:
            runde: Die Runde.

        Returns:
            Anzahl der Fragen mit gespeicherter Antwort.
        """
        return sum(1 for e in runde.eintraege.all() if e.ist_richtig is not None)

    def get_fragen(self, runde: HeimwegRunde) -> list[dict[str, Any]]:
        """Liefert die Fragen in Rundenreihenfolge, beantwortete mit Kennzeichen.

        Args:
            runde: Die Runde.

        Returns:
            Je Frage `id`, `text`, `antworten` (ohne Lösung) und `beantwortet`.
        """
        eintraege = runde.eintraege.select_related("frage").prefetch_related("frage__antworten")
        ergebnis: list[dict[str, Any]] = []
        for eintrag in eintraege:
            daten = dict(FrageOhneLoesungSerializer(eintrag.frage).data)
            daten["beantwortet"] = eintrag.ist_richtig is not None
            ergebnis.append(daten)
        return ergebnis


class HeimwegAntwortSerializer(serializers.Serializer[dict[str, Any]]):
    """Ergebnis einer beantworteten Heimweg-Frage."""

    ist_richtig = serializers.BooleanField()
    richtige_antwort_id = serializers.IntegerField(allow_null=True)
    erklaerung = serializers.CharField(allow_blank=True)
    fach = serializers.IntegerField()
    faellig_am = serializers.DateField()
    serie = serializers.IntegerField()
    beste_serie = serializers.IntegerField()
    beantwortet = serializers.IntegerField()
    gesamt = serializers.IntegerField()
    beendet = serializers.BooleanField()
    richtige = serializers.IntegerField()


class QuizSerializer(serializers.ModelSerializer[Quiz]):
    """Quiz zum Beantworten: Fragen und Antworten ohne Lösung."""

    fragen = FrageOhneLoesungSerializer(many=True, read_only=True)

    class Meta:
        """Felder des Quiz."""

        model = Quiz
        fields = ["id", "abschnitt", "fragen"]


class TestSerializer(serializers.ModelSerializer[Test]):
    """Test zum Beantworten: Zeitlimit, Fragen und Antworten ohne Lösung."""

    __test__ = False  # Kein pytest-Testfall, trotz des Namens.

    fragen = FrageOhneLoesungSerializer(many=True, read_only=True)

    class Meta:
        """Felder des Tests."""

        model = Test
        fields = ["id", "lektion", "zeitlimit_minuten", "fragen"]


class AuswahlSerializer(serializers.Serializer[dict[str, int]]):
    """Eine beantwortete Frage: welche Antwort zu welcher Frage gewählt wurde."""

    frage = serializers.IntegerField(min_value=1)
    antwort = serializers.IntegerField(min_value=1)


class QuizAbgabeSerializer(serializers.Serializer[dict[str, Any]]):
    """Eingabe einer Quiz-Abgabe: Liste der gewählten Antworten (Fragen dürfen fehlen)."""

    antworten = AuswahlSerializer(many=True)

    def validate_antworten(self, antworten: list[dict[str, int]]) -> list[dict[str, int]]:
        """Stellt sicher, dass jede Frage höchstens einmal beantwortet wird.

        Args:
            antworten: Die geprüften Einzelantworten.

        Returns:
            Die unveränderten Antworten.

        Raises:
            serializers.ValidationError: Wenn eine Frage mehrfach vorkommt.
        """
        fragen = [eintrag["frage"] for eintrag in antworten]
        if len(fragen) != len(set(fragen)):
            raise serializers.ValidationError("Jede Frage darf nur einmal beantwortet werden.")
        return antworten


class ProjektPunktSerializer(serializers.ModelSerializer[ProjektPunkt]):
    """Ein Punkt der Projekt-Checkliste (ohne Angabe, ob der Nutzer ihn abgehakt hat)."""

    class Meta:
        """Felder des Punkts."""

        model = ProjektPunkt
        fields = ["id", "text", "reihenfolge"]


class ProjektPunktSetzenSerializer(serializers.Serializer[dict[str, bool]]):
    """Eingabe zum Abhaken oder Zurücknehmen eines Checklisten-Punkts."""

    erledigt = serializers.BooleanField()


class FortschrittSerializer(serializers.ModelSerializer[Fortschritt]):
    """Ein Fortschritts-Eintrag des angemeldeten Nutzers."""

    class Meta:
        """Felder des Fortschritts (Ziele als IDs)."""

        model = Fortschritt
        fields = [
            "id",
            "abschnitt",
            "quiz",
            "test",
            "projektaufgabe",
            "punkte",
            "max_punkte",
            "erledigt_am",
        ]
