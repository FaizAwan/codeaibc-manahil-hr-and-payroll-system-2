"""Dashboard totals (AJAX / JSON) and the printable report data."""
from datetime import date
from decimal import Decimal
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from accounts.decorators import api_login_required
from .models import Employee, Department, Attendance, Leave, Salary
from .permissions import scope_employees, scope_by_employee


@api_login_required
@require_GET
def dashboard(request):
    t = request.tenant
    today = date.today()
    month_key = f"{today.year:04d}-{today.month:02d}"
    emps = scope_employees(request.user, Employee.objects.filter(tenant=t))
    att_today = scope_by_employee(request.user, Attendance.objects.filter(tenant=t, date=today))
    leaves_pending = scope_by_employee(request.user, Leave.objects.filter(tenant=t, status="pending"))
    sal_month = scope_by_employee(request.user, Salary.objects.filter(tenant=t, month=month_key))

    total_pay = sal_month.aggregate(s=Sum("net_pay"))["s"] or Decimal("0")
    data = {
        "ok": True,
        "month": month_key,
        "employees": emps.count(),
        "active_employees": emps.filter(is_active=True).count(),
        "departments": Department.objects.filter(tenant=t).count() if request.user.role == "hr" else
                       Department.objects.filter(tenant=t, manager=request.user).count(),
        "present_today": att_today.filter(status="present").count(),
        "absent_today": att_today.filter(status="absent").count(),
        "pending_leaves": leaves_pending.count(),
        "payroll_this_month": str(total_pay),
        "payroll_slips": sal_month.count(),
    }
    return JsonResponse(data)


@api_login_required
@require_GET
def report(request):
    """Rows for the printable monthly payroll report (rendered by js/report.js)."""
    month = (request.GET.get("month") or "").strip()
    qs = scope_by_employee(request.user, Salary.objects.filter(tenant=request.tenant)
                           .select_related("employee", "employee__department"))
    if month:
        qs = qs.filter(month=month)
    rows = [{
        "employee": s.employee.full_name,
        "department": s.employee.department.name if s.employee.department else "",
        "month": s.month, "days_worked": str(s.days_worked),
        "daily_rate": str(s.daily_rate), "deductions": str(s.deductions),
        "net_pay": str(s.net_pay),
    } for s in qs]
    total = sum((Decimal(r["net_pay"]) for r in rows), Decimal("0"))
    return JsonResponse({"ok": True, "rows": rows, "total": str(total)})