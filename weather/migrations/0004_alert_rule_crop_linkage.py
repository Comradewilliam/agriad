from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_ward_coordinates'),
        ('weather', '0003_weather_performance_indexes'),
    ]

    operations = [
        migrations.AddField(
            model_name='weatheralert',
            name='crop',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='weather_alerts',
                to='core.crop',
            ),
        ),
        migrations.AddField(
            model_name='weatheralert',
            name='rule',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='alerts',
                to='weather.weatherrule',
            ),
        ),
        migrations.AddIndex(
            model_name='weatheralert',
            index=models.Index(fields=['farmer', 'rule', 'crop', 'sent_timestamp'], name='weather_alert_rule_idx'),
        ),
    ]
