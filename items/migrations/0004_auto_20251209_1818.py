from django.contrib.auth import get_user_model
from django.db import migrations

def create_superuser(apps, schema_editor):
    User = get_user_model()
    if not User.objects.filter(username="gbdj").exists():
        User.objects.create_superuser(
            username="gbdj",
            email="",
            password="gbdj28465"
        )

class Migration(migrations.Migration):
    dependencies = [
        ("items", "0001_initial"),  # укажите актуальную зависимость
    ]
    operations = [
        migrations.RunPython(create_superuser),
    ]