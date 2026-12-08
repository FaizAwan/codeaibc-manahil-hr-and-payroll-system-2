"""Leave request CRUD, search and approval (AJAX / JSON)."""
import json
from datetime import date
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from accounts.decorators import api_login_required, roles_allowed
from .models import Leave, Employee
from .permissions import scope_by_employee, scope_employees


def _leave_json(l):
    return {
        "id": l.id, "employee_id": l.employee_id, "employee": l.employee.full_name,
        "start_date": l.start_date.isoformat(), "end_date": l.end_date.isoformat(),
        "days": l.days, "reason": l.reason, "status": l.status,
        "status_label": l.get_status_display(),
    }


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@api_login_required
@require_http_methods(["GET"])
def list_leaves(request):
    q = (request.GET.get("q") or "").strip()
    qs = scope_by_employee(request.user, Leave.objects.filter(tenant=request.tenant)
                           .select_related("employee"))
    if q:
        qs = qs.filter(Q(employee__full_name__icontains=q) | Q(reason__icontains=q)
                       | Q(status__icontains=q))
    return JsonResponse({"ok": True, "items": [_leave_json(l) for l in qs[:500]]})


@api_login_required
@require_http_methods(["POST"])
def create_leave(request):
    d = _body(request)
    # Employees apply for themselves; HR/manager can apply for someone in scope.
    base = scope_employees(request.user, Employee.objects.filter(tenant=request.tenant))
    emp_id = d.get("employee_id")
    emp = base.filter(id=emp_id).first() if emp_id else base.filter(user=request.user).first()
    if not emp:
        return JsonResponse({"ok": False, "error": "No employee profile found for you."}, status=400)
    try:
        start = date.fromisoformat(d.get("start_date") or "")
        end = date.fromisoformat(d.get("end_date") or "")
    except ValueError:
        return JsonResponse({"ok": False, "error": "Valid dates are required."}, status=400)
    if end < start:
        return JsonResponse({"ok": False, "error": "End date cannot be before start date."}, status=400)
    l = Leave.objects.create(tenant=request.tenant, employee=emp, start_date=start,
                             end_date=end, reason=(d.get("reason") or "").strip())
    return JsonResponse({"ok": True, "item": _leave_json(l)})


@api_login_required
@roles_allowed("hr", "manager")
@require_http_methods(["POST", "PUT"])
def update_leave(request, pk):
    l = Leave.objects.filter(tenant=request.tenant, id=pk).select_related("employee").first()
    if not l:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    d = _body(request)
    try:
        l.start_date = date.fromisoformat(d.get("start_date") or l.start_date.isoformat())
        l.end_date = date.fromisoformat(d.get("end_date") or l.end_date.isoformat())
    except ValueError:
        return JsonResponse({"ok": False, "error": "Valid dates are required."}, status=400)
    l.reason = (d.get("reason") or "").strip()
    if "status" in d and d["status"] in ("pending", "approved", "rejected"):
        l.status = d["status"]
    l.save()
    return JsonResponse({"ok": True, "item": _leave_json(l)})


@api_login_required
@roles_allowed("hr", "manager")
@require_http_methods(["POST", "DELETE"])
def delete_leave(request, pk):
    deleted, _ = Leave.objects.filter(tenant=request.tenant, id=pk).delete()
    if not deleted:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    return JsonResponse({"ok": True})