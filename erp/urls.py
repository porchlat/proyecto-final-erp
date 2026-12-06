
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from gerencia import views as gerencia_views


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

    path("", gerencia_views.inicio, name="inicio"),
    path("servicios/", include("servicios.urls")),
    path("inventario/", include("inventario.urls")),
    path("facturacion/", include("facturacion.urls")),
    path("gerencia/", include("gerencia.urls")),
]
