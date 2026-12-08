"""Helpers: login required for JSON APIs, and role checks."""
from functools import wraps
from django.http import JsonResponse


def api_login_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"ok": False, "error": "Please log in."}, status=401)
        if request.tenant is None and not request.user.is_super_admin:
            return JsonResponse({"ok": False, "error": "No tenant assigned."}, status=403)
        return view(request, *args, **kwargs)
    return wrapper


def roles_allowed(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                return JsonResponse({"ok": False, "error": "Permission denied for your role."}, status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator