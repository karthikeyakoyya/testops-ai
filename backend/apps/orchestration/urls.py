from django.urls import path
from .views import ClassifyFailureView, NaturalLanguageQueryView

app_name = "orchestration"
urlpatterns = [
    path("classify/<uuid:step_id>/", ClassifyFailureView.as_view(), name="classify"),
    path("query/", NaturalLanguageQueryView.as_view(), name="query"),
]
