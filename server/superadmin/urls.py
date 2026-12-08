from django.urls import path
from . import views

urlpatterns = [
    path("tenants/", views.list_tenants),
    path("tenants/<int:pk>/toggle/", views.toggle_tenant),
    path("plans/", views.list_plans),
    path("plans/save/", views.save_plan),
    path("plans/<int:pk>/save/", views.save_plan),
    path("payments/", views.list_payments),
    path("payments/<int:pk>/approve/", views.approve_payment),
    path("payments/<int:pk>/reject/", views.reject_payment),
]