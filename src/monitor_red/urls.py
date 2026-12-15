from django.urls import path

from monitor_red import views

urlpatterns = [
    path("historial/", views.HistorialView.as_view(), name="historial"),
    path("activas/", views.ActivasView.as_view(), name="activas"),
    path("programas/", views.ProgramasView.as_view(), name="programas"),
    path("paises/", views.PaisesView.as_view(), name="paises"),
    path("alertas/", views.AlertasView.as_view(), name="alertas"),
    path("alertas/vistas/", views.marcar_todas_vistas, name="alertas-vistas"),
    path("alertas/<int:pk>/vista/", views.marcar_alerta_vista, name="alerta-vista"),
]
