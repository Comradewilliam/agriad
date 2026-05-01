from django.contrib import admin
from .models import Ticket

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'status', 'assigned_officer', 'created_at', 'resolved_at')
    list_filter = ('status', 'created_at')
    search_fields = ('farmer__full_name', 'farmer__phone', 'question')
