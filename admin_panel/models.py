from django.db import models


class SystemSetting(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['key']
        indexes = [
            models.Index(fields=['key'], name='system_setting_key_idx'),
        ]

    def __str__(self):
        return self.key


class LandingPageContent(models.Model):
    SECTION_CHOICES = [
        ('hero', 'Hero'),
        ('feature', 'Feature'),
        ('case_study', 'Case Study'),
        ('cta', 'Call To Action'),
        ('notice', 'Notice'),
    ]

    section = models.CharField(max_length=30, choices=SECTION_CHOICES)
    title = models.CharField(max_length=200)
    subtitle = models.TextField(blank=True)
    body = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    button_label = models.CharField(max_length=100, blank=True)
    button_url = models.CharField(max_length=255, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['section', 'sort_order', 'id']
        indexes = [
            models.Index(fields=['section', 'is_active', 'sort_order'], name='landing_section_idx'),
        ]

    def __str__(self):
        return f"{self.get_section_display()}: {self.title}"
