from django.contrib import admin
from .models import WeatherRule, WeatherAlert

@admin.register(WeatherRule)
class WeatherRuleAdmin(admin.ModelAdmin):
    list_display = ('weather_condition', 'crop', 'operator', 'threshold_value', 'threshold_string')
    list_filter = ('crop', 'weather_condition', 'operator')
    search_fields = ('message_template',)

@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'alert_type', 'sent_timestamp')
    list_filter = ('alert_type', 'sent_timestamp')
    search_fields = ('farmer__full_name', 'farmer__phone')
    readonly_fields = ('farmer', 'alert_type', 'message', 'weather_data')
