from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection
import redis
from django.conf import settings

def landing_page(request):
    return render(request, 'core/landing.html')

def health_check(request):
    health_status = {
        "status": "ok",
        "database": "ok",
        "redis": "ok"
    }
    
    # Check DB
    try:
        connection.ensure_connection()
    except Exception as e:
        health_status["database"] = "error"
        health_status["status"] = "error"
    
    # Check Redis
    try:
        r = redis.from_url(settings.CELERY_BROKER_URL)
        r.ping()
    except Exception as e:
        health_status["redis"] = "error"
        health_status["status"] = "error"
        
    status_code = 200 if health_status["status"] == "ok" else 503
    return JsonResponse(health_status, status=status_code)

from django.shortcuts import redirect
from django.utils.translation import activate
from django.conf import settings

def set_language(request):
    next_url = request.POST.get('next', '/')
    language = request.POST.get('language')
    if language and language in [lang[0] for lang in settings.LANGUAGES]:
        activate(language)
        request.session[settings.LANGUAGE_COOKIE_NAME] = language
    return redirect(next_url)
