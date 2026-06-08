import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'climate.settings')
django.setup()

from application.models import PredictionHistory
from application.advanced_ml import ClimateAIStack

ai = ClimateAIStack()
records = PredictionHistory.objects.all()
for r in records:
    data = {
        'Soil_Quality_Index': r.soil_quality,
        'Annual_Rainfall_mm': r.rainfall,
        'Temperature_C': r.temperature,
        'Irrigation_Level': r.irrigation,
        'CO2_Emission_Scenario': r.co2_scenario,
        'Water_Availability_Index': r.water_index,
        'Fertilizer_Access': r.fertilizer,
        'Land_Degradation_Risk': r.degradation
    }
    r.vulnerability = ai.calculate_vulnerability_index(data, r.outcome) * 100
    r.save()
print(f"Updated {records.count()} records.")
