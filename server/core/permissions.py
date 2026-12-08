"""Role rules: who can see which records.

hr       -> everything in their tenant
manager  -> employees of departments they manage + their own record
employee -> only their own record and their own leaves/salary
"""
from django.db.models import Q


def scope_employees(user, qs):
    if user.role == "hr":
        return qs
    if user.role == "manager":
        return qs.filter(Q(department__manager=user) | Q(user=user))
    return qs.filter(user=user)


def scope_by_employee(user, qs, field="employee"):
    if user.role == "hr":
        return qs
    if user.role == "manager":
        return qs.filter(Q(**{f"{field}__department__manager": user}) | Q(**{f"{field}__user": user}))
    return qs.filter(**{f"{field}__user": user})