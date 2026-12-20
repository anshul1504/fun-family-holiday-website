import threading
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

log = logging.getLogger(__name__)

def _send(subject, text, html, to, reply_to=None, sender=None):
    def job():
        try:
            msg = EmailMultiAlternatives(subject, text, sender or settings.DEFAULT_FROM_EMAIL, to, reply_to=reply_to or [])
            msg.attach_alternative(html, 'text/html')
            msg.send()
        except Exception:
            log.exception('Email could not be sent: %s', subject)
    threading.Thread(target=job, daemon=True).start()

def _lines(enquiry):
    rows = []
    def add(label, value):
        if value:
            rows.append((label, value))
    add('Name', enquiry.name); add('Phone / WhatsApp', enquiry.phone); add('Email', enquiry.email)
    add('Package', enquiry.tour.name if enquiry.tour else '')
    add('Hotel', enquiry.hotel); add('City', enquiry.city)
    add('Preferred date' if not enquiry.hotel else 'Check-in', enquiry.departure.strftime('%d %b %Y') if enquiry.departure else '')
    add('Check-out', enquiry.checkout.strftime('%d %b %Y') if enquiry.checkout else '')
    add('Travellers', enquiry.travellers)
    return rows

def notify(enquiry, source, team='sales'):
    """Email the team about a new enquiry and send the customer a confirmation."""
    ctx = dict(enquiry=enquiry, source=source, rows=_lines(enquiry), site_url=settings.SITE_URL, phone=settings.CONTACT_PHONE,
               emails=settings.CONTACT_EMAILS, address=settings.BUSINESS_ADDRESS,
               wa_url='https://wa.me/' + ''.join(c for c in settings.WHATSAPP_NUMBER if c.isdigit()))
    team_to = [settings.CONTACT_EMAILS[team]]
    if team != 'info':
        team_to.append(settings.CONTACT_EMAILS['info'])
    _send(f'New enquiry · {source} · {enquiry.name}', render_to_string('emails/team.txt', ctx), render_to_string('emails/team.html', ctx),
          team_to, reply_to=[enquiry.email] if enquiry.email else None)
    if enquiry.email:
        _send('We have received your enquiry · Fun Family Holidays', render_to_string('emails/customer.txt', ctx),
              render_to_string('emails/customer.html', ctx), [enquiry.email], reply_to=[settings.CONTACT_EMAILS[team]])

def notify_feedback(t):
    body = f'New feedback is waiting for approval in the admin.\n\nName: {t.name}\nTrip: {t.trip}\nRating: {t.rating}/5\n\n{t.text}\n\n{settings.SITE_URL}/admin/trips/testimonial/'
    html = render_to_string('emails/team.html', dict(enquiry=None, source='Feedback awaiting approval', rows=[('Name', t.name), ('Trip', t.trip), ('Rating', f'{t.rating}/5')], note=t.text, site_url=settings.SITE_URL, admin_link=f'{settings.SITE_URL}/admin/trips/testimonial/'))
    _send(f'New feedback to approve · {t.name}', body, html, [settings.CONTACT_EMAILS['info']])
