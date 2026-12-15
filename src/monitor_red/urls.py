from django.urls import path

from monitor_red import views

urlpatterns = [
    path("historial/", views.HistorialView.as_view(), name="historial"),
    path("programas/", views.ProgramasView.as_view(), name="programas"),
]
