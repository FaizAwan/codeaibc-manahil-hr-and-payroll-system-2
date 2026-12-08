"""Business data. EVERY model has a tenant foreign key (multi-tenant isolation)."""
from decimal import Decimal
from django.conf import settings
from django.db import models
from accounts.models import Tenant


class Department(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=120)
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="managed_departments")

    class Meta:
        unique_together = ("tenant", "name")

    def __str__(self):
        return self.name


class Employee(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="employees")
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="employee")
    code = models.CharField(max_length=30)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    designation = models.CharField(max_length=120, blank=True)
    department = models.ForeignKey(Department, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="employees")
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    joined_on = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("tenant", "code")
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Attendance(models.Model):
    STATUS = [("present", "Present"), ("absent", "Absent"), ("leave", "On leave"), ("half", "Half day")]
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="attendance")
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default="present")

    class Meta:
        unique_together = ("tenant", "employee", "date")
        ordering = ["-date"]


class Leave(models.Model):
    STATUS = [("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected")]
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="leaves")
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leaves")
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def days(self):
        return (self.end_date - self.start_date).days + 1


class Salary(models.Model):
    """Monthly salary slip.

    net_pay = days_worked * daily_rate - deductions
    """
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="salaries")
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="salaries")
    month = models.CharField(max_length=7, help_text="YYYY-MM")
    days_worked = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0"))
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    net_pay = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))

    class Meta:
        unique_together = ("tenant", "employee", "month")
        ordering = ["-month", "employee__full_name"]

    def compute(self):
        self.net_pay = (Decimal(self.days_worked) * Decimal(self.daily_rate)) - Decimal(self.deductions)
        return self.net_pay

    def save(self, *args, **kwargs):
        self.compute()
        super().save(*args, **kwargs)