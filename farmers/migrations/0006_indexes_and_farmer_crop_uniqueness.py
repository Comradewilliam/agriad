from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('farmers', '0005_otp_attempts'),
    ]

    operations = [
        migrations.AddIndex(
            model_name='farmer',
            index=models.Index(fields=['ward', 'village'], name='farmer_ward_village_idx'),
        ),
        migrations.AddIndex(
            model_name='farmer',
            index=models.Index(fields=['farm_size'], name='farmer_farm_size_idx'),
        ),
        migrations.AddIndex(
            model_name='farmercrop',
            index=models.Index(fields=['farmer', 'crop'], name='farmercrop_farmer_crop_idx'),
        ),
        migrations.AddIndex(
            model_name='farmercrop',
            index=models.Index(fields=['crop', 'stage'], name='farmercrop_crop_stage_idx'),
        ),
        migrations.AddConstraint(
            model_name='farmercrop',
            constraint=models.UniqueConstraint(fields=('farmer', 'crop'), name='unique_farmer_crop'),
        ),
        migrations.AddIndex(
            model_name='otp',
            index=models.Index(fields=['phone_number', 'is_used', 'expires_at'], name='otp_phone_active_exp_idx'),
        ),
    ]
