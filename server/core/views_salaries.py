"""Salary slip CRUD + search (AJAX / JSON). net = days_worked * daily_rate - deductions."""
import json
from decimal import Decimal, InvalidOperation
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from accounts.decorators import api_login_required, roles_allowed
from .models import Salary, Employee
from .permissions import scope_by_employee, scope_employees


def _sal_json(s):
    return {
        "id": s.id, "employee_id": s.employee_id, "employee": s.employee.full_name,
        "month": s.month, "days_worked": str(s.days_worked),
        "daily_rate": str(s.daily_rate), "deductions": str(s.deductions),
        "net_pay": str(s.net_pay),
    }


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def _nums(d, old=None):
    try:
        days = Decimal(str(d.get("days_worked", old.days_worked if old else 0)))
        rate = Decimal(str(d.get("daily_rate", old.daily_rate if old else 0)))
        ded = Decimal(str(d.get("deductions", old.deductions if old else 0)))
    except InvalidOperation:
        raise ValueError("Days, rate and deductions must be numbers.")
    if days < 0 or rate < 0 or ded < 0:
        raise ValueError("Values cannot be negative.")
    return days, rate, ded


@api_login_required
@require_http_methods(["GET"])
def list_salaries(request):
    q = (request.GET.get("q") or "").strip()
    month = (request.GET.get("month") or "").strip()
    qs = scope_by_employee(request.user, Salary.objects.filter(tenant=request.tenant)
                           .select_related("employee"))
    if month:
        qs = qs.filter(month=month)
    if q:
        qs = qs.filter(Q(employee__full_name__icontains=q) | Q(month__icontains=q))
    return JsonResponse({"ok": True, "items": [_sal_json(s) for s in qs[:500]]})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST"])
def create_salary(request):
    d = _body(request)
    emp = Employee.objects.filter(tenant=request.tenant, id=d.get("employee_id")).first()
    month = (d.get("month") or "").strip()
    if not emp or len(month) != 7:
        return JsonResponse({"ok": False, "error": "Employee and month (YYYY-MM) are required."}, status=400)
    if Salary.objects.filter(tenant=request.tenant, employee=emp, month=month).exists():
        return JsonResponse({"ok": False, "error": "Salary slip for this month already exists."}, status=400)
    try:
        days, rate, ded = _nums(d)
    except ValueError as ex:
        return JsonResponse({"ok": False, "error": str(ex)}, status=400)
    s = Salary(tenant=request.tenant, employee=emp, month=month,
               days_worked=days, daily_rate=rate, deductions=ded)
    s.save()
    return JsonResponse({"ok": True, "item": _sal_json(s)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "PUT"])
def update_salary(request, pk):
    s = Salary.objects.filter(tenant=request.tenant, id=pk).select_related("employee").first()
    if not s:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    d = _body(request)
    try:
        s.days_worked, s.daily_rate, s.deductions = _nums(d, old=s)
    except ValueError as ex:
        return JsonResponse({"ok": False, "error": str(ex)}, status=400)
    if d.get("month"):
        s.month = d["month"]
    s.save()
    return JsonResponse({"ok": True, "item": _sal_json(s)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "DELETE"])
def delete_salary(request, pk):
    deleted, _ = Salary.objects.filter(tenant=request.tenant, id=pk).delete()
    if not deleted:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    return JsonResponse({"ok": True})