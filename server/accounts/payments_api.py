"""Billing: tenant submits a payment (JazzCash, EasyPaisa, card or bank transfer).

Online gateways (JazzCash / EasyPaisa / card) need merchant credentials and a
callback URL. This starter records the payment as 'pending' and the super admin
approves it; plug the gateway callback into `payment_callback` when you have
merchant accounts.
"""
import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings
from .models import Subscription, Payment, Plan
from .decorators import api_login_required, roles_allowed


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST"])
def submit_payment(request):
    try:
        d = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Bad data."}, status=400)
    method = d.get("method")
    if method not in dict(Payment.METHODS):
        return JsonResponse({"ok": False, "error": "Choose a valid payment method."}, status=400)
    sub = request.tenant.subscription
    if sub is None:
        plan, _ = Plan.objects.get_or_create(
            name="Business", defaults={"price_pkr": settings.PLAN_PRICE_PKR, "duration_days": 30})
        sub = Subscription.objects.create(tenant=request.tenant, plan=plan, end_date=request.tenant.created_at)
    p = Payment.objects.create(
        tenant=request.tenant, subscription=sub, amount_pkr=sub.plan.price_pkr,
        method=method, reference=(d.get("reference") or "").strip(), status="pending",
    )
    return JsonResponse({"ok": True, "payment_id": p.id,
                         "message": "Payment received. It will be activated after verification."})