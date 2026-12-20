import json
from pathlib import Path
from django.http import Http404
import re
from django import forms
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.timezone import localdate
from .models import Tour, Enquiry, PLACES, FAQ, HeroSlide
from . import mailer

class RequestForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['name','phone','email','departure','travellers','message']
        labels = {'email':'Email (for your confirmation)','departure':'Preferred departure (optional)', 'message':'Travel plans (optional)', 'phone':'Phone / WhatsApp'}
        widgets = {'departure':forms.DateInput(attrs={'type':'date'}),
                   'message':forms.Textarea(attrs={'rows':3,'placeholder':'Starting city, ages of children, budget or special requests'}),
                   'phone':forms.TextInput(attrs={'type':'tel'})}

    def clean_phone(self):
        phone=self.cleaned_data['phone']
        if not re.fullmatch(r'\+?[0-9 ()-]+',phone) or not 8<=len(re.sub(r'\D','',phone))<=15:
            raise forms.ValidationError('Enter a valid phone number with 8–15 digits.')
        return phone

    def clean_departure(self):
        date=self.cleaned_data['departure']
        if date and date<localdate():
            raise forms.ValidationError('Choose today or a future date.')
        return date

    def clean_travellers(self):
        num=self.cleaned_data['travellers']
        if num<1:
            raise forms.ValidationError('Include at least one traveller.')
        return num

class HomeRequestForm(RequestForm):
    destination = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder':'City, region or country'}))
    origin = forms.CharField(max_length=80, label='Leaving from', required=False)
    budget = forms.ChoiceField(label='Total budget (INR)', required=False, choices=[
        ('','Flexible'),('Under 50,000','Under 50,000'),('50,000 to 1 lakh','50,000 to 1 lakh'),
        ('1 to 2 lakh','1 to 2 lakh'),('2 to 4 lakh','2 to 4 lakh'),('Above 4 lakh','Above 4 lakh')])
    trip_type = forms.ChoiceField(required=False,choices=[('','Any'),('Domestic','Domestic'),('International','International')])
    length = forms.ChoiceField(required=False,label='Duration',choices=[
        ('','Flexible'),('short','Up to 4 nights'),('medium','5-6 nights'),('long','7+ nights')])
    field_order = ['destination','origin','trip_type','length','departure','travellers','budget','name','phone','email','message']

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['message'].max_length=1100
        self.fields['message'].widget.attrs.update(maxlength=1100,rows=2,placeholder='Ages of children, hotel preferences or special requests')

    def clean_message(self):
        message=self.cleaned_data['message']
        if len(message)>1100:
            raise forms.ValidationError('Please use up to 1,100 characters.')
        return message

    def save(self,commit=True):
        enquiry=super().save(commit=False)
        data=self.cleaned_data
        duration=dict(self.fields['length'].choices)[data['length']]
        enquiry.message='\n'.join([f"Destination: {data['destination']}", f"From: {data['origin'] or 'Unspecified'}",
            f"Type: {data['trip_type'] or 'Any'}",f"Duration: {duration}",f"Budget (INR): {data['budget'] or 'Flexible'}",data['message']])
        if commit:
            enquiry.save()
        return enquiry

class HotelForm(RequestForm):
    hotel=forms.CharField(max_length=160,label='Hotel name',widget=forms.TextInput(attrs={'list':'hotel-list','placeholder':'Choose or type any hotel'}))
    departure=forms.DateField(label='Check-in',widget=forms.DateInput(attrs={'type':'date'}))
    checkout=forms.DateField(label='Check-out',widget=forms.DateInput(attrs={'type':'date'}))

    class Meta(RequestForm.Meta):
        fields=['hotel','city','departure','checkout','travellers','name','phone','email','message']
        labels={'email':'Email (for your confirmation)','city':'City or destination (optional)','travellers':'Total guests (pax)','name':'Your name','phone':'Phone / WhatsApp','message':'Special requests (optional)'}
        widgets={'phone':forms.TextInput(attrs={'type':'tel'}),'message':forms.Textarea(attrs={'rows':2,'placeholder':'Room count, ages of children or meal preferences'})}

    def clean(self):
        data=super().clean()
        if data.get('departure') and data.get('checkout') and data['checkout']<=data['departure']:
            self.add_error('checkout','Check-out must be after check-in.')
        return data

