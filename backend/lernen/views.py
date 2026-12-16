"""API-Views der Lern-App. Nur Ein- und Ausgabe; die Logik liegt in `lernen.services`."""

from collections.abc import Mapping
from dataclasses import asdict
from datetime import date
from typing import Any

from django.conf import settings
from django.db.models import Prefetch, QuerySet
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.anmeldung import angemeldeter_nutzer
from lernen.aufgaben import UngueltigeAntwort, werte_aufgabe_aus
from lernen.auswertung import (
    erstelle_lernprotokoll,
    erstelle_wochenzusammenfassung,
    speichere_wochentexte,
)
from lernen.dashboard import erstelle_dashboard
from lernen.heimweg import (
    RUNDE_MAX,
    RUNDE_MIN,
    RUNDE_STANDARD,
    KeineFragen,
    beantworte,
    erstelle_statistik,
    starte_runde,
)
from lernen.jahresprojekt import (
    BauteilGesperrt,
    erstelle_stand,
    setze_abschluss,
    setze_projekttag_erledigt,
)
from lernen.models import (
    Abschnitt,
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
    Quiz,
    Test,
    Thema,
)
from lernen.nachholen import erstelle_nachholen
from lernen.rueckblick import (
    vorheriges_kapitel,
    waehle_fragen,
    werte_rueckblick_aus,
)
from lernen.serializers import (
    AufgabeSerializer,
    AuswahlSerializer,
    FortschrittSerializer,
    FrageOhneLoesungSerializer,
    HeimwegAntwortSerializer,
    HeimwegRundeSerializer,
    LektionDetailSerializer,
    ProjektPunktSerializer,
    ProjektPunktSetzenSerializer,
    QuizAbgabeSerializer,
    QuizSerializer,
    SchalterSerializer,
    TestSerializer,
    ThemaDetailSerializer,
    ThemaSerializer,
    WochentexteSerializer,
)
from lernen.services import (
    ProjektStand,
    TestZeitAbgelaufen,
    UngueltigeAbgabe,
    markiere_abschnitt_gelesen,
    projekt_stand,
    setze_projektpunkt,
    starte_test,
    werte_quiz_aus,
    werte_test_aus,
)
from lernen.start import erstelle_startstand
from lernen.wochenplan import MAX_JAHR, MIN_JAHR, erledigte_abschnitte, erstelle_wochenplan


class ThemaListeView(generics.ListAPIView[Thema]):
    """`GET /api/themen/`: alle Themen in fester Reihenfolge."""

    queryset = Thema.objects.filter(aktiv=True)
    serializer_class = ThemaSerializer


class ThemaDetailView(generics.RetrieveAPIView[Thema]):
    """`GET /api/themen/<slug>/`: ein Thema mit Phasen, Lektionen und Projektaufgaben."""

    serializer_class = ThemaDetailSerializer
    lookup_field = "slug"
    queryset = Thema.objects.filter(aktiv=True).prefetch_related(
        Prefetch(
            "phasen",
            queryset=Phase.objects.prefetch_related("lektionen__abschnitte", "projektaufgaben"),
        )
    )

    def get_serializer_context(self) -> Mapping[str, Any]:
        """Ergänzt den Kontext um die erledigten Kapitel des Nutzers (eine Abfrage je Anfrage).

        Returns:
            Der Kontext des Serializers mit `erledigte_kapitel`.
        """
        erledigt = erledigte_abschnitte(self.request.user)  # type: ignore[arg-type]
        return {**super().get_serializer_context(), "erledigte_kapitel": erledigt}


class LektionDetailView(generics.RetrieveAPIView[Lektion]):
    """`GET /api/lektionen/<id>/`: Lektion mit Abschnitten, Quellen, Quiz- und Test-ID."""

    serializer_class = LektionDetailSerializer
    queryset = Lektion.objects.select_related("test", "projekttag").prefetch_related(
        Prefetch("abschnitte", queryset=Abschnitt.objects.select_related("quiz")), "quellen"
    )


def _quizze_mit_fragen() -> QuerySet[Quiz]:
    """Quizze mit vorgeladenen Fragen und Antworten.

    Returns:
        Ein QuerySet, das Fragen und Antworten in wenigen Abfragen lädt.
    """
    return Quiz.objects.prefetch_related(
        Prefetch("fragen", queryset=Frage.objects.prefetch_related("antworten"))
    )


