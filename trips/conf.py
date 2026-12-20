from django.conf import settings
from .models import SiteSetting


def site():
    """Website settings edited in the admin, falling back to settings.py defaults."""
    try:
        s = SiteSetting.load()
    except Exception:  # table not migrated yet
        s = SiteSetting()
    return dict(phone=s.phone, phone_tel=''.join(c for c in s.phone if c.isdigit() or c == '+'),
                whatsapp=''.join(c for c in s.whatsapp if c.isdigit()),
                emails={'info': s.email_info, 'contact': s.email_contact, 'sales': s.email_sales},
                address=s.address, google_url=s.google_url, google_rating=s.google_rating,
                google_count=s.google_review_count, years=s.years, clients=s.clients, site_url=settings.SITE_URL)
