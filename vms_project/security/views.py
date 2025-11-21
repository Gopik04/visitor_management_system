from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from visitors.models import VisitRequest
from django.http import JsonResponse
from django.urls import reverse
from django.core.mail import send_mail
import json
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

def security_required(user):
    return (user.is_authenticated and user.role in ('security','reception')) or user.is_superuser

@login_required
@user_passes_test(security_required)
def security_dashboard(request):
    today = timezone.now().date()
    todays = VisitRequest.objects.filter(visit_date=today)
    counts = {
        'total': todays.count(),
        'checked_in': todays.filter(status='checked_in').count(),
        'awaiting': todays.filter(status='approved').count(),
    }
    return render(request, 'security/dashboard.html', {'counts':counts, 'todays':todays})

@login_required
@user_passes_test(security_required)
def scan_qr(request):
    return render(request, 'security/scan_qr.html')

@csrf_exempt
@login_required
@user_passes_test(security_required)
def verify_qr(request):
    try:
        data = json.loads(request.body)
        uuid = data.get('uuid')
    except:
        return JsonResponse({'ok': False, 'error': 'invalid json'})
    visit = VisitRequest.objects.filter(uuid=uuid).first()
    if not visit:
        return JsonResponse({'ok': False})
    return JsonResponse({'ok': True, 'redirect': reverse('security:badge_detail', args=[visit.id])})

@login_required
@user_passes_test(security_required)
def badge_lookup(request):
    visit = None
    if request.method == 'POST':
        badge_id = request.POST.get('badge_id')
        visit = VisitRequest.objects.filter(badge_id=badge_id).first()
    return render(request, 'security/badge_lookup.html', {'visit': visit})

@login_required
@user_passes_test(security_required)
def badge_detail(request, visit_id):
    visit = get_object_or_404(VisitRequest, id=visit_id)
    return render(request, 'security/badge_detail.html', {'visit': visit})

@login_required
@user_passes_test(security_required)
def checkin(request, visit_id):
    visit = get_object_or_404(VisitRequest, id=visit_id)
    visit.status = 'checked_in'
    visit.save()
    send_mail('Checked In', 'You have been checked in.', None, [visit.email], fail_silently=True)
    return redirect('security:security_dashboard')

@login_required
@user_passes_test(security_required)
def checkout(request, visit_id):
    visit = get_object_or_404(VisitRequest, id=visit_id)
    visit.status = 'checked_out'
    visit.save()
    send_mail('Checked Out', 'Thanks for visiting.', None, [visit.email], fail_silently=True)
    return redirect('security:security_dashboard')
