from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('employee', 'Employee'),
        ('security', 'Security'),
        ('reception', 'Reception'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    # optional profile fields
    phone = models.CharField(max_length=20, blank=True, null=True)
    photo = models.ImageField(upload_to='users/', blank=True, null=True)

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser

    def is_employee(self):
        return self.role == 'employee'

    def is_security(self):
        return self.role == 'security' or self.role == 'reception'
