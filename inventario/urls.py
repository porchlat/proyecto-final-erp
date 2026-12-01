from django.urls import path

from . import views

app_name = "inventario"
urlpatterns = [
    path("", views.productos, name="productos"),
    path("nuevo/", views.producto_nuevo, name="producto_nuevo"),
    path("producto/<str:pk>/", views.producto_detalle, name="producto_detalle"),
    path("movimientos/", views.movimientos, name="movimientos"),
    path("compras/", views.compras, name="compras"),
    path("compras/nueva/", views.compra_nueva, name="compra_nueva"),
]
