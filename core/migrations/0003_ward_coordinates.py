from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_indexes_and_location_uniqueness'),
    ]

    operations = [
        migrations.AddField(
            model_name='ward',
            name='latitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='ward',
            name='longitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddIndex(
            model_name='ward',
            index=models.Index(fields=['latitude', 'longitude'], name='ward_coordinates_idx'),
        ),
    ]
