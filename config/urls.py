"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('core.urls')),
    path('super-admin/', include('admin_panel.urls')),
    path('audit/', include('audit.urls')),
    path('admin/', admin.site.urls),
    path('farmer/', include('farmers.urls')),
    path('officer/', include('officers.urls')),
    path('msg/', include('messaging.urls')),
    path('ussd/', include('ussd.urls')),
    # Admin auth natively handled by /admin/ (Django superuser)
    # password resets are also handled via django native patterns usually imported via django.contrib.auth.urls
    path('accounts/', include('django.contrib.auth.urls')),
    path('i18n/', include('django.conf.urls.i18n')),
]
