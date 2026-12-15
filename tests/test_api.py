from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from agriculture.models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent

class SensorAPITest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testfarmer", password="StrongPass123!")
        farm = FarmProfile.objects.create(owner=self.user, name="Farm", location="Tunis", size_hectares=2, crop_type="Tomate")
        self.plot = FieldPlot.objects.create(farm=farm, name="Plot 1")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
    def test_valid_reading_is_stored(self):
        response = self.client.post("/api/sensor-readings/", {"plot":self.plot.id,"sensor_type":"moisture","value":55}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(SensorReading.objects.count(), 1)
    def test_out_of_range_reading_rejected(self):
        response = self.client.post("/api/sensor-readings/", {"plot":self.plot.id,"sensor_type":"moisture","value":140}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SensorReading.objects.count(), 0)
    def test_low_moisture_creates_event_and_recommendation(self):
        response = self.client.post("/api/sensor-readings/", {"plot":self.plot.id,"sensor_type":"moisture","value":20}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(AnomalyEvent.objects.count(), 1)
