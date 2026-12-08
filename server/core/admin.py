from django.contrib import admin
from .models import Department, Employee, Attendance, Leave, Salary

for m in (Department, Employee, Attendance, Leave, Salary):
    admin.site.register(m)