from django.contrib import admin
from .models import Conversation, Message, BroadcastMessage

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'channel', 'date')
    list_filter = ('channel', 'date')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'sender_type', 'timestamp', 'is_ai_response')
    list_filter = ('sender_type', 'is_ai_response', 'timestamp')
    search_fields = ('content',)

@admin.register(BroadcastMessage)
class BroadcastMessageAdmin(admin.ModelAdmin):
    list_display = ('officer', 'recipient_count', 'sent_timestamp')
    readonly_fields = ('officer', 'content', 'target_filters', 'recipient_count', 'sent_timestamp')
