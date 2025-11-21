# dashboard/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from visitors.models import VisitRequest, VisitType
from accounts.models import User
from .models import Employee, Department, JobRole, MailTemplate
from django.http import HttpResponse, JsonResponse
import csv
from django import forms
from django.contrib.auth.hashers import make_password

def admin_required(user):
    return (user.is_authenticated and user.role == 'admin') or user.is_superuser

# -------------------
# DASHBOARD
# -------------------
@user_passes_test(admin_required)
def admin_dashboard(request):
    total = VisitRequest.objects.count()
    pending = VisitRequest.objects.filter(status__iexact='pending').count()
    approved = VisitRequest.objects.filter(status__iexact='approved').count()
    employees_count = Employee.objects.count()
    security_count = User.objects.filter(role__in=['security','reception']).count()

    ctx = {'total': total, 'pending': pending, 'approved': approved,
           'employees_count': employees_count, 'security_count': security_count}
    return render(request, 'dashboard/admin_dashboard.html', ctx)

def _get_who_name(visit):
    if getattr(visit, 'whom_to_meet_employee', None):
        return visit.whom_to_meet_employee.name
    if getattr(visit, 'whom_to_meet', None):
        try:
            return visit.whom_to_meet.get_full_name()
        except:
            return str(visit.whom_to_meet)
    return ''

@user_passes_test(admin_required)
def export_visitors_csv(request):
    visits = VisitRequest.objects.all().order_by('-visit_date')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=visitors.csv'
    writer = csv.writer(response)
    writer.writerow(['Name','Email','Phone','Visit Date','Visit Time','Whom To Meet','Status','Badge ID'])
    for v in visits:
        writer.writerow([v.full_name, v.email, v.phone, v.visit_date, v.visit_time, _get_who_name(v), v.status, v.badge_id or ''])
    return response

# Visitor lists
@user_passes_test(admin_required)
def visitor_list(request):
    visits = VisitRequest.objects.all().order_by('-visit_date')
    return render(request, 'dashboard/visitor_list.html', {'visits': visits, 'title': 'All Visitors'})

@user_passes_test(admin_required)
def visitor_list_by_status(request, status):
    visits = VisitRequest.objects.filter(status__iexact=status).order_by('-visit_date')
    title = f"{status.title()} Visitors"
    return render(request, 'dashboard/visitor_list.html', {'visits': visits, 'title': title})

# -------------------
# Employee CRUD
# -------------------
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        # removed 'designation' field per your request
        fields = ['employee_id','name','email','phone','department','job_role']

@user_passes_test(admin_required)
def employee_list(request):
    employees = Employee.objects.select_related('department','job_role').all()
    return render(request, 'dashboard/employee_list.html', {'employees': employees})

@user_passes_test(admin_required)
def employee_add(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'dashboard/employee_form.html', {'form': form, 'is_new': True})

@user_passes_test(admin_required)
def employee_edit(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=emp)
        if form.is_valid():
            form.save()
            return redirect('dashboard:employee_list')
    else:
        form = EmployeeForm(instance=emp)
    return render(request, 'dashboard/employee_form.html', {'form': form, 'is_new': False})

