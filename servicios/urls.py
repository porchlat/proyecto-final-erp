
from django.urls import path

from . import views

app_name = "servicios"

urlpatterns = [
    path("", views.ordenes, name="ordenes"),
    path("nueva/", views.orden_nueva, name="orden_nueva"),
    path("orden/<str:pk>/", views.orden_detalle, name="orden_detalle"),
    path("orden/<str:pk>/repuesto/", views.orden_agregar_repuesto, name="orden_agregar_repuesto"),
    path("orden/<str:pk>/asignar/", views.orden_asignar_mecanico, name="orden_asignar_mecanico"),
    path("orden/<str:pk>/finalizar/", views.orden_finalizar, name="orden_finalizar"),
    path("clientes/", views.clientes, name="clientes"),
    path("clientes/nuevo/", views.cliente_nuevo, name="cliente_nuevo"),
    path("vehiculos/", views.vehiculos, name="vehiculos"),
    path("vehiculos/nuevo/", views.vehiculo_nuevo, name="vehiculo_nuevo"),
    path("mecanicos/", views.mecanicos, name="mecanicos"),
    path("mecanicos/nuevo/", views.mecanico_nuevo, name="mecanico_nuevo"),
    path("mecanicos/<str:pk>/editar/", views.mecanico_editar, name="mecanico_editar"),
]
