from django.conf import settings
from .models import Tour, BlogPost, upload_url

def _days(n): return f'{n+1} days and {n} nights'

def posts():
    out = []
    for t in Tour.live.select_related('guide').all():
        guide = getattr(t, 'guide', None)
        if guide:
            g = dict(country=guide.country, best=guide.best_time, weather=guide.weather, reach=guide.reach, eat=guide.eat, fit=guide.suits,
                     tips=[x.strip() for x in guide.tips.splitlines() if x.strip()])
            out.append(build(t, g, t.destination))
    for b in BlogPost.objects.filter(published=True):
        out.insert(0, dict(slug=b.slug, custom=True, title=b.title, place=b.title, country=b.country, image=upload_url(b.image), desc=b.meta_description or b.excerpt[:160],
                           excerpt=b.excerpt, body=b.body, domestic=None, created=b.created))
    return out

def build(t, g, d):
    place = d['place']; dom = t.category == 'Domestic'
    title = f"{place} Travel Guide: Best Time, {t.nights+1}-Day Itinerary & Family Tips"
    desc = f"Plan your {place} holiday: best time to visit ({g['best']}), how to reach, a {t.nights+1}-day itinerary, what to eat and tips for families. Request a free quote from Fun Family Holidays."
    days = [dict(n=i+1, title=x['activity'], text=x['paragraph'], meals=x.get('meals', '')) for i, x in enumerate(d.get('days', []))]
    faqs = [
        (f"What is the best time to visit {place}?", f"{g['best']}. {g['weather']}"),
        (f"How many days are enough for {place}?", f"Our sample plan covers {_days(t.nights)} across {', '.join(t.stops_unique)}. You can add free days if you travel with children or older family members."),
        (f"How do I reach {place}?", g['reach']),
        (f"Is {place} good for families?", f"{g['fit']} Tell us the ages of children and any mobility needs and we will adjust the pace and hotel rooms."),
        (f"How can I book a {place} package?", f"Send a free enquiry with your departure city, dates and number of travellers. We reply with a personalised quote. Sending an enquiry does not confirm a booking."),
    ]
    if not dom:
        faqs.append((f"Do Indian travellers need a visa for {place}?", "Visa rules change often and depend on your passport and travel dates. Please check the latest official requirements before booking; we can guide you on the documents."))
    return dict(slug=t.slug, tour=t, place=place, country=g['country'], title=title, desc=desc, intro=d['intro'], image=d['photo'],
                g=g, days=days, hotels=d.get('hotels', []), tip=d['tip'], faqs=faqs, domestic=dom,
                excerpt=f"{g['fit']} Best time: {g['best']}.")

def get(slug):
    return next((p for p in posts() if p['slug'] == slug), None)
