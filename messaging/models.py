from django.db import models
from farmers.models import Farmer
from officers.models import Officer

class Conversation(models.Model):
    CHANNEL_CHOICES = [
        ('sms', 'SMS'),
        ('web', 'Web'),
        ('ussd', 'USSD'),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='conversations')
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    date = models.DateField(auto_now_add=True)
    topic = models.CharField(max_length=200, blank=True)
    # used to scope memory for the same day (date field handles this)
    
    def __str__(self):
        return f"Conversation with {self.farmer} on {self.date}"

    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'date', 'channel'], name='conversation_scope_idx'),
        ]

class Message(models.Model):
    SENDER_CHOICES = [
        ('farmer', 'Farmer'),
        ('ai', 'AI'),
        ('officer', 'Officer'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender_type = models.CharField(max_length=20, choices=SENDER_CHOICES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_ai_response = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender_type} at {self.timestamp}"

    class Meta:
        indexes = [
            models.Index(fields=['conversation', 'timestamp'], name='message_thread_time_idx'),
        ]

class BroadcastMessage(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('sending', 'Sending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    officer = models.ForeignKey(Officer, on_delete=models.CASCADE)
    content = models.TextField()
    target_filters = models.JSONField(default=dict, blank=True) # e.g. {"ward": 1, "crop": 2}
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='completed')
    scheduled_for = models.DateTimeField(null=True, blank=True)
    sent_timestamp = models.DateTimeField(auto_now_add=True)
    recipient_count = models.IntegerField(default=0)
    delivery_summary = models.JSONField(default=dict, blank=True) # e.g. {"Success": 10, "Failed": 2}

    def __str__(self):
        return f"Broadcast by {self.officer.name} - {self.status} on {self.sent_timestamp}"

    class Meta:
        indexes = [
            models.Index(fields=['status', 'scheduled_for'], name='broadcast_due_idx'),
            models.Index(fields=['officer', 'sent_timestamp'], name='broadcast_officer_time_idx'),
        ]

class MessageDeliveryReceipt(models.Model):
    broadcast = models.ForeignKey(BroadcastMessage, on_delete=models.CASCADE, null=True, blank=True)
    message_id = models.CharField(max_length=100, unique=True)
    phone = models.CharField(max_length=20)
    status = models.CharField(max_length=50, default='Sent')
    
    def __str__(self):
        return f"{self.phone} - {self.status}"

    class Meta:
        indexes = [
            models.Index(fields=['broadcast', 'status'], name='receipt_broadcast_status_idx'),
            models.Index(fields=['phone'], name='receipt_phone_idx'),
        ]
