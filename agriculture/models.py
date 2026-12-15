from django.conf import settings
from django.db import models
from django.utils import timezone

class FarmProfile(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farms")
    name = models.CharField(max_length=120)
    location = models.CharField(max_length=180)
    size_hectares = models.DecimalField(max_digits=9, decimal_places=2)
    crop_type = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class FieldPlot(models.Model):
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name="plots")
    name = models.CharField(max_length=120)
    crop_variety = models.CharField(max_length=100, blank=True)
    area_hectares = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.farm.name} - {self.name}"

class SensorReading(models.Model):
    class SensorType(models.TextChoices):
        MOISTURE = "moisture", "Humidité du sol"
        TEMPERATURE = "temperature", "Température de l'air"
        HUMIDITY = "humidity", "Humidité ambiante"
    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE, related_name="readings")
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    sensor_type = models.CharField(max_length=20, choices=SensorType.choices)
    value = models.FloatField()
    source = models.CharField(max_length=30, default="simulator")
    class Meta:
        ordering = ["-timestamp"]
        indexes = [models.Index(fields=["plot", "sensor_type", "timestamp"])]
    def __str__(self): return f"{self.plot} {self.sensor_type}: {self.value}"

class AnomalyEvent(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Faible"
        MEDIUM = "medium", "Moyenne"
        HIGH = "high", "Élevée"
        CRITICAL = "critical", "Critique"
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE, related_name="anomalies")
    anomaly_type = models.CharField(max_length=80)
    severity = models.CharField(max_length=12, choices=Severity.choices, default=Severity.MEDIUM)
    model_confidence = models.FloatField(default=0.5)
    sensor_type = models.CharField(max_length=20, blank=True)
    observed_value = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    is_resolved = models.BooleanField(default=False)
    class Meta: ordering = ["-timestamp"]

class AgentRecommendation(models.Model):
    timestamp = models.DateTimeField(default=timezone.now)
    anomaly_event = models.OneToOneField(AnomalyEvent, on_delete=models.CASCADE, related_name="recommendation")
    recommended_action = models.CharField(max_length=240)
    explanation_text = models.TextField()
    confidence = models.FloatField(default=0.5)
    class Meta: ordering = ["-timestamp"]
