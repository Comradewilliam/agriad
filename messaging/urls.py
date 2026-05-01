from django.urls import path
from . import views

urlpatterns = [
    path('sms/callback/', views.inbound_sms_webhook, name='sms_webhook'),
    path('sms/delivery/', views.delivery_receipt_webhook, name='delivery_webhook'),
]
