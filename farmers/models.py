from django.db import models
from core.models import User, Ward, Village, Crop, STAGE_CHOICES

class Farmer(models.Model):
    LANGUAGE_CHOICES = [
        ('sw', 'Kiswahili'),
        ('en', 'English'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile', null=True, blank=True)
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, unique=True)
    ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null=True, blank=True)
    village = models.ForeignKey(Village, on_delete=models.SET_NULL, null=True, blank=True)
    
    # We re-enable the crops field using the intermediate through model
    crops = models.ManyToManyField(Crop, blank=True, through='FarmerCrop')
    
    farm_size = models.FloatField(blank=True, null=True, help_text="Size in Hectares")
    gps_location = models.CharField(max_length=100, blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    notes = models.TextField(blank=True)
    language_preference = models.CharField(max_length=2, choices=LANGUAGE_CHOICES, default='sw')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    class Meta:
        indexes = [
            models.Index(fields=['ward', 'village'], name='farmer_ward_village_idx'),
            models.Index(fields=['farm_size'], name='farmer_farm_size_idx'),
            models.Index(fields=['latitude', 'longitude'], name='farmer_coordinates_idx'),
        ]

class FarmerCrop(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='crop_statuses')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='growth')
    progress_percentage = models.IntegerField(default=10, help_text="Estimated progress to maturity")
    planted_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.farmer.full_name}'s {self.crop.name} - {self.get_stage_display()}"

    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'crop'], name='farmercrop_farmer_crop_idx'),
            models.Index(fields=['crop', 'stage'], name='farmercrop_crop_stage_idx'),
        ]
        constraints = [
            models.UniqueConstraint(fields=['farmer', 'crop'], name='unique_farmer_crop'),
        ]

class OTP(models.Model):
    phone_number = models.CharField(max_length=20)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)

    def __str__(self):
        return f"OTP for {self.phone_number}"

    class Meta:
        indexes = [
            models.Index(fields=['phone_number', 'is_used', 'expires_at'], name='otp_phone_active_exp_idx'),
        ]
