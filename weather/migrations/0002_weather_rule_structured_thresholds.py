# Generated manually to align migrations with current WeatherRule model.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
        ('weather', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='weatherrule',
            name='threshold',
        ),
        migrations.AlterField(
            model_name='weatherrule',
            name='crop',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='weather_rules',
                to='core.crop',
            ),
        ),
        migrations.AddField(
            model_name='weatherrule',
            name='operator',
            field=models.CharField(
                choices=[
                    ('>', 'Greater than'),
                    ('<', 'Less than'),
                    ('==', 'Equals'),
                    ('contains', 'Contains'),
                ],
                default='contains',
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name='weatherrule',
            name='threshold_value',
            field=models.FloatField(
                blank=True,
                help_text='Used for numerical comparisons (e.g. 35 for Temp > 35)',
                null=True,
            ),
        ),
        migrations.AddField(
            model_name='weatherrule',
            name='threshold_string',
            field=models.CharField(
                blank=True,
                help_text="Used for text comparisons (e.g. 'rain' or 'cloud')",
                max_length=100,
                null=True,
            ),
        ),
    ]
