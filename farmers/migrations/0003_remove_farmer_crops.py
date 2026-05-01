from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('farmers', '0002_alter_farmer_farm_size'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='farmer',
            name='crops',
        ),
    ]
