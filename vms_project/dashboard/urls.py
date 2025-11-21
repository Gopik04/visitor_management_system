# dashboard/urls.py
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('export/visitors/', views.export_visitors_csv, name='export_visitors'),

    path('visitors/', views.visitor_list, name='visitor_list'),
    path('visitors/status/<str:status>/', views.visitor_list_by_status, name='visitor_list_by_status'),

    # Department
    path('departments/', views.department_list, name='department_list'),
    path('departments/add/', views.department_add, name='department_add'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # JobRole
    path('jobroles/', views.jobrole_list, name='jobrole_list'),
    path('jobroles/add/', views.jobrole_add, name='jobrole_add'),
    path('jobroles/<int:pk>/edit/', views.jobrole_edit, name='jobrole_edit'),
    path('jobroles/<int:pk>/delete/', views.jobrole_delete, name='jobrole_delete'),

    # VisitType
    path('visittype/', views.visittype_list, name='visittype_list'),
    path('visittype/add/', views.visittype_add, name='visittype_add'),
    path('visittype/<int:pk>/edit/', views.visittype_edit, name='visittype_edit'),
    path('visittype/<int:pk>/delete/', views.visittype_delete, name='visittype_delete'),

    # MailTemplate
    path('mailtemplates/', views.mailtemplate_list, name='mailtemplate_list'),
    path('mailtemplates/add/', views.mailtemplate_add, name='mailtemplate_add'),
    path('mailtemplates/<int:pk>/edit/', views.mailtemplate_edit, name='mailtemplate_edit'),
    path('mailtemplates/<int:pk>/delete/', views.mailtemplate_delete, name='mailtemplate_delete'),

    # Employees
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.employee_add, name='employee_add'),
    path('employees/<int:pk>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),

    # Security users
    path('security-users/', views.security_user_list, name='security_user_list'),
    path('security-users/add/', views.security_user_add, name='security_user_add'),
    path('security-users/<int:pk>/edit/', views.security_user_edit, name='security_user_edit'),

    # AJAX
    path('employees/by-dept/<int:dept_id>/', views.employees_by_department, name='employees_by_department'),
]
