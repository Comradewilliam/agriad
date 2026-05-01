from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.OfficerLoginView.as_view(), name='officer_login'),
    path('dashboard/', views.officer_dashboard, name='officer_dashboard'),
    path('farmers/', views.farmer_directory, name='farmer_directory'),
    path('messaging/', views.messaging_alerts, name='officer_messaging'),
    path('kb/', views.content_manager, name='officer_content'),
    path('tickets/', views.ticket_management, name='officer_tickets'),
    path('tickets/<int:ticket_id>/claim/', views.ticket_claim, name='officer_ticket_claim'),
    path('tickets/<int:ticket_id>/resolve/', views.ticket_resolve, name='officer_ticket_resolve'),
    
    # Weather Rules
    path('weather/', views.weather_rules_list, name='weather_rules_list'),
    path('weather/add/', views.weather_rule_create, name='weather_rule_create'),
    path('weather/<int:pk>/edit/', views.weather_rule_update, name='weather_rule_update'),
    path('weather/<int:pk>/delete/', views.weather_rule_delete, name='weather_rule_delete'),

    # Field Visits and Farmer Support
    path('visits/', views.visit_calendar, name='officer_visit_calendar'),
    path('visits/add/', views.visit_create, name='officer_visit_create'),
    path('visits/record/', views.visit_record_create, name='officer_visit_record_create'),
    path('visits/<int:visit_id>/record/', views.visit_record_create, name='officer_visit_record_create_for_visit'),
    path('farmers/<int:farmer_id>/history/', views.farmer_support_history, name='officer_farmer_history'),
]
