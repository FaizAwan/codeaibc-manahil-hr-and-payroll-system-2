"""Super admin panel API: manage tenants, plans, payments (JSON)."""
import json
from functools import wraps
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from accounts.models import Tenant, Plan, Subscription, Payment


def super_only(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_super_admin:
            return JsonResponse({"ok": False, "error": "Super admin only."}, status=403)
        return view(request, *args, **kwargs)
    return wrapper


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def _tenant_json(t):
    sub = t.subscription
    return {
        "id": t.id, "name": t.name, "is_active": t.is_active,
        "users": t.users.count(), "employees": t.employees.count(),
        "sub_status": sub.status if sub else "none",
        "sub_end": sub.end_date.isoformat() if sub else "",
        "paid": t.has_valid_subscription(),
    }


@super_only
@require_http_methods(["GET"])
def list_tenants(request):
    q = (request.GET.get("q") or "").strip()
    qs = Tenant.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    return JsonResponse({"ok": True, "items": [_tenant_json(t) for t in qs]})


@super_only
@require_http_methods(["POST"])
def toggle_tenant(request, pk):
    t = Tenant.objects.filter(id=pk).first()
    if not t:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    t.is_active = not t.is_active
    t.save()
    return JsonResponse({"ok": True, "item": _tenant_json(t)})


@super_only
@require_http_methods(["GET"])
def list_plans(request):
    return JsonResponse({"ok": True, "items": [
        {"id": p.id, "name": p.name, "price_pkr": str(p.price_pkr),
         "duration_days": p.duration_days, "is_active": p.is_active}
        for p in Plan.objects.all()]})


@super_only
@require_http_methods(["POST", "PUT"])
def save_plan(request, pk=None):
    d = _body(request)
    p = Plan.objects.filter(id=pk).first() if pk else Plan()
    if pk and not p:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    p.name = (d.get("name") or "").strip()
    try:
        p.price_pkr = float(d.get("price_pkr") or 0)
        p.duration_days = int(d.get("duration_days") or 30)
    except ValueError:
        return JsonResponse({"ok": False, "error": "Price and days must be numbers."}, status=400)
    if not p.name:
        return JsonResponse({"ok": False, "error": "Name is required."}, status=400)
    p.is_active = bool(d.get("is_active", True))
    p.save()
    return JsonResponse({"ok": True})


@super_only
@require_http_methods(["GET"])
def list_payments(request):
    status = request.GET.get("status", "")
    qs = Payment.objects.select_related("tenant").all()
    if status:
        qs = qs.filter(status=status)
    return JsonResponse({"ok": True, "items": [{
        "id": p.id, "tenant": p.tenant.name, "amount_pkr": str(p.amount_pkr),
        "method": p.get_method_display(), "reference": p.reference,
        "status": p.status, "created": p.created_at.isoformat(),
    } for p in qs[:300]]})


@super_only
@require_http_methods(["POST"])
def approve_payment(request, pk):
    """Approve a payment (e.g. a bank transfer) and activate the tenant's subscription."""
    p = Payment.objects.filter(id=pk).select_related("subscription", "tenant").first()
    if not p:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    p.status = "approved"
    p.save()
    p.subscription.activate(days=p.subscription.plan.duration_days)
    return JsonResponse({"ok": True})


@super_only
@require_http_methods(["POST"])
def reject_payment(request, pk):
    Payment.objects.filter(id=pk).update(status="rejected")
    return JsonResponse({"ok": True})