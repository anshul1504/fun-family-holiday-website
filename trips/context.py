from . import conf


def site(request):
    from .models import Testimonial, Tour, Hotel, TravelStyle, PaymentPolicy, CustomPage, SiteSetting
    ss = SiteSetting.load()
    c = conf.site()
    reviews = list(Testimonial.objects.filter(approved=True).values('name', 'trip', 'rating', 'text')[:6])
    return {'wa_url': f"https://wa.me/{c['whatsapp']}", 'site_url': c['site_url'], 'phone': c['phone'], 'phone_tel': c['phone_tel'],
            'emails': c['emails'], 'google_url': c['google_url'], 'address': c['address'], 'reviews': reviews,
            'google_rating': c['google_rating'], 'google_count': c['google_count'], 'years': c['years'], 'clients': c['clients'],
            'travel_styles': TravelStyle.objects.filter(active=True), 'policy': PaymentPolicy.load(), 'footer_pages': CustomPage.objects.filter(published=True, show_in_footer=True),
            'social': [(k, getattr(ss, a), i) for k, a, i in (('Facebook','facebook','facebook'),('Instagram','instagram','instagram'),('YouTube','youtube','youtube'),('X','twitter','twitter-x'),('LinkedIn','linkedin','linkedin')) if getattr(ss, a)],
            'business_hours': ss.business_hours, 'footer_tagline': ss.footer_tagline,
            'logo_url': ss.logo.url if ss.logo else '/static/brand-light.png', 'footer_logo_url': ss.footer_logo.url if ss.footer_logo else '/static/dark.png',
            'tour_count': Tour.live.count(), 'hotel_count': Hotel.objects.filter(active=True).count()}
