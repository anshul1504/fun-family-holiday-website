import json
from pathlib import Path
PLACES = json.loads(Path(__file__).with_name('places.json').read_text())
from django.db import models
from django.utils.functional import cached_property


def upload_url(field):
    """Path relative to /static/ for an uploaded image (served from /static/uploads/)."""
    return 'uploads/' + field.name if field else ''


class LiveTours(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(active=True).prefetch_related('photos', 'days')


class Tour(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=[(x,x) for x in ('Domestic','International')])
    nights = models.PositiveSmallIntegerField()
    route = models.TextField()
    highlights = models.TextField(blank=True, help_text='Short list such as: 1 Hotel 3 Activities 2 Transfers')
    cover = models.CharField(max_length=200, blank=True, help_text='Built-in photo path. Use the upload below for new photos.')
    priority = models.IntegerField(default=100, help_text='Lower numbers appear first.')
    active = models.BooleanField(default=True, help_text='Untick to hide this package from the website.')
    place = models.CharField('Destination name', max_length=80, blank=True, help_text='Leave blank to use the built-in name.')
    intro = models.TextField('Overview', blank=True, help_text='Leave blank to use the built-in text.')
    tip = models.TextField('Travel tip', blank=True, help_text='Leave blank to use the built-in text.')
    cover_image = models.ImageField('Cover photo', upload_to='tours/', blank=True)

    objects = models.Manager()
    live = LiveTours()

    @cached_property
    def destination(self):
        d = dict(place=self.name, photo=self.cover, intro='', tip='', days=[], gallery=[], hotels=[], source='')
        d.update(PLACES.get(self.slug, {}))
        if self.place: d['place'] = self.place
        if self.intro: d['intro'] = self.intro
        if self.tip: d['tip'] = self.tip
        if self.cover_image: d['photo'] = upload_url(self.cover_image)
        photos = list(self.photos.all())
        if photos:
            d['gallery'] = [dict(photo=upload_url(x.image), caption=x.caption or self.name, source='') for x in photos]
            if not self.cover_image and not d['photo']:
                d['photo'] = d['gallery'][0]['photo']
        days = list(self.days.all())
        if days:
            d['days'] = [dict(activity=x.title, paragraph=x.description, meals=x.meals, events=[],
                              rides=[r.strip() for r in x.transfers.splitlines() if r.strip()]) for x in days]
        return d

    @property
    def stop_list(self):
        import re
        return [re.sub(r'^\d+N\s+','',x).strip() for x in re.split(r'\s*\u2022\s*',self.route)]

    @property
    def stops_unique(self):
        out=[]
        for x in self.stop_list:
            if x not in out: out.append(x)
        return out

    class Meta:
        ordering = ['priority','name']

    def __str__(self):
        return self.name


class TourDay(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='days')
    title = models.CharField(max_length=160)
    description = models.TextField()
    meals = models.CharField(max_length=120, blank=True, help_text='e.g. Breakfast, Dinner')
    transfers = models.TextField(blank=True, help_text='One transfer per line, e.g. Airport to hotel · 1 Hour')

    class Meta:
        ordering = ['id']
        verbose_name = 'Itinerary day'

    def __str__(self):
        return self.title


class TourPhoto(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='tours/')
    caption = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ['id']


class Enquiry(models.Model):
    tour = models.ForeignKey(Tour, null=True, blank=True, on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    departure = models.DateField(null=True, blank=True)
    travellers = models.PositiveSmallIntegerField(default=2)
    message = models.TextField(blank=True,max_length=1500)
    created = models.DateTimeField(auto_now_add=True)
    hotel = models.CharField(max_length=160, blank=True)
    city = models.CharField(max_length=100, blank=True)
    checkout = models.DateField(null=True,blank=True)
    contacted = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = 'Enquiries'
        ordering = ['-created']

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    name = models.CharField(max_length=80)
    trip = models.CharField(max_length=120, blank=True)
    rating = models.PositiveSmallIntegerField(default=5)
    text = models.TextField(max_length=700)
    approved = models.BooleanField(default=False, help_text='Only approved testimonials appear on the website.')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} ({self.rating}/5)'


class SiteSetting(models.Model):
    phone = models.CharField(max_length=30, default='+91 93021 44448')
    whatsapp = models.CharField('WhatsApp number', max_length=20, default='919302144448', help_text='Digits only with country code, e.g. 919302144448')
    email_info = models.EmailField(default='info@funfamilyholidays.in')
    email_contact = models.EmailField(default='contact@funfamilyholidays.in')
    email_sales = models.EmailField(default='sales@funfamilyholidays.in')
    address = models.TextField(blank=True, default='Malhar Mega Mall, No. 12, Vijay Nagar, Scheme 54 PU4, Indore, Madhya Pradesh 452010, India')
    google_url = models.URLField('Google Business profile link', blank=True, default='https://share.google/DJFt555OHqM4Tn9ZU')
    google_rating = models.CharField(max_length=5, default='4.9')
    google_review_count = models.PositiveIntegerField(default=50)
    years = models.CharField('Years in travel', max_length=10, default='11')
    clients = models.CharField('Happy clients', max_length=12, default='7,000')

    class Meta:
        verbose_name = 'Website settings'
        verbose_name_plural = 'Website settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return 'Website settings'

    @classmethod
    def load(cls):
        return cls.objects.first() or cls()


class Hotel(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    brand = models.CharField(max_length=80, help_text='Shown as the hotel group, e.g. Taj Hotels')
    city = models.CharField(max_length=80)
    area = models.CharField(max_length=120, blank=True)
    near = models.TextField('Nearby attractions', blank=True)
    tip = models.TextField('Planning tip', blank=True)
    website = models.URLField(blank=True)
    featured = models.BooleanField(default=False, help_text='Show on the home page.')
    active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class HotelPhoto(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='photo_set')
    image = models.ImageField(upload_to='hotels/', blank=True, help_text='Upload a photo (JPG/PNG/WebP).')
    static_file = models.CharField(max_length=80, blank=True, help_text='Built-in photo (leave as is).')
    source = models.URLField(blank=True)

    class Meta:
        ordering = ['id']

    @property
    def url(self):
        if self.image:
            return '/static/' + upload_url(self.image)
        return f'/static/hotels/{self.static_file}.webp' if self.static_file else ''


class FAQ(models.Model):
    question = models.CharField(max_length=200)
    answer = models.TextField(help_text='Simple HTML links are allowed.')
    show_on_home = models.BooleanField(default=False)
    show_on_faq_page = models.BooleanField('Show on FAQ page', default=True)
    order = models.PositiveIntegerField(default=100)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question


class HeroSlide(models.Model):
    eyebrow = models.CharField(max_length=80, blank=True)
    title = models.CharField(max_length=80, help_text='First line, e.g. Explore')
    highlight = models.CharField('Highlighted word', max_length=60, blank=True, help_text='Shown in italics on the second line, e.g. Kashmir.')
    subtitle = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='slides/', blank=True)
    static_path = models.CharField(max_length=120, blank=True, help_text='Built-in photo path (leave as is).')
    link_text = models.CharField(max_length=120, blank=True)
    link_url = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=100)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Home slide'

    def __str__(self):
        return f'{self.title} {self.highlight}'.strip()

    @property
    def photo(self):
        return '/static/' + upload_url(self.image) if self.image else (f'/static/{self.static_path}' if self.static_path else '')


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    country = models.CharField('Location label', max_length=80, blank=True)
    image = models.ImageField(upload_to='blog/')
    excerpt = models.TextField(max_length=300)
    body = models.TextField(help_text='Use HTML: <h2>, <p>, <ul><li>, <a>.')
    meta_description = models.CharField(max_length=170, blank=True)
    published = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.title


class GalleryPhoto(models.Model):
    CATEGORIES = [('Domestic', 'Domestic'), ('International', 'International'), ('hotel', 'Hotels')]
    image = models.ImageField(upload_to='gallery/')
    caption = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=CATEGORIES, default='Domestic')
    link = models.CharField(max_length=200, blank=True, help_text='Optional page to open, e.g. /tours/kashmir-valley/')
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', '-id']

    def __str__(self):
        return self.caption
