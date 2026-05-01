from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action_type', 'user', 'timestamp')
    list_filter = ('action_type', 'timestamp')
    search_fields = ('user', 'details')
    readonly_fields = ('user', 'action_type', 'details', 'ip_address')
