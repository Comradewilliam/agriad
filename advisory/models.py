from django.db import models
from core.models import Crop
from officers.models import Officer

class KnowledgeArticle(models.Model):
    STATUS_CHOICES = [('draft', 'Draft'), ('published', 'Published')]
    LANGUAGE_CHOICES = [('sw', 'Kiswahili'), ('en', 'English')]

    title = models.CharField(max_length=200)
    content = models.TextField()
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True)
    from core.models import Ward, STAGE_CHOICES
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, null=True, blank=True)
    target_ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null=True, blank=True)
    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES, default='sw')
    source = models.CharField(max_length=200, blank=True)
    image = models.FileField(upload_to='advice_images/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='published')
    is_featured = models.BooleanField(default=False)
    created_by = models.ForeignKey(Officer, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
