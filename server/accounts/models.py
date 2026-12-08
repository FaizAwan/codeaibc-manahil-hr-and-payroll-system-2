"""Tenants (businesses), plans, subscriptions, payments and the custom user."""
from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Tenant(models.Model):
    name = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    @property
    def subscription(self):
        return self.subscriptions.order_by("-end_date").first()

    def has_valid_subscription(self):
        sub = self.subscription
        return bool(sub and sub.status == "active" and sub.end_date >= timezone.now())


class Plan(models.Model):
    name = models.CharField(max_length=60, unique=True)
    price_pkr = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (PKR {self.price_pkr})"


class Subscription(models.Model):
    STATUS = [("pending", "Pending"), ("active", "Active"), ("expired", "Expired")]
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()

    def activate(self, days=None):
        days = days or self.plan.duration_days
        self.status = "active"
        self.start_date = timezone.now()
        self.end_date = timezone.now() + timedelta(days=days)
        self.save()


class Payment(models.Model):
    METHODS = [
        ("jazzcash", "JazzCash"),
        ("easypaisa", "EasyPaisa"),
        ("card", "Card"),
        ("bank", "Bank transfer"),
    ]
    STATUS = [("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected")]
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="payments")
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name="payments")
    amount_pkr = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHODS)
    reference = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)


class User(AbstractUser):
    ROLES = [
        ("super_admin", "Super admin"),
        ("hr", "HR officer"),
        ("manager", "Manager"),
        ("employee", "Employee"),
    ]
    tenant = models.ForeignKey(
        Tenant, on_delete=models.CASCADE, null=True, blank=True, related_name="users"
    )
    role = models.CharField(max_length=20, choices=ROLES, default="employee")

    @property
    def is_super_admin(self):
        return self.is_superuser or self.role == "super_admin"