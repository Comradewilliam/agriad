from django.db import migrations, models


def copy_gps_location_to_coordinates(apps, schema_editor):
    Farmer = apps.get_model('farmers', 'Farmer')
    for farmer in Farmer.objects.exclude(gps_location__isnull=True).exclude(gps_location=''):
        try:
            lat_text, lon_text = [part.strip() for part in farmer.gps_location.split(',', 1)]
            latitude = float(lat_text)
            longitude = float(lon_text)
        except (ValueError, TypeError):
            continue
        if -90 <= latitude <= 90 and -180 <= longitude <= 180:
            farmer.latitude = latitude
            farmer.longitude = longitude
            farmer.save(update_fields=['latitude', 'longitude'])


class Migration(migrations.Migration):

    dependencies = [
        ('farmers', '0006_indexes_and_farmer_crop_uniqueness'),
    ]

    operations = [
        migrations.AddField(
            model_name='farmer',
            name='latitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='farmer',
            name='longitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.RunPython(copy_gps_location_to_coordinates, migrations.RunPython.noop),
        migrations.AddIndex(
            model_name='farmer',
            index=models.Index(fields=['latitude', 'longitude'], name='farmer_coordinates_idx'),
        ),
    ]
