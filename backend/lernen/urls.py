"""URLs der Lern-API unterhalb von `/api/`."""

from django.urls import path

from lernen import views

urlpatterns = [
    path("themen/", views.ThemaListeView.as_view(), name="themen"),
    path("themen/<slug:slug>/", views.ThemaDetailView.as_view(), name="thema"),
    path("lektionen/<int:pk>/", views.LektionDetailView.as_view(), name="lektion"),
    path("quizze/<int:pk>/", views.QuizDetailView.as_view(), name="quiz"),
    path("quizze/<int:pk>/abgabe/", views.QuizAbgabeView.as_view(), name="quiz-abgabe"),
    path("tests/<int:pk>/", views.TestDetailView.as_view(), name="test"),
    path("tests/<int:pk>/start/", views.TestStartView.as_view(), name="test-start"),
    path("tests/<int:pk>/abgabe/", views.TestAbgabeView.as_view(), name="test-abgabe"),
    path("projekte/<int:pk>/", views.ProjektDetailView.as_view(), name="projekt"),
    path(
        "projekte/<int:pk>/punkte/<int:punkt_id>/",
        views.ProjektPunktView.as_view(),
        name="projekt-punkt",
    ),
    path(
        "abschnitte/<int:pk>/gelesen/",
        views.AbschnittGelesenView.as_view(),
        name="abschnitt-gelesen",
    ),
    path(
        "abschnitte/<int:pk>/aufgaben/",
        views.AbschnittAufgabenView.as_view(),
        name="abschnitt-aufgaben",
    ),
    path("aufgaben/<int:pk>/pruefen/", views.AufgabePruefenView.as_view(), name="aufgabe-pruefen"),
    path(
        "abschnitte/<int:pk>/rueckblick/",
        views.AbschnittRueckblickView.as_view(),
        name="abschnitt-rueckblick",
    ),
    path("start/", views.StartView.as_view(), name="start"),
    path("nachholen/", views.NachholenView.as_view(), name="nachholen"),
    path("heimweg/runden/", views.HeimwegRundeStartView.as_view(), name="heimweg-start"),
    path("heimweg/runden/<int:pk>/", views.HeimwegRundeView.as_view(), name="heimweg-runde"),
    path(
        "heimweg/runden/<int:pk>/antwort/",
        views.HeimwegAntwortView.as_view(),
        name="heimweg-antwort",
    ),
    path("heimweg/statistik/", views.HeimwegStatistikView.as_view(), name="heimweg-statistik"),
    path("jahresprojekt/", views.JahresprojektView.as_view(), name="jahresprojekt"),
    path(
        "jahresprojekt/bauteile/<int:pk>/abschluss/",
        views.BauteilAbschlussView.as_view(),
        name="bauteil-abschluss",
    ),
    path(
        "projekttage/<int:pk>/erledigt/",
        views.ProjekttagErledigtView.as_view(),
        name="projekttag-erledigt",
    ),
    path("fortschritt/", views.FortschrittListeView.as_view(), name="fortschritt"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("auswertung/woche/", views.WochenzusammenfassungView.as_view(), name="auswertung-woche"),
    path("auswertung/protokoll/", views.LernprotokollView.as_view(), name="auswertung-protokoll"),
    path("wochenplan/", views.WochenplanView.as_view(), name="wochenplan"),
]
