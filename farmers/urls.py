from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.farmer_login_request, name='farmer_login_request'),
    path('verify-otp/', views.farmer_verify_otp, name='farmer_verify_otp'),
    path('dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('register/', views.farmer_register, name='farmer_register'),
    path('profile/', views.farmer_profile, name='farmer_profile'),
    path('history/', views.advisory_history, name='advisory_history'),
    path('chat/', views.ai_chat_farmer, name='ai_chat_farmer'),
    path('chat/<int:conversation_id>/', views.ai_chat_farmer, name='ai_chat_farmer_thread'),
    path('api/chat/history/', views.api_farmer_chat_history, name='api_farmer_chat_history'),
    path('api/chat/send/', views.api_farmer_chat_send, name='api_farmer_chat_send'),
    path('ajax/load-villages/', views.load_villages, name='ajax_load_villages'),
]
