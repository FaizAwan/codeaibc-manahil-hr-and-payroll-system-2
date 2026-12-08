from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("website.urls")),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("core.urls")),
    path("api/super/", include("superadmin.urls")),
    path("app/", include("core.page_urls")),
    path("super/", include("superadmin.page_urls")),
    path("", include("website.page_urls")),
]