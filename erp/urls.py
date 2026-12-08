
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from gerencia import views as gerencia_views
from erp import usuarios_views
from servicios import views as servicios_views


urlpatterns = [

    path("admin/", admin.site.urls),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # Registro público de clientes y su portal.
    path(
        "registro/",
        usuarios_views.registro_cliente,
        name="registro"
    ),

    path(
        "mis-vehiculos/",
        servicios_views.mis_vehiculos,
        name="mis_vehiculos"
    ),

    # Gestión de usuarios.
    path(
        "usuarios/",
        usuarios_views.usuarios,
        name="usuarios"
    ),

    path(
        "usuarios/nuevo/",
        usuarios_views.usuario_nuevo,
        name="usuario_nuevo"
    ),

    path(
        "usuarios/<str:pk>/editar/",
        usuarios_views.usuario_editar,
        name="usuario_editar"
    ),

    # Módulos principales del ERP.
    path("", gerencia_views.inicio, name="inicio"),

    path("servicios/", include("servicios.urls")),

    path("inventario/", include("inventario.urls")),

    path("facturacion/", include("facturacion.urls")),

    path("gerencia/", include("gerencia.urls")),

]
