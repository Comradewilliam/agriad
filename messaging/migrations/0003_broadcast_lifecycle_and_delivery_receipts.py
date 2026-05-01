# Generated manually to align migrations with current messaging models.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('messaging', '0002_conversation_topic'),
    ]

    operations = [
        migrations.AddField(
            model_name='broadcastmessage',
            name='status',
            field=models.CharField(
                choices=[
                    ('draft', 'Draft'),
                    ('scheduled', 'Scheduled'),
                    ('sending', 'Sending'),
                    ('completed', 'Completed'),
                    ('failed', 'Failed'),
                ],
                default='completed',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='broadcastmessage',
            name='scheduled_for',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='broadcastmessage',
            name='delivery_summary',
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.CreateModel(
            name='MessageDeliveryReceipt',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('message_id', models.CharField(max_length=100, unique=True)),
                ('phone', models.CharField(max_length=20)),
                ('status', models.CharField(default='Sent', max_length=50)),
                (
                    'broadcast',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        to='messaging.broadcastmessage',
                    ),
                ),
            ],
        ),
    ]
