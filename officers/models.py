from django.db import models
from core.models import User, Ward, Village, Crop, STAGE_CHOICES
from farmers.models import Farmer

class Officer(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='officer_profile')
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    working_ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null=True, blank=True, related_name='officers')
    working_villages = models.ManyToManyField(Village, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class OfficialNotice(models.Model):
    NOTICE_TYPES = [
        ('INVITATION', 'Invitation/Application (Icon: bi-journal-text)'),
        ('PUBLIC', 'Public Announcement/Visit (Icon: bi-megaphone)'),
    ]

    officer = models.ForeignKey(Officer, on_delete=models.CASCADE, related_name='notices')
    title = models.CharField(max_length=255)
    description = models.TextField()
    notice_type = models.CharField(max_length=20, choices=NOTICE_TYPES, default='PUBLIC')
    target_ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"[{self.notice_type}] {self.title}"


class SeasonVisit(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('completed', 'Completed'),
        ('missed', 'Missed'),
        ('cancelled', 'Cancelled'),
    ]

    officer = models.ForeignKey(Officer, on_delete=models.CASCADE, related_name='season_visits')
    farmer = models.ForeignKey(Farmer, on_delete=models.SET_NULL, null=True, blank=True, related_name='planned_visits')
    ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null=True, blank=True, related_name='season_visits')
    village = models.ForeignKey(Village, on_delete=models.SET_NULL, null=True, blank=True, related_name='season_visits')
    scheduled_date = models.DateField()
    purpose = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['officer', 'scheduled_date'], name='visit_officer_date_idx'),
            models.Index(fields=['ward', 'scheduled_date'], name='visit_ward_date_idx'),
            models.Index(fields=['status', 'scheduled_date'], name='visit_status_date_idx'),
        ]
        ordering = ['scheduled_date']

    def __str__(self):
        return f"{self.officer.name} visit on {self.scheduled_date}"


class VisitRecord(models.Model):
    visit = models.OneToOneField(SeasonVisit, on_delete=models.SET_NULL, null=True, blank=True, related_name='record')
    officer = models.ForeignKey(Officer, on_delete=models.CASCADE, related_name='visit_records')
    farmer = models.ForeignKey(Farmer, on_delete=models.SET_NULL, null=True, blank=True, related_name='visit_records')
    visit_date = models.DateField()
    observations = models.TextField()
    recommendations = models.TextField(blank=True)
    next_action = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['officer', 'visit_date'], name='record_officer_date_idx'),
            models.Index(fields=['farmer', 'visit_date'], name='record_farmer_date_idx'),
        ]
        ordering = ['-visit_date', '-created_at']

    def __str__(self):
        return f"Visit record by {self.officer.name} on {self.visit_date}"


class FarmerProgressNote(models.Model):
    officer = models.ForeignKey(Officer, on_delete=models.CASCADE, related_name='progress_notes')
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='progress_notes')
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name='progress_notes')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, null=True, blank=True)
    progress_percentage = models.PositiveSmallIntegerField(null=True, blank=True)
    note = models.TextField()
    next_action = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'created_at'], name='progress_farmer_time_idx'),
            models.Index(fields=['officer', 'created_at'], name='progress_officer_time_idx'),
            models.Index(fields=['crop', 'stage'], name='progress_crop_stage_idx'),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"Progress note for {self.farmer.full_name}"

