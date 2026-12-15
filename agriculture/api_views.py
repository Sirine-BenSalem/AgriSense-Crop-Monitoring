from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count
from .models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent, AgentRecommendation
from .serializers import FarmSerializer, PlotSerializer, SensorReadingSerializer, AnomalySerializer, RecommendationSerializer
from .permissions import FarmDataPermission

class FarmListCreate(generics.ListCreateAPIView):
    serializer_class = FarmSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        if self.request.user.is_staff: return FarmProfile.objects.all()
        return FarmProfile.objects.filter(owner=self.request.user)
    def perform_create(self, serializer): serializer.save(owner=self.request.user)

class PlotListCreate(generics.ListCreateAPIView):
    serializer_class = PlotSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        qs = FieldPlot.objects.select_related("farm")
        if not self.request.user.is_staff: qs = qs.filter(farm__owner=self.request.user)
        farm_id = self.request.query_params.get("farm")
        return qs.filter(farm_id=farm_id) if farm_id else qs
    def perform_create(self, serializer):
        farm = serializer.validated_data["farm"]
        if not self.request.user.is_staff and farm.owner_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Vous ne pouvez pas créer une parcelle dans cette ferme.")
        serializer.save()

class SensorReadingListCreate(generics.ListCreateAPIView):
    serializer_class = SensorReadingSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        qs = SensorReading.objects.select_related("plot", "plot__farm")
        if not self.request.user.is_staff: qs = qs.filter(plot__farm__owner=self.request.user)
        plot_id = self.request.query_params.get("plot")
        return qs.filter(plot_id=plot_id) if plot_id else qs
    def perform_create(self, serializer):
        plot = serializer.validated_data["plot"]
        if not self.request.user.is_staff and plot.farm.owner_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Accès interdit à cette parcelle.")
        serializer.save()

class AnomalyList(generics.ListAPIView):
    serializer_class = AnomalySerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        qs = AnomalyEvent.objects.select_related("plot", "recommendation")
        if not self.request.user.is_staff: qs = qs.filter(plot__farm__owner=self.request.user)
        plot_id = self.request.query_params.get("plot")
        return qs.filter(plot_id=plot_id) if plot_id else qs

class RecommendationList(generics.ListAPIView):
    serializer_class = RecommendationSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        qs = AgentRecommendation.objects.select_related("anomaly_event__plot")
        if not self.request.user.is_staff: qs = qs.filter(anomaly_event__plot__farm__owner=self.request.user)
        return qs

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def health(request):
    return Response({"status": "ok", "service": "crop-monitoring-api"})
