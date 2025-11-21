from django.contrib import admin
from .models import VisitRequest, VisitType, OTP

admin.site.register(VisitType)
admin.site.register(VisitRequest)
admin.site.register(OTP)