class QuizDetailView(generics.RetrieveAPIView[Quiz]):
    """`GET /api/quizze/<id>/`: Fragen und Antwortmöglichkeiten **ohne** Lösung."""

    serializer_class = QuizSerializer

    def get_queryset(self) -> QuerySet[Quiz]:
        """Liefert die Quizze mit vorgeladenen Fragen und Antworten."""
        return _quizze_mit_fragen()


class QuizAbgabeView(APIView):
    """`POST /api/quizze/<id>/abgabe/`: Antworten abgeben, Auswertung erhalten."""

    def post(self, request: Request, pk: int) -> Response:
        """Wertet die Abgabe aus und speichert den Bestwert als Fortschritt.

        Args:
            request: Anfrage mit `{"antworten": [{"frage": <id>, "antwort": <id>}, ...]}`.
            pk: ID des Quiz.

        Returns:
            200 mit Punkten, Bestwert und Auswertung je Frage; 400 bei ungültiger
            Abgabe; 404, wenn es das Quiz nicht gibt.
        """
        quiz = get_object_or_404(Quiz, pk=pk)
        eingabe = QuizAbgabeSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        auswahl = {
            eintrag["frage"]: eintrag["antwort"] for eintrag in eingabe.validated_data["antworten"]
        }
        try:
            ergebnis = werte_quiz_aus(quiz, angemeldeter_nutzer(request), auswahl)
        except UngueltigeAbgabe as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(asdict(ergebnis))


class AbschnittGelesenView(APIView):
    """`POST /api/abschnitte/<id>/gelesen/`: Abschnitt als gelesen markieren."""

    def post(self, request: Request, pk: int) -> Response:
        """Speichert, dass der angemeldete Nutzer den Abschnitt gelesen hat.

        Args:
            request: Die Anfrage (ohne Inhalt).
            pk: ID des Abschnitts.

        Returns:
            200 mit dem Fortschritts-Eintrag; 404, wenn es den Abschnitt nicht gibt.
        """
        abschnitt = get_object_or_404(Abschnitt, pk=pk)
        fortschritt = markiere_abschnitt_gelesen(abschnitt, angemeldeter_nutzer(request))
        return Response(FortschrittSerializer(fortschritt).data)


class AbschnittAufgabenView(generics.ListAPIView[Aufgabe]):
    """`GET /api/abschnitte/<id>/aufgaben/`: Übungsaufgaben des Kapitels **ohne** Lösung."""

    serializer_class = AufgabeSerializer
    pagination_class = None

    def get_queryset(self) -> QuerySet[Aufgabe]:
        """Liefert die Aufgaben des Kapitels, sofern sein Thema nicht pausiert ist."""
        return Aufgabe.objects.filter(
            abschnitt_id=self.kwargs["pk"], abschnitt__lektion__phase__thema__aktiv=True
        )


class AufgabePruefenView(APIView):
    """`POST /api/aufgaben/<id>/pruefen/`: Antwort auswerten, Lösung und Erklärung erhalten."""

    def post(self, request: Request, pk: int) -> Response:
        """Wertet die Antwort auf eine Aufgabe aus (ohne etwas zu speichern).

        Args:
            request: Anfrage mit `{"antwort": ...}`. Die Form der Antwort hängt vom Typ ab.
            pk: ID der Aufgabe.

        Returns:
            200 mit `ist_richtig`, `loesung` und `erklaerung`; 400, wenn die Antwort fehlt oder
            nicht zum Typ passt; 404, wenn es die Aufgabe nicht gibt.
        """
        aufgabe = get_object_or_404(Aufgabe, pk=pk, abschnitt__lektion__phase__thema__aktiv=True)
        if not isinstance(request.data, dict) or "antwort" not in request.data:
            return Response(
                {"detail": "Das Feld „antwort“ fehlt."}, status=status.HTTP_400_BAD_REQUEST
            )
        try:
            ergebnis = werte_aufgabe_aus(
                aufgabe.typ, aufgabe.daten, request.data["antwort"], aufgabe.erklaerung
            )
        except UngueltigeAntwort as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(asdict(ergebnis))


