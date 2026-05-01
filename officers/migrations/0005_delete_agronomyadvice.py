from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('officers', '0004_visit_calendar_and_progress_notes'),
    ]

    operations = [
        migrations.DeleteModel(
            name='AgronomyAdvice',
        ),
    ]
