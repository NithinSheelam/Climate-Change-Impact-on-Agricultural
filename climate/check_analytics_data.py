import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'climate.settings')
django.setup()

from application.models import PredictionHistory
from django.contrib.auth.models import User
from django.db.models.functions import TruncDay
from django.db.models import Count, Q, Avg

# Get first user
user = User.objects.first()
if not user:
    print("No users found!")
    exit()

print(f"User: {user.username}")
print(f"Total predictions: {PredictionHistory.objects.filter(user=user).count()}")

# Check daily data
daily_data = PredictionHistory.objects.filter(user=user)\
    .annotate(period=TruncDay('timestamp'))\
    .values('period')\
    .annotate(
        count=Count('id'),
        highly_suitable_count=Count('id', filter=Q(outcome='Highly Suitable')),
        moderate_count=Count('id', filter=Q(outcome='Moderate')),
        unsuitable_count=Count('id', filter=Q(outcome='Unsuitable'))
    )\
    .order_by('period')

print(f"\nDaily data points: {daily_data.count()}")
print("\nFirst 3 daily records:")
for d in daily_data[:3]:
    print(f"  Date: {d['period']}, Total: {d['count']}, HS: {d['highly_suitable_count']}, M: {d['moderate_count']}, U: {d['unsuitable_count']}")

# Check if data has the required fields
sample = PredictionHistory.objects.filter(user=user).first()
if sample:
    print(f"\nSample record:")
    print(f"  Outcome: {sample.outcome}")
    print(f"  Temperature: {sample.temperature}")
    print(f"  Rainfall: {sample.rainfall}")
    print(f"  Soil Quality: {sample.soil_quality}")
    print(f"  Vulnerability: {sample.vulnerability}")
else:
    print("\nNo prediction records found!")
