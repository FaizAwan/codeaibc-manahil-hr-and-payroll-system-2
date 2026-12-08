from django.urls import path
from django.views.generic import RedirectView
from . import views_pages

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard_page", permanent=False)),
    path("dashboard/", views_pages.page, {"name": "dashboard"}, name="dashboard_page"),
    path("employees/", views_pages.page, {"name": "employees"}),
    path("departments/", views_pages.page, {"name": "departments"}),
    path("attendance/", views_pages.page, {"name": "attendance"}),
    path("leaves/", views_pages.page, {"name": "leaves"}),
    path("salaries/", views_pages.page, {"name": "salaries"}),
    path("report/", views_pages.page, {"name": "report"}),
    path("billing/", views_pages.page, {"name": "billing"}),
]