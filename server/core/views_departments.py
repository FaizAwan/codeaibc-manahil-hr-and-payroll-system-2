"""Department CRUD + search (AJAX / JSON)."""
import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from accounts.decorators import api_login_required, roles_allowed
from accounts.models import User
from .models import Department


def _dept_json(d):
    return {
        "id": d.id, "name": d.name,
        "manager_id": d.manager_id,
        "manager": (d.manager.get_full_name() or d.manager.username) if d.manager else "",
        "employees": d.employees.count(),
    }


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@api_login_required
@require_http_methods(["GET"])
def list_departments(request):
    q = (request.GET.get("q") or "").strip()
    qs = Department.objects.filter(tenant=request.tenant).select_related("manager")
    if q:
        qs = qs.filter(name__icontains=q)
    return JsonResponse({"ok": True, "items": [_dept_json(d) for d in qs]})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST"])
def create_department(request):
    d = _body(request)
    name = (d.get("name") or "").strip()
    if not name:
        return JsonResponse({"ok": False, "error": "Name is required."}, status=400)
    if Department.objects.filter(tenant=request.tenant, name=name).exists():
        return JsonResponse({"ok": False, "error": "Department already exists."}, status=400)
    dept = Department(tenant=request.tenant, name=name)
    _set_manager(dept, d, request.tenant)
    dept.save()
    return JsonResponse({"ok": True, "item": _dept_json(dept)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "PUT"])
def update_department(request, pk):
    dept = Department.objects.filter(tenant=request.tenant, id=pk).first()
    if not dept:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    d = _body(request)
    name = (d.get("name") or "").strip()
    if not name:
        return JsonResponse({"ok": False, "error": "Name is required."}, status=400)
    dept.name = name
    _set_manager(dept, d, request.tenant)
    dept.save()
    return JsonResponse({"ok": True, "item": _dept_json(dept)})


@api_login_required
@roles_allowed("hr")
@require_http_methods(["POST", "DELETE"])
def delete_department(request, pk):
    deleted, _ = Department.objects.filter(tenant=request.tenant, id=pk).delete()
    if not deleted:
        return JsonResponse({"ok": False, "error": "Not found."}, status=404)
    return JsonResponse({"ok": True})


def _set_manager(dept, d, tenant):
    mid = d.get("manager_id")
    dept.manager = User.objects.filter(tenant=tenant, id=mid, role="manager").first() if mid else None