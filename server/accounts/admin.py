from django.contrib import admin
from .models import User, Tenant, Plan, Subscription, Payment

admin.site.register(User)
admin.site.register(Tenant)
admin.site.register(Plan)
admin.site.register(Subscription)
admin.site.register(Payment)