def get_stays():
    from .models import Hotel
    out = []
    for h in Hotel.objects.filter(active=True).prefetch_related('photo_set'):
        photos = [dict(file=p.static_file, url=p.url, source=p.source) for p in h.photo_set.all() if p.url]
        out.append(dict(slug=h.slug, name=h.name, brand=h.brand, city=h.city, area=h.area, near=h.near, tip=h.tip,
                        website=h.website, featured=h.featured, photos=photos))
    return out

def gallery(request):
    from .models import GalleryPhoto
    return render(request,'gallery.html',dict(info='Gallery',stays=get_stays(),tours=Tour.live.all(),extra=GalleryPhoto.objects.all()))

def hotels(request,slug=None):
    STAYS=get_stays()
    stay=next((x for x in STAYS if x['slug']==slug),None)
    if slug and not stay:
        raise Http404

    form=HotelForm(request.POST if request.method=='POST' else None,initial={'hotel':stay['name'] if stay else request.GET.get('hotel','')[:160],'city':stay['city'] if stay else ''})
    if request.method=='POST' and form.is_valid():
        enquiry=form.save()
        mailer.notify(enquiry,f'Hotel enquiry: {enquiry.hotel}')
        messages.success(request,f'Your enquiry for {enquiry.hotel} has been saved. Room availability and rates are pending confirmation.')
        return redirect(request.path+'#request')
    similar=sorted([x for x in STAYS if stay and x is not stay],key=lambda x:x['city']!=stay['city'])[:3] if stay else []
    return render(request,'hotels.html',dict(similar=similar,hotels=sorted({x['brand'] for x in STAYS}),stays=STAYS,stay=stay,form=form,info=stay['name'] if stay else 'Hotels & resorts'))

STYLES = {
    'beach': ('Beach escapes','water','serene-bali kandooma-maldives goa-beach-break andaman-islands krabi-phuket pattaya-bangkok phu-quoc-island mauritius-beach-escape vietnam-coast philippines-island-hopping puri-by-the-sea scenic-sri-lanka'),
    'mountains': ('Mountains','snow','winter-in-spiti shimla-manali kashmir-valley sikkim-darjeeling gems-of-nepal almaty-getaway georgia-from-tbilisi'),
    'city': ('City breaks','buildings','singapore-skyline dubai-marina-downtown dubai-abu-dhabi hong-kong-macau discover-baku japan-by-rail pattaya-bangkok'),
    'heritage': ('Heritage trips','bank','royal-rajasthan ayodhya-varanasi gujarat-heritage-gir puri-by-the-sea japan-by-rail scenic-sri-lanka georgia-from-tbilisi'),
    'wildlife': ('Nature & wildlife','tree','gujarat-heritage-gir kerala-hills-backwaters phu-quoc-island goa-beach-break philippines-island-hopping almaty-getaway'),
}

