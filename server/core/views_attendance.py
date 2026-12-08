"""Attendance CRUD + search (AJAX / JSON)."""
import json
from datetime import date
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from accounts.decorators import api_login_required, roles_allowed
from .models import Attendance, Employee
from .permissions import scope_by_employee, scope_employees


def _att_json(a):
    return {
        "id": a.id, "employee_id": a.employee_id, "employee": a.employee.full_name,
        "date": a.date.isoformat(), "status": a.status,
        "status_label": a.get_status_display(),
    }


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@api_login_required
@require_http_methods(["GET"])
def list_attendance(request):
    q = (request.GET.get("q") or "").strip()
    month = (request.GET.get("month") or "").strip()  # YYYY-MM
    qs = scope_by_employee(request.user, Attendance.objects.filter(tenant=request.tenant)
                           .select_related("employee"))
    if month:
        y, m = month.split("-")
        qs = qs.filter(date__year=int(y), date__month=int(m))
    if q:
        qs = qs.filter(Q(employee__full_name__icontains=q) | Q(status__icontains=q))
    return JsonResponse({"ok": True, "items": [_att_json(a) for a in qs[:500]]})


@api_login_required
@roles_allowed("hr", "manager")
@require_http_methods(["POST"])
def create_attendance(request):
    d = _body(request)
    emp = scope_employees(request.user, Employee.objects.filter(tenant=request.tenant))\
        .filter(id=d.get("employee_id")).first()
    if not emp:
        return JsonResponse({"ok": False, "error": "Employee not found."}, status=400)
    try:
        day = date.fromisoformat(d.get("date") or "")
    except ValueError:
        return JsonResponse({"ok": False, "error": "Valid date is required."}, status=400)
    status = d.get("status") or "present"
    if Attendance.objects.filter(tenant=request.tenant, employee=emp, date=day).exists():
        return JsonResponse({"ok": False, "error": "Attendance for this day already exists."}, status=400)
    a = Attendance.objects.create(tenant=request.tenant, employee=emp, date=day, status=status)
    return JsonResponse({"ok": True, "item": _att_json(a)})


@api_login_required
@roles_allowed("hr", "manager")
@require_http_methods(["POST", "PUT"])
def update_attendance(request, pk):
    a = Attendance.objects.filter(tenant=request.tenant, id=pk).select_related("employee").first()
    if not a:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    d = _body(request)
    try:
        a.date = date.fromisoformat(d.get("date") or a.date.isoformat())
    except ValueError:
        return JsonResponse({"ok": False, "error": "Valid date is required."}, status=400)
    a.status = d.get("status") or a.status
    a.save()
    return JsonResponse({"ok": True, "item": _att_json(a)})


@api_login_required
@roles_allowed("hr", "manager")
@require_http_methods(["POST", "DELETE"])
def delete_attendance(request, pk):
    deleted, _ = Attendance.objects.filter(tenant=request.tenant, id=pk).delete()
    if not deleted:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    return JsonResponse({"ok": True})