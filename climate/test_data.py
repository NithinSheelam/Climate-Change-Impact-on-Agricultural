import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'climate.settings')
django.setup()

from application.models import PredictionHistory
from django.contrib.auth.models import User

# Check data
total = PredictionHistory.objects.count()
sys.stdout.write(f"Total PredictionHistory records: {total}\n")
sys.stdout.flush()

if total == 0:
    sys.stdout.write("⚠️ NO PREDICTION DATA FOUND!\n")
    sys.stdout.write("You need to make predictions first at /prediction\n")
    sys.stdout.flush()
else:
    for user in User.objects.all():
        count = PredictionHistory.objects.filter(user=user).count()
        sys.stdout.write(f"User: {user.username}, Predictions: {count}\n")
        sys.stdout.flush()
