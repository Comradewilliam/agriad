from django.utils import translation
from django.conf import settings

class UserLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            language = None
            if hasattr(request.user, 'farmer_profile') and request.user.farmer_profile:
                language = request.user.farmer_profile.language_preference
            # If you add language preference to Officer in the future, handle it here
            
            if language:
                translation.activate(language)
                request.session[settings.LANGUAGE_COOKIE_NAME] = language

        response = self.get_response(request)
        return response
