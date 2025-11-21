# dashboard/utils/mail.py
from django.template import Template, Context
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.contrib.staticfiles.storage import staticfiles_storage

from dashboard.models import MailTemplate

def render_mail_template(key, context):
    mt = MailTemplate.objects.get(key=key)
    subject = Template(mt.subject).render(Context(context))
    body_html = Template(mt.body).render(Context(context))
    # create a plain text fallback by stripping tags (simple) or provide an explicit plain text field in DB
    # Here we create a minimal plain text fallback by removing some tags - for robust plaintext use a separate template
    import re
    text = re.sub(r'<[^>]+>', '', body_html)   # simple HTML->text fallback
    # also decode multiple spaces and line breaks
    text = re.sub(r'\s+\n', '\n', text)
    return subject, text.strip(), body_html

def send_mail_template(key, to_list, context, request=None, from_email=None, fail_silently=False):
    """
    Send a multipart email (plain text + html) rendered from DB MailTemplate.
    """
    if isinstance(to_list, str):
        to_list = [to_list]

    # add logo_url if request available (so templates can use {{ logo_url }})
    if request:
        try:
            logo_url = request.build_absolute_uri(staticfiles_storage.url('img/logo.png'))
        except Exception:
            logo_url = None
        if logo_url:
            context = dict(context, logo_url=logo_url)

    subject, plain_text, html_body = render_mail_template(key, context)

    from_email = from_email or getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com')

    msg = EmailMultiAlternatives(subject=subject, body=plain_text, from_email=from_email, to=to_list)
    msg.attach_alternative(html_body, "text/html")
    try:
        return msg.send(fail_silently=fail_silently)
    except Exception:
        if not fail_silently:
            raise
        return 0
