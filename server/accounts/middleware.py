"""Tenant isolation and subscription gating.

TenantMiddleware sets request.tenant from the logged-in user.
SubscriptionMiddleware blocks API calls from tenants whose plan is unpaid or expired.
"""
from django.http import JsonResponse


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        request.tenant = None
        if user and user.is_authenticated and not user.is_super_admin:
            request.tenant = user.tenant
        return self.get_response(request)


ALLOWED_WITHOUT_SUB = (
    "/api/auth/", "/api/contact", "/api/plans", "/api/payments/",
    "/api/tenant/status", "/login", "/signup", "/app/billing",
    "/super/", "/api/super/", "/admin/", "/static/",
)


class SubscriptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant = getattr(request, "tenant", None)
        path = request.path
        if tenant and not path.startswith(ALLOWED_WITHOUT_SUB):
            if not tenant.is_active or not tenant.has_valid_subscription():
                if path.startswith("/api/"):
                    return JsonResponse(
                        {"ok": False, "error": "Subscription unpaid or expired. Please renew.",
                         "blocked": True},
                        status=402,
                    )
                from django.shortcuts import redirect
                return redirect("/app/billing/")
        return self.get_response(request)