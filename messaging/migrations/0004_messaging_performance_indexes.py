from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('messaging', '0003_broadcast_lifecycle_and_delivery_receipts'),
    ]

    operations = [
        migrations.AddIndex(
            model_name='conversation',
            index=models.Index(fields=['farmer', 'date', 'channel'], name='conversation_scope_idx'),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(fields=['conversation', 'timestamp'], name='message_thread_time_idx'),
        ),
        migrations.AddIndex(
            model_name='broadcastmessage',
            index=models.Index(fields=['status', 'scheduled_for'], name='broadcast_due_idx'),
        ),
        migrations.AddIndex(
            model_name='broadcastmessage',
            index=models.Index(fields=['officer', 'sent_timestamp'], name='broadcast_officer_time_idx'),
        ),
        migrations.AddIndex(
            model_name='messagedeliveryreceipt',
            index=models.Index(fields=['broadcast', 'status'], name='receipt_broadcast_status_idx'),
        ),
        migrations.AddIndex(
            model_name='messagedeliveryreceipt',
            index=models.Index(fields=['phone'], name='receipt_phone_idx'),
        ),
    ]
