# visitors/views.py
from django.core import signing
from django.core.signing import BadSignature, SignatureExpired
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .forms import VisitRequestForm
from .models import VisitRequest, OTP
from django.utils import timezone
from django.core.mail import send_mail
from datetime import timedelta
import random, string
import qrcode
from django.http import HttpResponseForbidden, Http404
from io import BytesIO
from django.core.files.base import ContentFile
import base64
import time
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from .utils import _save_photo_from_dataurl
from dashboard.utils.mail import send_mail_template
from .utils import make_approval_token
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.core.exceptions import PermissionDenied
from .utils import load_approval_token
from django.template.defaultfilters import date as _date, time as _time

def home(request):
    return render(request, 'visitors/index.html')


def _save_photo_from_dataurl(dataurl, name_prefix='visitor'):
    """
    Convert a data URL (base64) to a Django ContentFile suitable for saving to an ImageField.
    """
    format, imgstr = dataurl.split(';base64,')
    ext = format.split('/')[-1]
    data = ContentFile(base64.b64decode(imgstr), name=f'{name_prefix}_{int(time.time())}.{ext}')
    return data


# visitors/views.py (only visit_register function shown)
def visit_register(request):
    if request.method == 'POST':
        post = request.POST.copy()
        form = VisitRequestForm(post, request.FILES)
        no_employees = getattr(form, 'no_employees', False)

        if form.is_valid():
            visit = form.save(commit=False)
            visit.status = 'pending'

            photo_data = form.cleaned_data.get('photo')
            if photo_data and isinstance(photo_data, str) and photo_data.startswith('data:image'):
                try:
                    filename, content = _save_photo_from_dataurl(photo_data, name_prefix='visitor')
                    # Save to the model's ImageField without committing the model yet
                    visit.photo.save(filename, content, save=False)
                except Exception as e:
                    # optional: log error, but don't crash registration flow
                    # print("Photo save failed:", e)
                    pass

            # Save visit (whom_to_meet_employee or whom_to_meet should already be handled by the form)
            visit.save()

            # generate OTP
            code = ''.join(random.choices(string.digits, k=6))
            otp = OTP.objects.create(
                visit=visit,
                code=code,
                expires_at=timezone.now() + timedelta(minutes=5)
            )

            # keep OTP in session for dev convenience if DEBUG
            try:
                from django.conf import settings
                if getattr(settings, "DEBUG", False):
                    request.session['DEV_LAST_OTP'] = code
            except Exception:
                pass

            # Send OTP email using DB-backed mail template (key: 'otp_email')
            otp_context = {
                'visitor_name': getattr(visit, 'full_name', '') or getattr(visit, 'name', ''),
                'otp_code': code,
                'otp_minutes': 5,
                'visit_id': visit.id,
            }
            # this will raise MailTemplate.DoesNotExist if key missing — good to surface in dev
            try:
                send_mail_template('otp_email', visit.email, otp_context, request=request)
            except Exception as e:
                # optional: log or store error; we keep fail_silently behavior like before
                # print("OTP send error:", e)
                pass

            # NOTE: Approver notification block removed as requested.

            request.session['visit_id'] = visit.id
            return redirect('visitors:otp_validate')
        else:
            no_employees = getattr(form, 'no_employees', False)
            return render(request, 'visitors/register.html', {'form': form, 'no_employees': no_employees})
    else:
        form = VisitRequestForm()
        no_employees = getattr(form, 'no_employees', False)
    return render(request, 'visitors/register.html', {'form': form, 'no_employees': no_employees})

