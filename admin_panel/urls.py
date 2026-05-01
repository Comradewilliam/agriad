from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    # Officer CRUD
    path('officers/', views.officer_list, name='officer_list'),
    path('officers/create/', views.officer_create, name='officer_create'),
    path('officers/<int:pk>/edit/', views.officer_update, name='officer_update'),
    
    # Settings UI
    path('settings/', views.setting_list, name='setting_list'),
    path('settings/<int:pk>/edit/', views.setting_update, name='setting_update'),
    
    # Landing Page CMS
    path('landing-content/', views.landing_content_list, name='landing_content_list'),
    path('landing-content/create/', views.landing_content_create, name='landing_content_create'),
    path('landing-content/<int:pk>/edit/', views.landing_content_update, name='landing_content_update'),
    path('landing-content/<int:pk>/delete/', views.landing_content_delete, name='landing_content_delete'),
]
