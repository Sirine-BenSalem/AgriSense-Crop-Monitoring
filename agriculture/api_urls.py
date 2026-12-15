from django.urls import path
from . import api_views
urlpatterns = [
    path("farms/", api_views.FarmListCreate.as_view()),
    path("plots/", api_views.PlotListCreate.as_view()),
    path("sensor-readings/", api_views.SensorReadingListCreate.as_view()),
    path("anomalies/", api_views.AnomalyList.as_view()),
    path("recommendations/", api_views.RecommendationList.as_view()),
    path("health/", api_views.health),
]
