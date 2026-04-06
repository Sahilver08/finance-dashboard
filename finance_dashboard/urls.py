from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # ── Django admin ──────────────────────────────────────────────────────
    path("admin/", admin.site.urls),

    # ── JWT Authentication ────────────────────────────────────────────────
    path("api/token/", TokenObtainPairView.as_view(), name="token-obtain"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),

    # ── Application APIs ──────────────────────────────────────────────────
    path("api/users/", include("users.urls")),
    path("api/finance/", include("finance.urls")),

    # ── OpenAPI Schema + Swagger UI ───────────────────────────────────────
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
