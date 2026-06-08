import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'climate.settings')
django.setup()

from application.models import PredictionHistory
from django.contrib.auth.models import User

print(f"Total PredictionHistory records: {PredictionHistory.objects.count()}")
for user in User.objects.all():
    count = PredictionHistory.objects.filter(user=user).count()
    print(f"User: {user.username}, count: {count}")
