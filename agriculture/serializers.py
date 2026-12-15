from rest_framework import serializers
from .models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent, AgentRecommendation

class FarmSerializer(serializers.ModelSerializer):
    class Meta: model = FarmProfile; fields = "__all__"
    def validate_size_hectares(self, value):
        if value <= 0: raise serializers.ValidationError("La superficie doit être positive.")
        return value

class PlotSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True)
    class Meta: model = FieldPlot; fields = "__all__"

class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta: model = SensorReading; fields = "__all__"
    def validate(self, attrs):
        kind, value = attrs.get("sensor_type"), attrs.get("value")
        limits = {"moisture": (0, 100), "humidity": (0, 100), "temperature": (-20, 70)}
        low, high = limits[kind]
        if not low <= value <= high:
            raise serializers.ValidationError({"value": f"Valeur invalide pour {kind}: plage {low} à {high}."})
        return attrs
    def create(self, validated_data):
        reading = super().create(validated_data)
        from .services.detection import analyze_reading
        analyze_reading(reading)
        return reading

class RecommendationSerializer(serializers.ModelSerializer):
    class Meta: model = AgentRecommendation; fields = "__all__"

class AnomalySerializer(serializers.ModelSerializer):
    recommendation = RecommendationSerializer(read_only=True)
    plot_name = serializers.CharField(source="plot.name", read_only=True)
    class Meta: model = AnomalyEvent; fields = "__all__"
