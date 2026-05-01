from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.AddIndex(
            model_name='ward',
            index=models.Index(fields=['district', 'name'], name='ward_district_name_idx'),
        ),
        migrations.AddConstraint(
            model_name='ward',
            constraint=models.UniqueConstraint(fields=('district', 'name'), name='unique_ward_per_district'),
        ),
        migrations.AddIndex(
            model_name='village',
            index=models.Index(fields=['ward', 'name'], name='village_ward_name_idx'),
        ),
        migrations.AddConstraint(
            model_name='village',
            constraint=models.UniqueConstraint(fields=('ward', 'name'), name='unique_village_per_ward'),
        ),
    ]
