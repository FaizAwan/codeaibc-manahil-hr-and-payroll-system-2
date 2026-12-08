from django.urls import path
from . import payments_api

urlpatterns = [
    path("payments/submit/", payments_api.submit_payment),
]