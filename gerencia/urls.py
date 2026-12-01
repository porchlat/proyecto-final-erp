from django.urls import path

from . import views

app_name = "gerencia"
urlpatterns = [
    path("panel/", views.panel, name="panel"),
    path("decision/", views.decision, name="decision"),
    path("decision/ejecutar/", views.ejecutar_decision, name="ejecutar_decision"),
]
