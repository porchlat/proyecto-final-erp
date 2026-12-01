from django.urls import include, path

from gerencia import views as gerencia_views

urlpatterns = [
    path("", gerencia_views.inicio, name="inicio"),
    path("servicios/", include("servicios.urls")),
    path("inventario/", include("inventario.urls")),
    path("facturacion/", include("facturacion.urls")),
    path("gerencia/", include("gerencia.urls")),
]
