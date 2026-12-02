from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

app_name = "api"

router = DefaultRouter()
router.register("vuelos", views.VueloViewSet, basename="vuelo")
router.register("aerolineas", views.AerolineaViewSet, basename="aerolinea")

urlpatterns = [
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("demo/", TemplateView.as_view(template_name="api/demo.html"), name="demo"),
    path("", include(router.urls)),
]
