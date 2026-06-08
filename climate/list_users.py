import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'climate.settings')
django.setup()

from django.contrib.auth.models import User

users = User.objects.all()
print(f"Total Users: {users.count()}")
for user in users:
    print(f"ID: {user.id} | Username: {user.username} | Email: {user.email} | Staff: {user.is_staff}")
