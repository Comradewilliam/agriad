from django.db import models
from farmers.models import Farmer
from officers.models import Officer

class Ticket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('claimed', 'Claimed'),
        ('replied', 'Replied'),
        ('resolved', 'Resolved'),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='tickets')
    question = models.TextField()
    assigned_officer = models.ForeignKey(Officer, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    officer_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    claimed_at = models.DateTimeField(null=True, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Ticket {self.id} for {self.farmer} [{self.status}]"

    class Meta:
        indexes = [
            models.Index(fields=['status', 'created_at'], name='ticket_status_created_idx'),
            models.Index(fields=['assigned_officer', 'status'], name='ticket_officer_status_idx'),
            models.Index(fields=['farmer', 'created_at'], name='ticket_farmer_created_idx'),
        ]