def catalog(request,home=False):
    enquiry_form=None
    if home:
        enquiry_form=HomeRequestForm(request.POST if request.method=='POST' else None)
        if request.method=='POST' and enquiry_form.is_valid():
            mailer.notify(enquiry_form.save(),'Quick trip enquiry')
            messages.success(request,'Thank you! Your enquiry is saved for our team to review. No booking has been made.')
            return redirect('/#enquire')
    tours=Tour.live.all()
    style=request.GET.get('style','')
    if style in STYLES:
        tours=tours.filter(slug__in=STYLES[style][2].split())
    else:
        style=''
    q=request.GET.get('q','').strip()[:100]
    category=request.GET.get('category','')
    if category in ('Domestic','International'):
        tours=tours.filter(category=category)
    duration=request.GET.get('duration','')
    if duration=='short':
        tours=tours.filter(nights__lte=4)
    elif duration=='medium':
        tours=tours.filter(nights__range=(5,6))
    elif duration=='long':
        tours=tours.filter(nights__gte=7)
    if q:
        regions = {
            'thailand': ['pattaya-bangkok','krabi-phuket'],
            'vietnam': ['phu-quoc-island','vietnam-coast'],
            'indonesia': ['serene-bali'], 'uae': ['dubai-marina-downtown','dubai-abu-dhabi'],
            'himachal': ['shimla-manali','winter-in-spiti'],
            'azerbaijan':['discover-baku'], 'kazakhstan':['almaty-getaway'],
            'odisha':['puri-by-the-sea'], 'uttar pradesh':['ayodhya-varanasi'],
        }
        matching=[slug for slug,d in PLACES.items() if q.lower() in d['place'].lower()]
        tours=tours.filter(Q(slug__in=regions.get(q.lower(),[])+matching)|Q(name__icontains=q)|Q(route__icontains=q)|Q(slug__icontains=q))
    if not home and category not in ('Domestic','International'):
        category=''
        tours=tours.order_by('category','priority','name')
    by_slug={t.slug:t for t in tours} if home else {}
    picks = [
        'vietnam-coast', 'pattaya-bangkok', 'discover-baku', 'kashmir-valley',
        'andaman-islands', 'serene-bali', 'dubai-marina-downtown', 'goa-beach-break',
        'kerala-hills-backwaters', 'kandooma-maldives', 'georgia-from-tbilisi',
        'royal-rajasthan', 'japan-by-rail', 'shimla-manali', 'singapore-skyline',
        'phu-quoc-island', 'sikkim-darjeeling', 'gems-of-nepal', 'almaty-getaway',
        'scenic-sri-lanka',
    ]
    featured=['andaman-islands','royal-rajasthan','shimla-manali','japan-by-rail','krabi-phuket','singapore-skyline','vietnam-coast','pattaya-bangkok']
    popular=[by_slug[x] for x in picks if x in by_slug]
    return render(request,'catalog.html',dict(tours=[by_slug[x] for x in featured if x in by_slug] if home else tours,home=home,q=q,category=category,duration=duration,popular=popular,styles=STYLES,style=style,stays=[x for x in get_stays() if x['featured']][:4],hotels=[],faqs=FAQ.objects.filter(active=True,show_on_home=True),slides=HeroSlide.objects.filter(active=True),enquiry_form=enquiry_form,places=PLACES.values()))

def plan(request,slug=None):
    tour=get_object_or_404(Tour.live,slug=slug) if slug else None
    form=RequestForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        enquiry=form.save(commit=False)
        enquiry.tour=tour
        enquiry.save()
        mailer.notify(enquiry,'Package enquiry'+(f': {tour.name}' if tour else ''))
        messages.success(request,'Thank you! Your enquiry has been saved. Your trip is not yet booked.')
        return redirect(request.path+'#request')
    stops=[]
    day=1
    if tour:
        for stop in re.split(r'\s*\u2022\s*',tour.route):
            match=re.match(r'(\d+)N\s+(.+)',stop)
            nights,city=(int(match[1]),match[2]) if match else (tour.nights,stop)
            stops.append(dict(city=city,day=day,nights=nights))
            day+=nights
    itinerary=[]
    if tour:
        nights=[s['city'] for s in stops for _ in range(s['nights'])]
        for i,entry in enumerate(tour.destination.get('days',[])):
            itinerary.append(dict(entry,overnight=nights[i] if i<len(nights) else None))
    facts = [f for f in re.findall(r'\d+ \w+', tour.highlights) if 'hotel' not in f.lower()] if tour else []
    return render(request,'plan.html',dict(tour=tour,form=form,stops=stops,facts=facts,itinerary=itinerary))

def info(request, title):
    return render(request, 'info.html', {'faqs':FAQ.objects.filter(active=True,show_on_faq_page=True),'stays':get_stays(),'meta_title':('About Fun Family Holidays | 11+ Years Planning Family Trips' if title=='About us' else None),'info':title,'tours':Tour.live.all()})


def search_options(request):
    from django.http import JsonResponse
    options = []
    for t in Tour.live.all():
        options.append(dict(name=t.name, key=f"{t.name} {t.destination['place']} {t.route}".lower(), url=f'/tours/{t.slug}/', image='/static/'+t.destination['photo'], note=t.category+' holiday'))
    for h in get_stays():
        options.append(dict(name=h['name'], key=f"{h['brand']} {h['name']} {h['city']}".lower(), url=f"/hotels/{h['slug']}/", image=h['photos'][0]['url'] if h['photos'] else '', note=h['city']+' hotel'))
    return JsonResponse(options,safe=False)


# ---- blog, contact, SEO files ----
from django.http import HttpResponse
from django.conf import settings as dj_settings
from . import blog as blogmod


