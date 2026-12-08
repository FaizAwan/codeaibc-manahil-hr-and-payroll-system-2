"""Sign up, login, logout and current-user API (JSON)."""
import json
from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.conf import settings
from .models import Tenant, Plan, Subscription, Payment, User


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@require_POST
@transaction.atomic
def signup(request):
    d = _body(request)
    biz = (d.get("business_name") or "").strip()
    name = (d.get("full_name") or "").strip()
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    if not (biz and name and email and password):
        return JsonResponse({"ok": False, "error": "All fields are required."}, status=400)
    if User.objects.filter(username=email).exists():
        return JsonResponse({"ok": False, "error": "This email is already registered."}, status=400)
    try:
        validate_password(password)
    except ValidationError as e:
        return JsonResponse({"ok": False, "error": " ".join(e.messages)}, status=400)

    tenant = Tenant.objects.create(name=biz)
    plan, _ = Plan.objects.get_or_create(
        name="Business", defaults={"price_pkr": settings.PLAN_PRICE_PKR, "duration_days": 30}
    )
    Subscription.objects.create(tenant=tenant, plan=plan, status="pending",
                                end_date=__import__("django.utils.timezone", fromlist=["now"]).now())
    # The first account of a workspace is the HR officer (owner).
    user = User.objects.create_user(username=email, email=email, password=password,
                                    first_name=name, tenant=tenant, role="hr")
    login(request, user)
    return JsonResponse({"ok": True, "redirect": "/app/billing/"})


@require_POST
def login_view(request):
    d = _body(request)
    user = authenticate(request, username=(d.get("username") or "").strip().lower(),
                        password=d.get("password") or "")
    if user is None:
        return JsonResponse({"ok": False, "error": "Wrong username or password."}, status=400)
    login(request, user)
    if user.is_super_admin:
        return JsonResponse({"ok": True, "redirect": "/super/"})
    return JsonResponse({"ok": True, "redirect": "/app/dashboard/"})


@require_POST
def logout_view(request):
    logout(request)
    return JsonResponse({"ok": True, "redirect": "/login.html"})


@ensure_csrf_cookie
def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Not logged in."}, status=401)
    u = request.user
    return JsonResponse({
        "ok": True,
        "id": u.id,
        "name": u.get_full_name() or u.username,
        "email": u.email,
        "role": u.role,
        "tenant": u.tenant.name if u.tenant else None,
        "is_super_admin": u.is_super_admin,
    })