class AbschnittRueckblickView(APIView):
    """`/api/abschnitte/<id>/rueckblick/`: kurze Fragen zum vorigen Kapitel (nicht gespeichert)."""

    def get(self, request: Request, pk: int) -> Response:
        """Liefert eine Handvoll Fragen aus dem Quiz des vorigen Kapitels, ohne Lösung.

        Args:
            request: Die Anfrage.
            pk: ID des Kapitels, das der Lernende beginnt.

        Returns:
            200 mit dem vorigen Kapitel (oder `null`) und den Fragen (leer beim ersten Kapitel
            oder ohne Quiz); 404, wenn es das Kapitel nicht gibt oder sein Thema pausiert ist.
        """
        abschnitt = get_object_or_404(Abschnitt, pk=pk, lektion__phase__thema__aktiv=True)
        vorheriges = vorheriges_kapitel(abschnitt)
        return Response(
            {
                "vorheriges_kapitel": (
                    {"id": vorheriges.pk, "titel": vorheriges.titel} if vorheriges else None
                ),
                "fragen": FrageOhneLoesungSerializer(waehle_fragen(vorheriges), many=True).data,
            }
        )

    def post(self, request: Request, pk: int) -> Response:
        """Wertet die Antworten des Rückblicks aus. Es wird nichts gespeichert.

        Args:
            request: Anfrage mit `{"antworten": [{"frage": <id>, "antwort": <id>}, ...]}`.
            pk: ID des Kapitels, das der Lernende beginnt.

        Returns:
            200 mit Punkten und Auswertung je Frage; 400 bei ungültiger Abgabe; 404, wenn es das
            Kapitel nicht gibt oder sein Thema pausiert ist.
        """
        abschnitt = get_object_or_404(Abschnitt, pk=pk, lektion__phase__thema__aktiv=True)
        eingabe = QuizAbgabeSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        auswahl = {
            eintrag["frage"]: eintrag["antwort"] for eintrag in eingabe.validated_data["antworten"]
        }
        try:
            ergebnis = werte_rueckblick_aus(abschnitt, auswahl)
        except UngueltigeAbgabe as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(asdict(ergebnis))


class StartView(APIView):
    """`GET /api/start/`: Stand für die Startseite (aktuelle Woche, nächstes Kapitel, Rückstand)."""

    def get(self, request: Request) -> Response:
        """Berechnet den Startstand für heute.

        Args:
            request: Die Anfrage.

        Returns:
            200 mit Woche, nächstem und zuletzt erledigtem Kapitel und dem Rückstand.
        """
        stand = erstelle_startstand(
            angemeldeter_nutzer(request), timezone.localdate(), settings.LERNSTART
        )
        return Response(asdict(stand))


class NachholenView(APIView):
    """`GET /api/nachholen/`: Kapitel, die schon dran waren und noch nicht erledigt sind."""

    def get(self, request: Request) -> Response:
        """Berechnet die Nachhol-Liste für heute.

        Args:
            request: Die Anfrage.

        Returns:
            200 mit `anzahl` (alle) und `eintraege` (die ältesten, höchstens 20).
        """
        liste = erstelle_nachholen(
            angemeldeter_nutzer(request), timezone.localdate(), settings.LERNSTART
        )
        return Response(asdict(liste))


