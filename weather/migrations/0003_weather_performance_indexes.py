from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('weather', '0002_weather_rule_structured_thresholds'),
    ]

    operations = [
        migrations.AddIndex(
            model_name='weatherrule',
            index=models.Index(fields=['crop', 'weather_condition'], name='weather_rule_crop_cond_idx'),
        ),
        migrations.AddIndex(
            model_name='weatheralert',
            index=models.Index(fields=['farmer', 'alert_type', 'sent_timestamp'], name='weather_alert_dedupe_idx'),
        ),
    ]
