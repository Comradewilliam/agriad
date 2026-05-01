from django.db.models.signals import post_save
from django.dispatch import receiver
from farmers.models import Farmer
from tickets.models import Ticket
from messaging.models import BroadcastMessage, Message
from .models import AuditLog

from core.models import User

# Generic log creator
def build_log(user_reference, entity, description):
    params = {
        'action_type': entity,
        'details': {'description': description}
    }
    if isinstance(user_reference, User):
        params['user'] = user_reference
    else:
        params['actor'] = str(user_reference)
        
    AuditLog.objects.create(**params)

@receiver(post_save, sender=Farmer)
def log_farmer_save(sender, instance, created, **kwargs):
    if created:
        build_log(f"System/{instance.phone}", "FARMER_REGISTERED", f"Farmer {instance.full_name} registered.")
    else:
        build_log(f"System/{instance.phone}", "FARMER_UPDATED", f"Farmer {instance.full_name} profile updated.")

@receiver(post_save, sender=Ticket)
def log_ticket_save(sender, instance, created, **kwargs):
    desc = f"Ticket #{instance.id} created" if created else f"Ticket #{instance.id} updated to {instance.status}"
    build_log(f"Farmer_{instance.farmer.phone}", "TICKET_EVENT", desc)

@receiver(post_save, sender=BroadcastMessage)
def log_broadcast(sender, instance, created, **kwargs):
    if created:
        build_log(f"Officer_{instance.officer.name}", "BROADCAST_SENT", f"Sent SMS to {instance.recipient_count} recipients.")

@receiver(post_save, sender=Message)
def log_messages(sender, instance, created, **kwargs):
    if created:
        if instance.sender_type == 'ai':
            build_log("System_AI", "AI_INFERENCE", f"AI answered farmer in conversation {instance.conversation.id}.")
        elif instance.sender_type == 'officer':
            build_log(f"Officer_{instance.sender_type}", "SMS_SENT", f"Officer replied in conversation {instance.conversation.id}.")

from officers.models import Officer
from admin_panel.models import SystemSetting, LandingPageContent
from weather.models import WeatherAlert
from django.contrib.auth.signals import user_logged_in, user_login_failed

@receiver(post_save, sender=Officer)
def log_officer_save(sender, instance, created, **kwargs):
    if created:
        build_log(f"System", "OFFICER_CREATED", f"Officer {instance.name} created.")
    else:
        build_log(f"System", "OFFICER_UPDATED", f"Officer {instance.name} updated.")

@receiver(post_save, sender=SystemSetting)
def log_setting_save(sender, instance, created, **kwargs):
    build_log(f"Admin", "SETTING_CHANGED", f"Setting {instance.key} updated.")

@receiver(post_save, sender=WeatherAlert)
def log_weather_alert(sender, instance, created, **kwargs):
    if created:
        build_log(f"System_Weather", "WEATHER_ALERT_SENT", f"Weather alert {instance.alert_type} sent to {instance.farmer}.")

@receiver(post_save, sender=LandingPageContent)
def log_content_save(sender, instance, created, **kwargs):
    desc = f"Content {instance.title} created." if created else f"Content {instance.title} updated."
    build_log(f"Admin", "CONTENT_EDIT", desc)

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    build_log(user, "USER_LOGIN", f"User {user.username} logged in.")

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    build_log("Unknown", "LOGIN_FAILED", f"Failed login attempt for {credentials.get('username')}.")
