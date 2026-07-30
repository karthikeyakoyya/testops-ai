from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/testruns/", include("apps.testruns.urls")),
    path("api/v1/accounts/", include("apps.accounts.urls")),
    path("api/v1/orchestration/", include("apps.orchestration.urls")),
    path("api/v1/campaigns/", include("apps.campaigns.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
