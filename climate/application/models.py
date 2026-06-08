from django.db import models
from django.contrib.auth.models import User

class PredictionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    soil_quality = models.FloatField()
    rainfall = models.FloatField()
    temperature = models.FloatField()
    irrigation = models.CharField(max_length=50)
    co2_scenario = models.CharField(max_length=50)
    water_index = models.FloatField()
    fertilizer = models.CharField(max_length=50)
    degradation = models.CharField(max_length=50)
    outcome = models.CharField(max_length=100)
    vulnerability = models.FloatField()

    def __str__(self):
        return f"{self.user.username} - {self.outcome} ({self.timestamp})"