def otp_validate(request):
    """
    Page where visitor enters OTP. On successful validation:
      - set visit.status still 'pending' (unchanged)
      - send approver notification (with single secure link)
      - notify visitor (visitor_thanks) that request is pending
    """
    visit_id = request.session.get('visit_id')
    if not visit_id:
        return redirect('visitors:home')  # or where you want

    visit = get_object_or_404(VisitRequest, pk=visit_id)

    if request.method == 'POST':
        otp_code = request.POST.get('otp', '').strip()
        try:
            otp_obj = OTP.objects.filter(visit=visit, code=otp_code, expires_at__gt=timezone.now()).latest('pk')
        except OTP.DoesNotExist:
            return render(request, 'visitors/otp_validate.html', {'error': 'Invalid or expired OTP.'})

        # OTP valid: mark used (optional) and proceed
        otp_obj.delete()  # optional: remove it so it can't be reused
        # now send visitor a "thanks/pending" mail
        try:
            send_mail_template('visitor_thanks', visit.email, {
                'visitor_name': visit.full_name,
                'approver_name': (visit.whom_to_meet_employee.name if visit.whom_to_meet_employee else (getattr(visit.whom_to_meet,'get_full_name',lambda:'')[0] if visit.whom_to_meet else '')),
                'visit_date': visit.visit_date,
                'visit_time': visit.visit_time,
                'visit_id': visit.id,
            }, request=request)
        except Exception:
            pass

        # Now prepare approver notification (single link)
        approver_email = None
        approver_name = ''
        if getattr(visit, 'whom_to_meet_employee', None):
            approver_email = visit.whom_to_meet_employee.email
            approver_name = visit.whom_to_meet_employee.name
        elif getattr(visit, 'whom_to_meet', None):
            approver_email = visit.whom_to_meet.email
            approver_name = getattr(visit.whom_to_meet, 'get_full_name', lambda: str(visit.whom_to_meet))()

        if approver_email:
            # create a token that includes visit.uuid (string) and maybe a purpose
            token = make_approval_token({'visit': str(visit.uuid)})
            approve_url = request.build_absolute_uri(reverse('visitors:approve', args=[visit.uuid, token]))
            # send the approver_notification (single link)
            try:
                send_mail_template('approver_notify', approver_email, {
                    'approver_name': approver_name,
                    'visitor_name': visit.full_name,
                    'visitor_phone': visit.phone,
                    'visitor_email': visit.email,
                    'purpose': visit.purpose,
                    'visit_date': visit.visit_date,
                    'visit_time': visit.visit_time,
                    'approve_url': approve_url,   # we changed variable name to single link
                }, request=request)
            except Exception:
                pass

        # OTP validated and emails sent; continue to "please wait" or final page
        return render(request, 'visitors/otp_success.html', {'visit': visit})
    else:
        return render(request, 'visitors/otp_validate.html')
    
@require_http_methods(["GET", "POST"])
def approve(request, uuid, token):
    """
    Single endpoint used by approver link. Token must validate and contain expected visit uuid.
    GET: show details with Accept and Reject buttons (no auth required).
    POST: perform action (decision = 'accept' or 'reject') and send result mail to visitor.
    """
    # Validate token
    try:
        payload = load_approval_token(token)
    except Exception:
        raise Http404("Invalid or expired approval link.")

    if str(payload.get('visit')) != str(uuid):
        raise Http404("Invalid approval link.")

    visit = get_object_or_404(VisitRequest, uuid=uuid)

    # If already decided -> show a page indicating the final status
    if visit.status != 'pending':
        # show final status page
        return render(request, 'visitors/approve_already_done.html', {'visit': visit})

    if request.method == 'GET':
        # Render approval page with Accept and Reject form
        return render(request, 'visitors/approve_form.html', {
            'visit': visit,
            'token': token,
        })

    # POST: perform action
    action = request.POST.get('decision')  # 'accept' or 'reject'
    reason = request.POST.get('reason', '').strip()

    if action not in ('accept', 'reject'):
        return HttpResponseForbidden("Invalid action.")

    if action == 'accept':
        visit.status = 'approved'
        # generate badge id and QR (example)
        # ensure badge uniqueness as per your system
        visit.badge_id = visit.badge_id or f"BADGE-{visit.id:06d}"
        # (Optionally generate QR image and save to visit.qr_code)
        visit.save()

        # send approval_result to visitor
        try:
            send_mail_template('approval_result', visit.email, {
                'visitor_name': visit.full_name,
                'approver_name': payload.get('approver_name', ''),  # optional
                'visit_date': visit.visit_date,
                'visit_time': visit.visit_time,
                'status': 'approved',
                'badge_id': visit.badge_id,
            }, request=request)
        except Exception:
            pass

        return render(request, 'visitors/approve_done.html', {'visit': visit, 'action': 'approved'})

    else:  # reject
        visit.status = 'rejected'
        visit.save()
        try:
            send_mail_template('approval_result', visit.email, {
                'visitor_name': visit.full_name,
                'approver_name': payload.get('approver_name', ''),
                'visit_date': visit.visit_date,
                'visit_time': visit.visit_time,
                'status': 'rejected',
                'reason': reason,
            }, request=request)
        except Exception:
            pass
        return render(request, 'visitors/approve_done.html', {'visit': visit, 'action': 'rejected'})