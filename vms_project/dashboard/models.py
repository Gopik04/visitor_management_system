# dashboard/models.py
from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name

class JobRole(models.Model):
    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='job_roles', null=True, blank=True)

    def __str__(self):
        return self.name if not self.department else f"{self.name} ({self.department.name})"

# dashboard/models.py  (update only the MailTemplate model)
class MailTemplate(models.Model):
    # temporary: allow nulls so migration doesn't require a one-off default
    key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    title = models.CharField(max_length=200, null=True, blank=True)
    subject = models.CharField(max_length=255)
    body = models.TextField(help_text="Use variables like {{visitor_name}}, {{otp_code}}")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        # show key/title even if null
        return f"{self.key or '(no key)'} - {self.title or '(no title)'}"



class Employee(models.Model):
    employee_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    job_role = models.ForeignKey(JobRole, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')

    def __str__(self):
        return self.name
