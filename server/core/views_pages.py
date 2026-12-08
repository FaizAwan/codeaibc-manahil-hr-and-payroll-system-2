"""Serves the HTML app pages (the browser then calls the JSON API with fetch)."""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect


@login_required
def page(request, name):
    """Renders app/<name>.html. Role and subscription are checked on the API side too."""
    if request.user.is_super_admin:
        return redirect("/super/")
    return render(request, f"app/{name}.html", {"user_role": request.user.role,
                                                 "tenant_name": request.tenant.name if request.tenant else ""})