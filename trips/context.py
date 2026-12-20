from . import conf


def site(request):
    from .models import Testimonial, Tour, Hotel
    c = conf.site()
    reviews = list(Testimonial.objects.filter(approved=True).values('name', 'trip', 'rating', 'text')[:6])
    return {'wa_url': f"https://wa.me/{c['whatsapp']}", 'site_url': c['site_url'], 'phone': c['phone'], 'phone_tel': c['phone_tel'],
            'emails': c['emails'], 'google_url': c['google_url'], 'address': c['address'], 'reviews': reviews,
            'google_rating': c['google_rating'], 'google_count': c['google_count'], 'years': c['years'], 'clients': c['clients'],
            'tour_count': Tour.live.count(), 'hotel_count': Hotel.objects.filter(active=True).count()}
