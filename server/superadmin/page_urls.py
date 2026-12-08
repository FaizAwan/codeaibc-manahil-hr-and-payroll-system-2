from django.urls import path
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def panel(request):
    return render(request, "superadmin/panel.html")


urlpatterns = [
    path("", panel, name="super_panel"),
]