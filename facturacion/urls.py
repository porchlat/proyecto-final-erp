from django.urls import path

from . import views

app_name = "facturacion"
urlpatterns = [
    path("", views.facturas, name="facturas"),
    path("<str:pk>/", views.factura_detalle, name="factura_detalle"),
    path("<str:pk>/pagar/", views.pagar, name="pagar"),
    path("orden/<str:orden_pk>/facturar/", views.facturar_orden, name="facturar_orden"),
]
