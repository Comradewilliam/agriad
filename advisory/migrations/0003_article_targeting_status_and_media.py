from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('advisory', '0002_initial'),
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='knowledgearticle',
            name='stage',
            field=models.CharField(blank=True, choices=[('planting', 'Kupanda (Planting)'), ('growth', 'Ukuaji (Vegetative Stage)'), ('flowering', 'Kuchipua (Flowering/Tasseling)'), ('maturation', 'Ukomavu (Maturation)'), ('harvest', 'Mavuno (Harvest Ready)')], max_length=20, null=True),
        ),
        migrations.AddField(
            model_name='knowledgearticle',
            name='target_ward',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='core.ward'),
        ),
        migrations.AddField(
            model_name='knowledgearticle',
            name='image',
            field=models.FileField(blank=True, null=True, upload_to='advice_images/'),
        ),
        migrations.AddField(
            model_name='knowledgearticle',
            name='status',
            field=models.CharField(choices=[('draft', 'Draft'), ('published', 'Published')], default='published', max_length=20),
        ),
        migrations.AddField(
            model_name='knowledgearticle',
            name='is_featured',
            field=models.BooleanField(default=False),
        ),
    ]