@user_passes_test(admin_required)
def employee_delete(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        emp.delete()
        return redirect('dashboard:employee_list')
    return render(request, 'dashboard/employee_delete_confirm.html', {'employee': emp})

# -------------------
# Departments CRUD
# -------------------
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']

@user_passes_test(admin_required)
def department_list(request):
    items = Department.objects.all()
    return render(request, 'dashboard/department_list.html', {'items': items})

@user_passes_test(admin_required)
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:department_list')
    else:
        form = DepartmentForm()
    return render(request, 'dashboard/department_form.html', {'form': form, 'is_new': True})

@user_passes_test(admin_required)
def department_edit(request, pk):
    item = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('dashboard:department_list')
    else:
        form = DepartmentForm(instance=item)
    return render(request, 'dashboard/department_form.html', {'form': form, 'is_new': False})

@user_passes_test(admin_required)
def department_delete(request, pk):
    item = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('dashboard:department_list')
    return render(request, 'dashboard/department_delete_confirm.html', {'item': item})

# -------------------
# JobRole CRUD - requires selecting Department when creating role
# -------------------
class JobRoleForm(forms.ModelForm):
    class Meta:
        model = JobRole
        fields = ['department','name']

@user_passes_test(admin_required)
def jobrole_list(request):
    items = JobRole.objects.select_related('department').all()
    return render(request, 'dashboard/jobrole_list.html', {'items': items})

@user_passes_test(admin_required)
def jobrole_add(request):
    if request.method == 'POST':
        form = JobRoleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:jobrole_list')
    else:
        form = JobRoleForm()
    return render(request, 'dashboard/jobrole_form.html', {'form': form, 'is_new': True})

@user_passes_test(admin_required)
def jobrole_edit(request, pk):
    item = get_object_or_404(JobRole, pk=pk)
    if request.method == 'POST':
        form = JobRoleForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('dashboard:jobrole_list')
    else:
        form = JobRoleForm(instance=item)
    return render(request, 'dashboard/jobrole_form.html', {'form': form, 'is_new': False})

@user_passes_test(admin_required)
def jobrole_delete(request, pk):
    item = get_object_or_404(JobRole, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('dashboard:jobrole_list')
    return render(request, 'dashboard/jobrole_delete_confirm.html', {'item': item})

# -------------------
# VisitType CRUD (in-dashboard)
# -------------------
class VisitTypeForm(forms.ModelForm):
    class Meta:
        model = VisitType
        fields = ['name']

@user_passes_test(admin_required)
def visittype_list(request):
    items = VisitType.objects.all()
    return render(request, 'dashboard/visittype_list.html', {'items': items})

@user_passes_test(admin_required)
def visittype_add(request):
    if request.method == 'POST':
        form = VisitTypeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:visittype_list')
    else:
        form = VisitTypeForm()
    return render(request, 'dashboard/visittype_form.html', {'form': form, 'is_new': True})

@user_passes_test(admin_required)
def visittype_edit(request, pk):
    item = get_object_or_404(VisitType, pk=pk)
    if request.method == 'POST':
        form = VisitTypeForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('dashboard:visittype_list')
    else:
        form = VisitTypeForm(instance=item)
    return render(request, 'dashboard/visittype_form.html', {'form': form, 'is_new': False})

@user_passes_test(admin_required)
def visittype_delete(request, pk):
    item = get_object_or_404(VisitType, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('dashboard:visittype_list')
    return render(request, 'dashboard/visittype_delete_confirm.html', {'item': item})

# -------------------
# MailTemplate CRUD (dashboard)
# -------------------
class MailTemplateForm(forms.ModelForm):
    class Meta:
        model = MailTemplate
        fields = ['key', 'title', 'subject', 'body']

@user_passes_test(admin_required)
def mailtemplate_list(request):
    items = MailTemplate.objects.all()
    return render(request, 'dashboard/mailtemplate_list.html', {'items': items})

@user_passes_test(admin_required)
def mailtemplate_add(request):
    if request.method == 'POST':
        form = MailTemplateForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:mailtemplate_list')
    else:
        form = MailTemplateForm()
    return render(request, 'dashboard/mailtemplate_form.html', {'form': form, 'is_new': True})

@user_passes_test(admin_required)
def mailtemplate_edit(request, pk):
    item = get_object_or_404(MailTemplate, pk=pk)
    if request.method == 'POST':
        form = MailTemplateForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('dashboard:mailtemplate_list')
    else:
        form = MailTemplateForm(instance=item)
    return render(request, 'dashboard/mailtemplate_form.html', {'form': form, 'is_new': False})

@user_passes_test(admin_required)
def mailtemplate_delete(request, pk):
    item = get_object_or_404(MailTemplate, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('dashboard:mailtemplate_list')
    return render(request, 'dashboard/mailtemplate_delete_confirm.html', {'item': item})

# -------------------
# Security user editing
# -------------------
class SecurityUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=False)
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name','password','role']

@user_passes_test(admin_required)
def security_user_list(request):
    users = User.objects.filter(role__in=['security','reception'])
    return render(request, 'dashboard/security_user_list.html', {'users': users})

@user_passes_test(admin_required)
def security_user_add(request):
    if request.method == 'POST':
        form = SecurityUserForm(request.POST)
        if form.is_valid():
            u = form.save(commit=False)
            if form.cleaned_data.get('password'):
                u.password = make_password(form.cleaned_data['password'])
            u.role = 'security'
            u.save()
            return redirect('dashboard:security_user_list')
    else:
        form = SecurityUserForm()
    return render(request, 'dashboard/security_user_form.html', {'form': form})

@user_passes_test(admin_required)
def security_user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = SecurityUserForm(request.POST, instance=user)
        if form.is_valid():
            u = form.save(commit=False)
            if form.cleaned_data.get('password'):
                u.password = make_password(form.cleaned_data['password'])
            u.save()
            return redirect('dashboard:security_user_list')
    else:
        form = SecurityUserForm(instance=user)
    return render(request, 'dashboard/security_user_form.html', {'form': form})

# -------------------
# AJAX: employees by department
# -------------------
def employees_by_department(request, dept_id):
    employees = Employee.objects.filter(department_id=dept_id).order_by('name')
    data = []
    for e in employees:
        data.append({
            'id': e.id,
            'name': e.name,
            'designation': e.job_role.name if e.job_role else '',
            'email': e.email or ''
        })
    return JsonResponse({'ok': True, 'employees': data})
