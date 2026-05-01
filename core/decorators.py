from django.contrib.auth.decorators import user_passes_test

def farmer_required(function=None, redirect_field_name='next', login_url='farmer_login_request'):
    """
    Decorator for views that checks that the user is logged in and is a farmer
    """
    actual_decorator = user_passes_test(
        lambda u: u.is_active and getattr(u, 'is_farmer', False),
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def officer_required(function=None, redirect_field_name='next', login_url='officer_login'):
    """
    Decorator for views that checks that the user is logged in and is an officer
    """
    actual_decorator = user_passes_test(
        lambda u: u.is_active and (getattr(u, 'is_officer', False) or u.is_superuser),
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator
