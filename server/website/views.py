import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ContactMessage


@require_POST
def contact(request):
    try:
        d = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Bad data."}, status=400)
    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip()
    message = (d.get("message") or "").strip()
    if not (name and email and message):
        return JsonResponse({"ok": False, "error": "Name, email and message are required."}, status=400)
    ContactMessage.objects.create(name=name, email=email, phone=(d.get("phone") or "").strip(),
                                  message=message)
    return JsonResponse({"ok": True})