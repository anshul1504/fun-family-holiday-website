import json
from pathlib import Path
from django.db import migrations

BASE = Path(__file__).resolve().parent.parent

STYLES = [
 ('beach', 'Beach escapes', 'water', 'places/u15.webp', 'Maldives lagoon', 'serene-bali kandooma-maldives goa-beach-break andaman-islands krabi-phuket pattaya-bangkok phu-quoc-island mauritius-beach-escape vietnam-coast philippines-island-hopping puri-by-the-sea scenic-sri-lanka'),
 ('mountains', 'Mountains', 'snow', 'places/25.webp', 'Snow-covered Himalayan peak', 'winter-in-spiti shimla-manali kashmir-valley sikkim-darjeeling gems-of-nepal almaty-getaway georgia-from-tbilisi'),
 ('heritage', 'Heritage trips', 'bank', 'places/u22.webp', 'Traditional streets of Kyoto', 'royal-rajasthan ayodhya-varanasi gujarat-heritage-gir puri-by-the-sea japan-by-rail scenic-sri-lanka georgia-from-tbilisi'),
 ('city', 'City breaks', 'buildings', 'places/u0.webp', 'Dubai skyline', 'singapore-skyline dubai-marina-downtown dubai-abu-dhabi hong-kong-macau discover-baku japan-by-rail pattaya-bangkok'),
 ('wildlife', 'Nature & wildlife', 'tree', 'experiences/17-1.webp', 'Lion at Gir', 'gujarat-heritage-gir kerala-hills-backwaters phu-quoc-island goa-beach-break philippines-island-hopping almaty-getaway'),
]

VALUES = [
 ('map', 'Personalised planning', 'Tell us who is coming, where you would like to go and your budget. We suggest a route that fits, whether it is a trip for two or a group holiday.'),
 ('house-heart', 'Comfortable stays', '3-star and 4-star hotels, family rooms and fewer hotel changes for multigenerational trips.'),
 ('chat-heart', 'Clear communication', 'We explain what your quote covers, payment dates and cancellation terms before you confirm anything.'),
 ('headset', 'Support when it matters', 'Reach us by phone, WhatsApp or email before and during your holiday.'),
]
STEPS = [
 ('Share your plans', 'Start with dates, your departure city and a few ideas. It is fine if you are still choosing a destination.', 'Explore holidays ↗', '/tours/'),
 ('Shape the itinerary', 'Compare hotels and activities. Tell us where you would like more time or which stops to swap.', 'Browse hotels ↗', '/hotels/'),
 ('Review your quote', 'Go through inclusions and payment dates with us before you confirm your arrangements.', 'Payment policy ↗', '/payment-policy/'),
]
PAY = [('25%', 'Advance payment at the time of blocking.'), ('50%', 'Payment required one month before arrival.'), ('100%', 'Full payment required 15 days before arrival.')]


def seed(apps, schema_editor):
    Tour = apps.get_model('trips', 'Tour'); TourDay = apps.get_model('trips', 'TourDay'); TourEvent = apps.get_model('trips', 'TourEvent')
    TourPhoto = apps.get_model('trips', 'TourPhoto'); DestinationGuide = apps.get_model('trips', 'DestinationGuide')
    TravelStyle = apps.get_model('trips', 'TravelStyle'); AboutPage = apps.get_model('trips', 'AboutPage'); AboutValue = apps.get_model('trips', 'AboutValue')
    AboutStep = apps.get_model('trips', 'AboutStep'); PaymentPolicy = apps.get_model('trips', 'PaymentPolicy'); PaymentStep = apps.get_model('trips', 'PaymentStep')
    places = json.loads((BASE / 'places.json').read_text(encoding='utf8'))
    import sys
    sys.path.insert(0, str(BASE.parent))
    from trips.guides import G
    j = lambda v: '\n'.join(v or [])
    for t in Tour.objects.all():
        d = places.get(t.slug)
        if not d:
            continue
        t.place = t.place or d.get('place', ''); t.intro = t.intro or d.get('intro', ''); t.tip = t.tip or d.get('tip', '')
        t.hotels_text = t.hotels_text or j(d.get('hotels')); t.photo_source = t.photo_source or d.get('source', '')
        if not t.cover:
            t.cover = d.get('photo', '')
        t.save()
        if not TourPhoto.objects.filter(tour=t).exists():
            for g in d.get('gallery', []):
                TourPhoto.objects.create(tour=t, static_path=g.get('photo', ''), caption=g.get('caption', ''), source=g.get('source', ''))
        if not TourDay.objects.filter(tour=t).exists():
            for day in d.get('days', []):
                td = TourDay.objects.create(tour=t, title=day.get('activity', ''), description=day.get('paragraph', ''), meals=day.get('meals', ''), transfers=j(day.get('rides')))
                for e in day.get('events', []):
                    TourEvent.objects.create(day=td, title=e.get('title', ''), is_sightseeing=bool(e.get('sight')), duration=e.get('duration', ''), static_path=e.get('photo', ''),
                                             story=e.get('story', ''), details=j(e.get('details')), points=j(e.get('points')), included=j(e.get('included')), excluded=j(e.get('excluded')))
        g = G.get(t.slug)
        if g and not DestinationGuide.objects.filter(tour=t).exists():
            DestinationGuide.objects.create(tour=t, country=g['country'], best_time=g['best'], weather=g['weather'], reach=g['reach'], eat=g['eat'], suits=g['fit'], tips='\n'.join(g['tips']))
    if not TravelStyle.objects.exists():
        for i, (key, name, icon, path, alt, slugs) in enumerate(STYLES):
            st = TravelStyle.objects.create(key=key, name=name, icon=icon, static_path=path, image_alt=alt, order=(i + 1) * 10)
            st.tours.set(Tour.objects.filter(slug__in=slugs.split()))
    if not AboutPage.objects.exists():
        page = AboutPage.objects.create(pk=1)
        for i, (icon, title, text) in enumerate(VALUES):
            AboutValue.objects.create(page=page, icon=icon, title=title, text=text, order=(i + 1) * 10)
        for i, (title, text, lt, lu) in enumerate(STEPS):
            AboutStep.objects.create(page=page, title=title, text=text, link_text=lt, link_url=lu, order=(i + 1) * 10)
    if not PaymentPolicy.objects.exists():
        pol = PaymentPolicy.objects.create(pk=1)
        for i, (pc, tx) in enumerate(PAY):
            PaymentStep.objects.create(policy=pol, percent=pc, text=tx, order=(i + 1) * 10)


class Migration(migrations.Migration):
    dependencies = [('trips', '0008_full_content')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
