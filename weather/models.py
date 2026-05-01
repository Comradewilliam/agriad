from django.db import models
from farmers.models import Farmer
from core.models import Crop

class WeatherRule(models.Model):
    CONDITION_CHOICES = [
        ('rain', 'Rain'),
        ('drought', 'Drought'),
        ('wind', 'Wind'),
        ('heat', 'Heat'),
        ('humidity', 'Humidity'),
        ('frost', 'Frost'),
        ('storms', 'Storms'),
    ]

    OPERATOR_CHOICES = [
        ('>', 'Greater than'),
        ('<', 'Less than'),
        ('==', 'Equals'),
        ('contains', 'Contains'),
    ]

    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='weather_rules', null=True, blank=True)
    weather_condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)
    operator = models.CharField(max_length=10, choices=OPERATOR_CHOICES, default='contains')
    threshold_value = models.FloatField(blank=True, null=True, help_text="Used for numerical comparisons (e.g. 35 for Temp > 35)")
    threshold_string = models.CharField(max_length=100, blank=True, null=True, help_text="Used for text comparisons (e.g. 'rain' or 'cloud')")
    message_template = models.TextField()

    def __str__(self):
        return f"Rule: {self.weather_condition} ({self.operator} {self.threshold_value or self.threshold_string})"

    class Meta:
        indexes = [
            models.Index(fields=['crop', 'weather_condition'], name='weather_rule_crop_cond_idx'),
        ]

class WeatherAlert(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='weather_alerts')
    rule = models.ForeignKey(WeatherRule, on_delete=models.SET_NULL, null=True, blank=True, related_name='alerts')
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name='weather_alerts')
    alert_type = models.CharField(max_length=50)
    message = models.TextField()
    weather_data = models.JSONField(default=dict, blank=True)
    sent_timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Alert to {self.farmer} at {self.sent_timestamp}"

    class Meta:
        indexes = [
            models.Index(fields=['farmer', 'alert_type', 'sent_timestamp'], name='weather_alert_dedupe_idx'),
            models.Index(fields=['farmer', 'rule', 'crop', 'sent_timestamp'], name='weather_alert_rule_idx'),
        ]
