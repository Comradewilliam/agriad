from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_ward_coordinates'),
        ('farmers', '0007_farmer_coordinates'),
        ('officers', '0003_agronomyadvice_crop_agronomyadvice_stage_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='SeasonVisit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('scheduled_date', models.DateField()),
                ('purpose', models.CharField(max_length=255)),
                ('status', models.CharField(choices=[('planned', 'Planned'), ('completed', 'Completed'), ('missed', 'Missed'), ('cancelled', 'Cancelled')], default='planned', max_length=20)),
                ('notes', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('farmer', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='planned_visits', to='farmers.farmer')),
                ('officer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='season_visits', to='officers.officer')),
                ('village', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='season_visits', to='core.village')),
                ('ward', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='season_visits', to='core.ward')),
            ],
            options={
                'ordering': ['scheduled_date'],
            },
        ),
        migrations.CreateModel(
            name='VisitRecord',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('visit_date', models.DateField()),
                ('observations', models.TextField()),
                ('recommendations', models.TextField(blank=True)),
                ('next_action', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('farmer', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='visit_records', to='farmers.farmer')),
                ('officer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visit_records', to='officers.officer')),
                ('visit', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='record', to='officers.seasonvisit')),
            ],
            options={
                'ordering': ['-visit_date', '-created_at'],
            },
        ),
        migrations.CreateModel(
            name='FarmerProgressNote',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('stage', models.CharField(blank=True, choices=[('planting', 'Kupanda (Planting)'), ('growth', 'Ukuaji (Vegetative Stage)'), ('flowering', 'Kuchipua (Flowering/Tasseling)'), ('maturation', 'Ukomavu (Maturation)'), ('harvest', 'Mavuno (Harvest Ready)')], max_length=20, null=True)),
                ('progress_percentage', models.PositiveSmallIntegerField(blank=True, null=True)),
                ('note', models.TextField()),
                ('next_action', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('crop', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='progress_notes', to='core.crop')),
                ('farmer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress_notes', to='farmers.farmer')),
                ('officer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress_notes', to='officers.officer')),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='seasonvisit',
            index=models.Index(fields=['officer', 'scheduled_date'], name='visit_officer_date_idx'),
        ),
        migrations.AddIndex(
            model_name='seasonvisit',
            index=models.Index(fields=['ward', 'scheduled_date'], name='visit_ward_date_idx'),
        ),
        migrations.AddIndex(
            model_name='seasonvisit',
            index=models.Index(fields=['status', 'scheduled_date'], name='visit_status_date_idx'),
        ),
        migrations.AddIndex(
            model_name='visitrecord',
            index=models.Index(fields=['officer', 'visit_date'], name='record_officer_date_idx'),
        ),
        migrations.AddIndex(
            model_name='visitrecord',
            index=models.Index(fields=['farmer', 'visit_date'], name='record_farmer_date_idx'),
        ),
        migrations.AddIndex(
            model_name='farmerprogressnote',
            index=models.Index(fields=['farmer', 'created_at'], name='progress_farmer_time_idx'),
        ),
        migrations.AddIndex(
            model_name='farmerprogressnote',
            index=models.Index(fields=['officer', 'created_at'], name='progress_officer_time_idx'),
        ),
        migrations.AddIndex(
            model_name='farmerprogressnote',
            index=models.Index(fields=['crop', 'stage'], name='progress_crop_stage_idx'),
        ),
    ]
