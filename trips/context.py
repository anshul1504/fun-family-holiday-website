from django.conf import settings

def site(request):
    from .models import Testimonial
    reviews = list(Testimonial.objects.filter(approved=True).values('name', 'trip', 'rating', 'text')[:6])
    number = ''.join(c for c in settings.WHATSAPP_NUMBER if c.isdigit())
    return {'wa_url': f'https://wa.me/{number}', 'site_url': settings.SITE_URL, 'phone': settings.CONTACT_PHONE,
            'phone_tel': ''.join(c for c in settings.CONTACT_PHONE if c.isdigit() or c == '+'),
            'emails': settings.CONTACT_EMAILS, 'google_url': settings.GOOGLE_PROFILE_URL, 'address': settings.BUSINESS_ADDRESS, 'reviews': reviews, 'google_rating': settings.GOOGLE_RATING, 'google_count': settings.GOOGLE_REVIEW_COUNT}
