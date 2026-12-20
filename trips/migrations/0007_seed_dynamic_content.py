import json
from pathlib import Path
from django.db import migrations

HOTELS = ('Taj Hotels','ITC Hotels','Hyatt Hotels','Marriott','Radisson','Novotel','Hilton',
          'Sarovar Portico','Ramada','Lemon Tree','Pride Hotels','Country Inn','Zana Resort',
          'Summit','Yashshree','juSTa','Club Mahindra Resorts','Sterling Hotels & Resorts')
FEATURED = {0, 16, 8, 12}

HOME_FAQS = [
 ('Can we change the daily plan?', 'Yes, tell us the places you want to keep and where you’d like an extra night. We’ll check availability and pricing. Group departures may have fixed schedules.'),
 ('What details do you need for a family quote?', 'Include your departure city, dates, number of adults, children’s ages and preferred budget in your <a href="/plan/">trip enquiry</a>.'),
 ('Can I book just a hotel?', 'Use the <a href="/hotels/#request">hotel enquiry form</a> to request any property with your check-in, check-out and total guests.'),
 ('When do I need to pay?', 'Flights require full payment at booking. Land packages require a 25% advance at blocking. See our <a href="/payment-policy/">payment schedule</a> for the remaining dates.'),
]
PAGE_FAQS = [
 ('How do I request a price?', 'Open a package and send the enquiry form. Include your departure city, travel dates, number of adults and ages of children. Prices depend on room occupancy and availability.'),
 ('Can I change the itinerary?', 'Share the stops you want to keep and any changes in the travel plans field. Group departures and some scheduled activities may have fixed dates.'),
 ('Are flights, sightseeing and meals included?', 'Inclusions vary by package. The day plan is a guide. Check your written quote for flight sectors, baggage, meals, activities, entrance fees and transfers.'),
 ('How can I plan for children or older travellers?', 'Tell us about preferred travel times, room arrangements, mobility requirements and rest days. Ask about age and height limits for specific activities before booking.'),
 ('Does sending a request confirm a booking?', 'No. A request records your preferences. Availability, payment arrangements and cancellation charges must be confirmed separately.'),
 ('When is payment due?', '<strong>Flight bookings:</strong> full payment is required at the time of booking.<br><strong>Land packages:</strong> 25% advance at blocking, 50% one month before arrival and 100% 15 days before arrival.'),
 ('Can I request a hotel outside your list?', 'Yes. Enter any property name on the <a href="/hotels/" class="more">hotel enquiry page</a> with your dates and total guests.'),
 ('What documents should I send?', 'Only basic trip details are needed for an enquiry. Please leave passport numbers, identity documents and payment information out of the form.'),
]
SLIDES = [
 dict(eyebrow='FUNFAMILY HOLIDAYS', title='See the world.', highlight='Together.', subtitle='Family holidays across India and beyond, planned around you.', static_path='', link_text='', link_url='', order=10),
 dict(eyebrow='DOMESTIC · 6 NIGHTS', title='Explore', highlight='Kashmir.', subtitle='', static_path='places/u12.webp', link_text='From Srinagar to Gulmarg', link_url='/tours/kashmir-valley/', order=20),
 dict(eyebrow='INTERNATIONAL · 4 NIGHTS', title='Discover', highlight='Dubai.', subtitle='', static_path='places/u0.webp', link_text='See the city and desert itinerary', link_url='/tours/dubai-marina-downtown/', order=30),
 dict(eyebrow='INTERNATIONAL · 6 NIGHTS', title='Escape to', highlight='Bali.', subtitle='', static_path='places/6.webp', link_text='Explore temples and island beaches', link_url='/tours/serene-bali/', order=40),
]

def seed(apps, schema_editor):
    Hotel = apps.get_model('trips', 'Hotel'); HotelPhoto = apps.get_model('trips', 'HotelPhoto')
    FAQ = apps.get_model('trips', 'FAQ'); HeroSlide = apps.get_model('trips', 'HeroSlide'); SiteSetting = apps.get_model('trips', 'SiteSetting')
    if not SiteSetting.objects.exists():
        SiteSetting.objects.create(pk=1)
    if not Hotel.objects.exists():
        stays = json.loads(Path(__file__).resolve().parent.parent.joinpath('stays.json').read_text(encoding='utf8'))
        for i, (item, brand) in enumerate(zip(stays, HOTELS)):
            h = Hotel.objects.create(name=item['name'], slug=item['slug'], brand=brand, city=item['city'], area=item.get('area', ''),
                                     near=item.get('near', ''), tip=item.get('tip', ''), website=item.get('website', ''), featured=i in FEATURED, order=(i + 1) * 10)
            for ph in item['photos']:
                HotelPhoto.objects.create(hotel=h, static_file=ph['file'], source=ph.get('source', ''))
    if not FAQ.objects.exists():
        for i, (q, a) in enumerate(HOME_FAQS):
            FAQ.objects.create(question=q, answer=a, show_on_home=True, show_on_faq_page=False, order=(i + 1) * 10)
        for i, (q, a) in enumerate(PAGE_FAQS):
            FAQ.objects.create(question=q, answer=a, show_on_home=False, show_on_faq_page=True, order=(i + 1) * 10)
    if not HeroSlide.objects.exists():
        for s in SLIDES:
            HeroSlide.objects.create(**s)

class Migration(migrations.Migration):
    dependencies = [('trips', '0006_dynamic_content')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
