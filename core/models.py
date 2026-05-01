from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_officer = models.BooleanField(default=False)
    is_farmer = models.BooleanField(default=False)

class Ward(models.Model):
    name = models.CharField(max_length=100)
    district = models.CharField(max_length=100, default="Kakonko")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['district', 'name'], name='ward_district_name_idx'),
            models.Index(fields=['latitude', 'longitude'], name='ward_coordinates_idx'),
        ]
        constraints = [
            models.UniqueConstraint(fields=['district', 'name'], name='unique_ward_per_district'),
        ]

    def __str__(self):
        return self.name

class Village(models.Model):
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name='villages')
    name = models.CharField(max_length=100)

    class Meta:
        indexes = [
            models.Index(fields=['ward', 'name'], name='village_ward_name_idx'),
        ]
        constraints = [
            models.UniqueConstraint(fields=['ward', 'name'], name='unique_village_per_ward'),
        ]

    def __str__(self):
        return f"{self.name} ({self.ward.name})"

class Crop(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

STAGE_CHOICES = [
    ('planting', 'Kupanda (Planting)'),
    ('growth', 'Ukuaji (Vegetative Stage)'),
    ('flowering', 'Kuchipua (Flowering/Tasseling)'),
    ('maturation', 'Ukomavu (Maturation)'),
    ('harvest', 'Mavuno (Harvest Ready)'),
]
