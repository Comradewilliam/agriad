from django.contrib import admin
from .models import KnowledgeArticle

@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'crop', 'stage', 'language', 'status', 'is_featured', 'created_at')
    list_filter = ('language', 'status', 'is_featured', 'crop', 'stage')
    search_fields = ('title', 'content')
