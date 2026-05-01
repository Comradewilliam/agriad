from django.contrib import admin
from .models import Officer, OfficialNotice

@admin.register(Officer)
class OfficerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'working_ward', 'status')
    list_filter = ('status', 'working_ward')
    search_fields = ('name', 'phone')
    filter_horizontal = ('working_villages',)

@admin.register(OfficialNotice)
class OfficialNoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'officer', 'notice_type', 'target_ward', 'is_active', 'created_at')
    list_filter = ('notice_type', 'is_active', 'target_ward')
    search_fields = ('title', 'description')

