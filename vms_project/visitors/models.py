# visitors/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

class VisitType(models.Model):
    name = models.CharField(max_length=120)
    def __str__(self): return self.name

class VisitRequest(models.Model):
    STATUS = (
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected'),
        ('checked_in','Checked In'),
        ('checked_out','Checked Out'),
    )
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    visit_type = models.ForeignKey(VisitType, on_delete=models.SET_NULL, null=True)
    visit_date = models.DateField()
    visit_time = models.TimeField()
    # existing field linking to User (keep, do not delete to avoid migration pain)
    whom_to_meet = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='meetings')
    # NEW: link to Employee model in dashboard app (optional)
    whom_to_meet_employee = models.ForeignKey('dashboard.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='meetings_employee')

    purpose = models.TextField(blank=True)
    photo = models.ImageField(upload_to='visitors/photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    badge_id = models.CharField(max_length=50, blank=True, null=True)
    qr_code = models.ImageField(upload_to='visitors/qrcodes/', blank=True, null=True)

    def __str__(self):
        return f"{self.full_name} - {self.visit_date}"

class OTP(models.Model):
    visit = models.ForeignKey(VisitRequest, on_delete=models.CASCADE, related_name='otps')
    code = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_valid(self):
        return timezone.now() <= self.expires_at