class HeimwegRundeStartView(APIView):
    """`POST /api/heimweg/runden/`: neue Runde mit fälligen und neuen Fragen starten."""

    def post(self, request: Request) -> Response:
        """Startet eine Runde.

        Args:
            request: Optional `{"anzahl": 15..20}` (Standard 15).

        Returns:
            201 mit der Runde und ihren Fragen ohne Lösung; 400 bei ungültiger Anzahl; 409, wenn
            gerade nichts fällig und nichts Neues freigeschaltet ist.
        """
        anzahl = (
            request.data.get("anzahl", RUNDE_STANDARD) if isinstance(request.data, dict) else None
        )
        if (
            not isinstance(anzahl, int)
            or isinstance(anzahl, bool)
            or not (RUNDE_MIN <= anzahl <= RUNDE_MAX)
        ):
            return Response(
                {"detail": f"„anzahl“ muss eine Zahl von {RUNDE_MIN} bis {RUNDE_MAX} sein."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            runde = starte_runde(angemeldeter_nutzer(request), timezone.localdate(), anzahl)
        except KeineFragen as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_409_CONFLICT)
        return Response(HeimwegRundeSerializer(runde).data, status=status.HTTP_201_CREATED)


class HeimwegRundeView(APIView):
    """`GET /api/heimweg/runden/<id>/`: Stand einer Runde (eigene Runden)."""

    def get(self, request: Request, pk: int) -> Response:
        """Liefert die Runde mit Fragen ohne Lösung und dem Stand der Beantwortung.

        Args:
            request: Die Anfrage.
            pk: ID der Runde.

        Returns:
            200 mit der Runde; 404, wenn es sie nicht gibt oder sie einem anderen Nutzer gehört.
        """
        runde = get_object_or_404(HeimwegRunde, pk=pk, nutzer=angemeldeter_nutzer(request))
        return Response(HeimwegRundeSerializer(runde).data)


class HeimwegAntwortView(APIView):
    """`POST /api/heimweg/runden/<id>/antwort/`: eine Frage der Runde beantworten."""

    def post(self, request: Request, pk: int) -> Response:
        """Wertet die Antwort aus und verschiebt die Karte im Karteikasten.

        Args:
            request: Anfrage mit `{"frage": <id>, "antwort": <id>}`.
            pk: ID der Runde.

        Returns:
            200 mit Ergebnis, Lösung, Fach, Serie und Rundenstand; 400 bei ungültiger Abgabe;
            404, wenn es die Runde nicht gibt oder sie einem anderen Nutzer gehört.
        """
        runde = get_object_or_404(HeimwegRunde, pk=pk, nutzer=angemeldeter_nutzer(request))
        eingabe = AuswahlSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        try:
            ergebnis = beantworte(
                runde,
                eingabe.validated_data["frage"],
                eingabe.validated_data["antwort"],
                timezone.localdate(),
            )
        except UngueltigeAbgabe as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(HeimwegAntwortSerializer(asdict(ergebnis)).data)


class HeimwegStatistikView(APIView):
    """`GET /api/heimweg/statistik/`: Trefferquote und Karteikasten je Thema."""

    def get(self, request: Request) -> Response:
        """Berechnet die Statistik des angemeldeten Nutzers für heute.

        Args:
            request: Die Anfrage.

        Returns:
            200 mit fälligen Karten, beendeten Runden, bester Serie und Statistik je Thema.
        """
        return Response(
            asdict(erstelle_statistik(angemeldeter_nutzer(request), timezone.localdate()))
        )


class JahresprojektView(APIView):
    """`GET /api/jahresprojekt/`: Gesamtsteckbrief und alle Bauteile mit Stand des Nutzers."""

    def get(self, request: Request) -> Response:
        """Liefert alle Bauteile lesbar; `bearbeitbar` zeigt die Freischaltung.

        Args:
            request: Die Anfrage.

        Returns:
            200 mit Steckbrief und Bauteilen; 404, wenn noch kein Jahresprojekt importiert ist.
        """
        stand = erstelle_stand(angemeldeter_nutzer(request))
        if stand is None:
            return Response(
                {"detail": "Es ist noch kein Jahresprojekt vorhanden."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(asdict(stand))


class BauteilAbschlussView(APIView):
    """`PUT /api/jahresprojekt/bauteile/<id>/abschluss/`: Bauteil abschließen oder öffnen."""

    def put(self, request: Request, pk: int) -> Response:
        """Setzt den Abschluss-Zustand eines Bauteils.

        Args:
            request: Anfrage mit `{"abgeschlossen": true|false}`.
            pk: ID des Bauteils.

        Returns:
            200 mit dem Gesamtstand; 400 bei fehlendem Feld; 404 bei unbekanntem Bauteil; 409,
            wenn das Bauteil noch gesperrt ist oder ein späteres schon abgeschlossen ist.
        """
        bauteil = get_object_or_404(Projektbauteil, pk=pk)
        eingabe = SchalterSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        if "abgeschlossen" not in eingabe.validated_data:
            return Response(
                {"detail": "Das Feld „abgeschlossen“ fehlt."}, status=status.HTTP_400_BAD_REQUEST
            )
        nutzer = angemeldeter_nutzer(request)
        try:
            setze_abschluss(nutzer, bauteil, eingabe.validated_data["abgeschlossen"])
        except BauteilGesperrt as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_409_CONFLICT)
        return Response(asdict(erstelle_stand(nutzer)))  # type: ignore[arg-type]


class ProjekttagErledigtView(APIView):
    """`PUT /api/projekttage/<id>/erledigt/`: Projekttag als erledigt markieren."""

    def put(self, request: Request, pk: int) -> Response:
        """Setzt den Erledigt-Zustand eines Projekttags.

        Args:
            request: Anfrage mit `{"erledigt": true|false}`.
            pk: ID des Projekttags.

        Returns:
            200 mit dem neuen Zustand; 400 bei fehlendem Feld; 404 bei unbekanntem Projekttag;
            409, wenn sein Bauteil noch nicht freigeschaltet ist.
        """
        projekttag = get_object_or_404(
            Projekttag.objects.select_related("bauteil"),
            pk=pk,
            lektion__phase__thema__aktiv=True,
        )
        eingabe = SchalterSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        if "erledigt" not in eingabe.validated_data:
            return Response(
                {"detail": "Das Feld „erledigt“ fehlt."}, status=status.HTTP_400_BAD_REQUEST
            )
        erledigt = eingabe.validated_data["erledigt"]
        try:
            setze_projekttag_erledigt(angemeldeter_nutzer(request), projekttag, erledigt)
        except BauteilGesperrt as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_409_CONFLICT)
        return Response({"erledigt": erledigt})


class FortschrittListeView(generics.ListAPIView[Fortschritt]):
    """`GET /api/fortschritt/`: alle Fortschritts-Einträge des angemeldeten Nutzers."""

    serializer_class = FortschrittSerializer

    def get_queryset(self) -> QuerySet[Fortschritt]:
        """Liefert nur die Einträge des angemeldeten Nutzers."""
        return Fortschritt.objects.filter(nutzer=angemeldeter_nutzer(self.request))


class DashboardView(APIView):
    """`GET /api/dashboard/`: Statistiken, Abzeichen und Meilensteine."""

    def get(self, request: Request) -> Response:
        """Berechnet das Dashboard des angemeldeten Nutzers.

        Args:
            request: Die Anfrage.

        Returns:
            200 mit Statistik, Themenfortschritt, Abzeichen und Meilensteinen.
        """
        return Response(asdict(erstelle_dashboard(angemeldeter_nutzer(request))))


class WochenplanView(APIView):
    """`GET /api/wochenplan/?datum=JJJJ-MM-TT`: Plan und Auswertung einer Lernwoche."""

    def get(self, request: Request) -> Response:
        """Liefert die Woche, in der `datum` liegt (ohne Angabe: die aktuelle Woche).

        Args:
            request: Die Anfrage mit optionalem Parameter `datum`.

        Returns:
            200 mit dem Wochenplan, 400 bei ungültigem Datum.
        """
        heute = timezone.localdate()
        text = request.query_params.get("datum")
        tag = heute
        if text is not None:
            try:
                gewuenscht: date | None = date.fromisoformat(text)
            except ValueError:
                gewuenscht = None
            if gewuenscht is None or not MIN_JAHR <= gewuenscht.year <= MAX_JAHR:
                return Response(
                    {"datum": f"Ungültiges Datum, erwartet JJJJ-MM-TT ({MIN_JAHR}–{MAX_JAHR})."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            tag = gewuenscht
        plan = erstelle_wochenplan(angemeldeter_nutzer(request), tag, heute, settings.LERNSTART)
        return Response(asdict(plan))


def _lese_datum(request: Request) -> date | Response:
    """Liest den Parameter `datum` (Standard: heute) oder liefert eine 400-Antwort.

    Args:
        request: Die Anfrage.

    Returns:
        Das Datum oder die Fehlerantwort.
    """
    text = request.query_params.get("datum")
    if text is None:
        return timezone.localdate()
    try:
        tag = date.fromisoformat(text)
    except ValueError:
        tag = None
    if tag is None or not MIN_JAHR <= tag.year <= MAX_JAHR:
        return Response(
            {"datum": f"Ungültiges Datum, erwartet JJJJ-MM-TT ({MIN_JAHR}–{MAX_JAHR})."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return tag


class WochenzusammenfassungView(APIView):
    """`/api/auswertung/woche/?datum=`: Zahlen und eigene Texte einer Woche."""

    def get(self, request: Request) -> Response:
        """Liefert die Zusammenfassung der Woche, in der `datum` liegt (Standard: heute).

        Args:
            request: Die Anfrage.

        Returns:
            200 mit Zahlen und Texten; 400 bei ungültigem Datum.
        """
        tag = _lese_datum(request)
        if isinstance(tag, Response):
            return tag
        zusammenfassung = erstelle_wochenzusammenfassung(
            angemeldeter_nutzer(request), tag, timezone.localdate(), settings.LERNSTART
        )
        return Response(asdict(zusammenfassung))

    def put(self, request: Request) -> Response:
        """Speichert die Texte der Woche (`lief_gut`, `lief_schlecht`, `eigener_satz`).

        Args:
            request: Die Anfrage mit Texten (je höchstens 2000 Zeichen).

        Returns:
            200 mit der aktualisierten Zusammenfassung; 400 bei Fehlern.
        """
        tag = _lese_datum(request)
        if isinstance(tag, Response):
            return tag
        eingabe = WochentexteSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        nutzer = angemeldeter_nutzer(request)
        speichere_wochentexte(nutzer, tag, **eingabe.validated_data)
        zusammenfassung = erstelle_wochenzusammenfassung(
            nutzer, tag, timezone.localdate(), settings.LERNSTART
        )
        return Response(asdict(zusammenfassung))


class LernprotokollView(APIView):
    """`GET /api/auswertung/protokoll/?monat=JJJJ-MM`: Datenbasis des Monats-Lernprotokolls."""

    def get(self, request: Request) -> Response:
        """Liefert bearbeitete Kapitel, erreichte Ziele und Verbesserungsbedarf des Monats.

        Args:
            request: Die Anfrage mit `monat` (Standard: laufender Monat).

        Returns:
            200 mit dem Protokoll; 400 bei ungültigem Monat.
        """
        heute = timezone.localdate()
        text = request.query_params.get("monat", f"{heute.year:04d}-{heute.month:02d}")
        try:
            jahr_text, monat_text = text.split("-")
            jahr, monat = int(jahr_text), int(monat_text)
            gueltig = MIN_JAHR <= jahr <= MAX_JAHR and 1 <= monat <= 12
        except ValueError:
            gueltig = False
        if not gueltig:
            return Response(
                {"monat": "Ungültiger Monat, erwartet JJJJ-MM."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        protokoll = erstelle_lernprotokoll(
            angemeldeter_nutzer(request), jahr, monat, heute, settings.LERNSTART
        )
        return Response(asdict(protokoll))


class TestDetailView(generics.RetrieveAPIView[Test]):
    """`GET /api/tests/<id>/`: Fragen und Antwortmöglichkeiten **ohne** Lösung."""

    __test__ = False  # Kein pytest-Testfall, trotz des Namens.

    serializer_class = TestSerializer

    def get_queryset(self) -> QuerySet[Test]:
        """Liefert die Tests mit vorgeladenen Fragen und Antworten."""
        return Test.objects.prefetch_related(
            Prefetch("fragen", queryset=Frage.objects.prefetch_related("antworten"))
        )


class TestStartView(APIView):
    """`POST /api/tests/<id>/start/`: Testversuch starten oder fortsetzen."""

    __test__ = False  # Kein pytest-Testfall, trotz des Namens.

    def post(self, request: Request, pk: int) -> Response:
        """Startet den Zeitlimit-Zähler auf dem Server.

        Args:
            request: Die Anfrage (ohne Inhalt).
            pk: ID des Tests.

        Returns:
            200 mit Versuchs-ID, Start, Ende und Restzeit in Sekunden; 404, wenn es
            den Test nicht gibt.
        """
        test = get_object_or_404(Test, pk=pk)
        return Response(asdict(starte_test(test, angemeldeter_nutzer(request))))


class TestAbgabeView(APIView):
    """`POST /api/tests/<id>/abgabe/`: Antworten des laufenden Versuchs abgeben."""

    __test__ = False  # Kein pytest-Testfall, trotz des Namens.

    def post(self, request: Request, pk: int) -> Response:
        """Wertet die Abgabe aus, wenn das Zeitlimit eingehalten wurde.

        Args:
            request: Anfrage mit `{"antworten": [{"frage": <id>, "antwort": <id>}, ...]}`.
            pk: ID des Tests.

        Returns:
            200 mit Punkten, Bestwert und Auswertung je Frage; 400 bei ungültiger
            Abgabe; 409, wenn kein Versuch läuft oder die Zeit abgelaufen ist; 404,
            wenn es den Test nicht gibt.
        """
        test = get_object_or_404(Test, pk=pk)
        eingabe = QuizAbgabeSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        auswahl = {
            eintrag["frage"]: eintrag["antwort"] for eintrag in eingabe.validated_data["antworten"]
        }
        try:
            ergebnis = werte_test_aus(test, angemeldeter_nutzer(request), auswahl)
        except TestZeitAbgelaufen as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_409_CONFLICT)
        except UngueltigeAbgabe as fehler:
            return Response({"detail": str(fehler)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(asdict(ergebnis))


def _projekt_antwort(projekt: Projektaufgabe, stand: ProjektStand) -> dict[str, Any]:
    """Baut die Antwort für eine Projektaufgabe samt Stand des Nutzers.

    Args:
        projekt: Die Projektaufgabe.
        stand: Der Stand des angemeldeten Nutzers.

    Returns:
        Aufgabe, Checkliste mit Haken und Auswertung (erledigt, gesamt, abgeschlossen).
    """
    punkte = [
        {**punkt, "erledigt": punkt["id"] in stand.erledigt_ids}
        for punkt in ProjektPunktSerializer(projekt.punkte.all(), many=True).data
    ]
    return {
        "id": projekt.id,
        "phase": projekt.phase_id,
        "titel": projekt.titel,
        "beschreibung": projekt.beschreibung,
        "punkte": punkte,
        "erledigt": stand.erledigt,
        "gesamt": stand.gesamt,
        "abgeschlossen": stand.abgeschlossen,
    }


class ProjektDetailView(APIView):
    """`GET /api/projekte/<id>/`: Projektaufgabe mit Checkliste und Stand."""

    def get(self, request: Request, pk: int) -> Response:
        """Liefert Aufgabe, Checkliste und den Stand des angemeldeten Nutzers.

        Args:
            request: Die Anfrage.
            pk: ID der Projektaufgabe.

        Returns:
            200 mit der Projektaufgabe; 404, wenn es sie nicht gibt.
        """
        projekt = get_object_or_404(Projektaufgabe, pk=pk)
        stand = projekt_stand(projekt, angemeldeter_nutzer(request))
        return Response(_projekt_antwort(projekt, stand))


class ProjektPunktView(APIView):
    """`PUT /api/projekte/<id>/punkte/<punkt_id>/`: Checklisten-Punkt abhaken."""

    def put(self, request: Request, pk: int, punkt_id: int) -> Response:
        """Hakt den Punkt ab oder nimmt den Haken zurück.

        Args:
            request: Anfrage mit `{"erledigt": true|false}`.
            pk: ID der Projektaufgabe.
            punkt_id: ID des Checklisten-Punkts.

        Returns:
            200 mit der aktualisierten Projektaufgabe; 400 bei ungültiger Eingabe;
            404, wenn es Projekt oder Punkt (in diesem Projekt) nicht gibt.
        """
        punkt = get_object_or_404(
            ProjektPunkt.objects.select_related("projektaufgabe"), pk=punkt_id, projektaufgabe_id=pk
        )
        eingabe = ProjektPunktSetzenSerializer(data=request.data)
        eingabe.is_valid(raise_exception=True)
        stand = setze_projektpunkt(
            punkt, angemeldeter_nutzer(request), eingabe.validated_data["erledigt"]
        )
        return Response(_projekt_antwort(punkt.projektaufgabe, stand))
