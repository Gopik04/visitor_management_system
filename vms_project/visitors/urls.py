from django.urls import path
from . import views

app_name = 'visitors'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.visit_register, name='visit_register'),
    path('otp/', views.otp_validate, name='otp_validate'),
    #path('approve/<int:visit_id>/<str:action>/', views.approve_reject, name='approve'),
    path('approve/<uuid:uuid>/<str:token>/', views.approve, name='approve'),
]
