from django.contrib import admin
from .models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent, AgentRecommendation
admin.site.register(FarmProfile)
admin.site.register(FieldPlot)
@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ("plot", "sensor_type", "value", "timestamp", "source")
    list_filter = ("sensor_type", "source")
@admin.register(AnomalyEvent)
class AnomalyEventAdmin(admin.ModelAdmin):
    list_display = ("plot", "anomaly_type", "severity", "model_confidence", "timestamp", "is_resolved")
    list_filter = ("severity", "is_resolved")
admin.site.register(AgentRecommendation)
