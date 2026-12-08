"""Employee CRUD + search (AJAX / JSON)."""
import json
from decimal import Decimal, InvalidOperation
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from accounts.decorators import api_login_required, roles_allowed
from .models import Employee, Department
from .permissions import scope_employees


def _emp_json(e):
    return {
        "id": e.id, "code": e.code, "full_name": e.full_name, "email": e.email,
        "phone": e.phone, "designation": e.designation,
        "department_id": e.department_id,
        "department": e.department.name if e.department else "",
        "daily_rate": str(e.daily_rate),
        "joined_on": e.joined_on.isoformat() if e.joined_on else "",
        "is_active": e.is_active,
    }


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def _apply(e, d, tenant):
    e.code = (d.get("code") or e.code or "").strip()
    e.full_name = (d.get("full_name") or "").strip()
    e.email = (d.get("email") or "").strip()
    e.phone = (d.get("phone") or "").strip()
    e.designation = (d.get("designation") or "").strip()
    try:
        e.daily_rate = Decimal(str(d.get("daily_rate") or "0"))
    except InvalidOperation:
        raise ValueError("Daily rate must be a number.")
    dept_id = d.get("department_id")
    e.department = Department.objects.filter(tenant=tenant, id=dept_id).first() if dept_id else None
    e.joined_on = d.get("joined_on") or None
    e.is_active = bool(d.get("is_active", True))


@api_login_required
@require_http_methods(["GET"])
def list_employees(request):
    q = (request.GET.get("q") or "").strip()
    qs = scope_employees(request.user, Employee.objects.filter(tenant=request.tenant)
                         .select_related("department"))
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(full_name__icontains=q) | Q(code__icontains=q) | Q(email__icontains=q)
                       | Q(designation__icontains=q))
    return JsonResponse({"ok": True, "items": [_emp_json(e) for e in qs[:500]]})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST"])
def create_employee(request):
    d = _body(request)
    e = Employee(tenant=request.tenant)
    try:
        _apply(e, d, request.tenant)
    except ValueError as ex:
        return JsonResponse({"ok": False, "error": str(ex)}, status=400)
    if not (e.code and e.full_name):
        return JsonResponse({"ok": False, "error": "Code and full name are required."}, status=400)
    if Employee.objects.filter(tenant=request.tenant, code=e.code).exists():
        return JsonResponse({"ok": False, "error": "Employee code already exists."}, status=400)
    e.save()
    return JsonResponse({"ok": True, "item": _emp_json(e)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "PUT"])
def update_employee(request, pk):
    e = Employee.objects.filter(tenant=request.tenant, id=pk).first()
    if not e:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    d = _body(request)
    try:
        _apply(e, d, request.tenant)
    except ValueError as ex:
        return JsonResponse({"ok": False, "error": str(ex)}, status=400)
    e.save()
    return JsonResponse({"ok": True, "item": _emp_json(e)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "DELETE"])
def delete_employee(request, pk):
    deleted, _ = Employee.objects.filter(tenant=request.tenant, id=pk).delete()
    if not deleted:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    return JsonResponse({"ok": True})