def blog_list(request):
    items = blogmod.posts()
    kind = request.GET.get('type', '')
    if kind == 'india':
        items = [x for x in items if x['domestic']]
    elif kind == 'international':
        items = [x for x in items if not x['domestic']]
    else:
        kind = ''
    return render(request, 'blog_list.html', dict(info='Travel blog', posts=items, kind=kind, meta_title='Family Travel Blog: Destination Guides for India & Abroad | Fun Family Holidays',
        meta_desc='Destination guides with best time to visit, itineraries, how to reach and family travel tips for India and international holidays.'))

def blog_post(request, slug):
    post = blogmod.get(slug)
    if not post:
        raise Http404
    related = [x for x in blogmod.posts() if x['slug'] != slug and x['domestic'] == post['domestic']][:3]
    if post.get('custom'):
        related = [x for x in blogmod.posts() if x['slug'] != slug][:3]
    return render(request, 'blog_custom.html' if post.get('custom') else 'blog_post.html', dict(info=post['place'], post=post, related=related, meta_title=post['title'] + ' | Fun Family Holidays', meta_desc=post['desc'], meta_image=post['image'], canonical=f"/blog/{slug}/"))

class ContactForm(RequestForm):
    subject = forms.ChoiceField(label='I am looking for', choices=[('Holiday package','Holiday package'),('Hotel booking','Hotel booking'),('Existing booking','Help with an existing booking'),('Other','Something else')])
    class Meta(RequestForm.Meta):
        fields = ['name','phone','email','message']
        labels = {'message':'Your message', 'phone':'Phone / WhatsApp', 'email':'Email'}
        widgets = {'message':forms.Textarea(attrs={'rows':4,'placeholder':'Tell us your destination, dates and number of travellers'}),'phone':forms.TextInput(attrs={'type':'tel'})}
    field_order = ['name','phone','email','subject','message']
    def save(self, commit=True):
        e = super().save(commit=False)
        e.message = f"Contact form | {self.cleaned_data['subject']}\n{self.cleaned_data['message']}"
        if commit: e.save()
        return e

def contact(request):
    form = ContactForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        mailer.notify(form.save(), 'Contact form', team='contact')
        messages.success(request, 'Thank you! Your message has been saved and our team will contact you soon.')
        return redirect('/contact/#form')
    return render(request, 'contact.html', dict(info='Contact us', form=form, meta_title='Contact Fun Family Holidays | Phone, WhatsApp, Email & Location', meta_desc='Call, WhatsApp or email Fun Family Holidays for family holiday packages and hotel bookings. Find our contact details and location map.'))

def robots(request):
    return HttpResponse(f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {dj_settings.SITE_URL}/sitemap.xml\n", content_type='text/plain')

def sitemap(request):
    base = dj_settings.SITE_URL
    paths = ['/', '/tours/', '/hotels/', '/gallery/', '/blog/', '/about/', '/contact/', '/faq/', '/payment-policy/', '/plan/']
    paths += [f'/tours/{t.slug}/' for t in Tour.live.all()] + [f"/hotels/{h['slug']}/" for h in get_stays()] + [f"/blog/{p['slug']}/" for p in blogmod.posts()]
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{base}{p}</loc></url>' for p in paths) + '</urlset>'
    return HttpResponse(xml, content_type='application/xml')


from .models import Testimonial

class FeedbackForm(forms.ModelForm):
    rating = forms.ChoiceField(label='Your rating', choices=[(5,'5 - Excellent'),(4,'4 - Very good'),(3,'3 - Good'),(2,'2 - Fair'),(1,'1 - Poor')], initial=5)
    class Meta:
        model = Testimonial
        fields = ['name','trip','rating','text']
        labels = {'name':'Your name','trip':'Trip or hotel (optional)','text':'Your experience'}
        widgets = {'text':forms.Textarea(attrs={'rows':5,'maxlength':700,'placeholder':'Tell us what you enjoyed and what we can improve'}),'trip':forms.TextInput(attrs={'placeholder':'e.g. Kashmir Valley, March 2026'})}
    def clean_text(self):
        t = self.cleaned_data['text'].strip()
        if len(t) < 20:
            raise forms.ValidationError('Please write at least 20 characters.')
        return t

def feedback(request):
    form = FeedbackForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        mailer.notify_feedback(form.save())
        messages.success(request, 'Thank you for your feedback! It will appear on our website after our team reviews it.')
        return redirect('/feedback/#form')
    return render(request, 'feedback.html', dict(info='Share your feedback', form=form, meta_title='Share your feedback | Fun Family Holidays', meta_desc='Travelled with Fun Family Holidays? Share your experience and help other families plan.'))
