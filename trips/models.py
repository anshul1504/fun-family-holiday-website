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
        return super().get_queryset().filter(active=True).prefetch_related('photos', 'days', 'days__events')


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
    hotels_text = models.TextField('Hotels used', blank=True, help_text='One hotel per line (used on the blog guide).')
    photo_source = models.URLField('Cover photo credit link', blank=True)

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
        if self.hotels_text.strip(): d['hotels'] = [x.strip() for x in self.hotels_text.splitlines() if x.strip()]
        if self.photo_source: d['source'] = self.photo_source
        photos = list(self.photos.all())
        if photos:
            d['gallery'] = [dict(photo=x.path, caption=x.caption or self.name, source=x.source) for x in photos if x.path]
            if not self.cover_image and not d['photo']:
                d['photo'] = d['gallery'][0]['photo']
        days = list(self.days.all())
        if days:
            d['days'] = [dict(activity=x.title, paragraph=x.description, meals=x.meals, events=[e.as_dict() for e in x.events.all()],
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


class TourEvent(models.Model):
    day = models.ForeignKey(TourDay, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=160)
    is_sightseeing = models.BooleanField('Sightseeing', default=False, help_text='Untick for an activity.')
    duration = models.CharField(max_length=60, blank=True)
    image = models.ImageField(upload_to='tours/', blank=True)
    static_path = models.CharField(max_length=160, blank=True, help_text='Built-in photo path (leave as is).')
    story = models.TextField(blank=True)
    details = models.TextField(blank=True, help_text='One short fact per line')
    points = models.TextField('Sights / points', blank=True, help_text='One per line')
    included = models.TextField(blank=True, help_text='One per line')
    excluded = models.TextField(blank=True, help_text='One per line')

    class Meta:
        ordering = ['id']
        verbose_name = 'Activity'

    def __str__(self):
        return self.title

    def as_dict(self):
        lines = lambda t: [x.strip() for x in t.splitlines() if x.strip()]
        return dict(title=self.title, sight=self.is_sightseeing, duration=self.duration, story=self.story,
                    photo=upload_url(self.image) if self.image else self.static_path,
                    details=lines(self.details), points=lines(self.points), included=lines(self.included), excluded=lines(self.excluded))


class TourPhoto(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='tours/', blank=True)
    static_path = models.CharField(max_length=160, blank=True, help_text='Built-in photo path (leave as is).')
    caption = models.CharField(max_length=120, blank=True)
    source = models.URLField(blank=True, help_text='Photo credit link')

    class Meta:
        ordering = ['id']

    @property
    def path(self):
        return upload_url(self.image) if self.image else self.static_path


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
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    twitter = models.URLField('X (Twitter)', blank=True)
    linkedin = models.URLField(blank=True)
    business_hours = models.CharField(max_length=160, blank=True, help_text='e.g. Mon–Sat, 10:00 am – 7:00 pm')
    footer_tagline = models.CharField(max_length=200, blank=True, help_text='Leave blank for the default sentence.')
    logo = models.ImageField('Header logo', upload_to='brand/', blank=True)
    footer_logo = models.ImageField(upload_to='brand/', blank=True)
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


class DestinationGuide(models.Model):
    tour = models.OneToOneField(Tour, on_delete=models.CASCADE, related_name='guide')
    country = models.CharField('State / country', max_length=80)
    best_time = models.CharField(max_length=160)
    weather = models.TextField()
    reach = models.TextField('How to reach')
    eat = models.TextField('What to eat')
    suits = models.TextField('Ideal for')
    tips = models.TextField(help_text='One tip per line')

    class Meta:
        verbose_name = 'Blog guide details'
        verbose_name_plural = 'Blog guide details'

    def __str__(self):
        return f'{self.tour.name} guide'


class TravelStyle(models.Model):
    key = models.SlugField(unique=True, help_text='Used in the link, e.g. beach')
    name = models.CharField(max_length=60)
    icon = models.CharField(max_length=40, default='geo-alt', help_text='Bootstrap icon name, e.g. water, snow, bank')
    image = models.ImageField(upload_to='styles/', blank=True)
    static_path = models.CharField(max_length=160, blank=True)
    image_alt = models.CharField(max_length=120, blank=True)
    tours = models.ManyToManyField(Tour, blank=True, related_name='styles')
    order = models.PositiveIntegerField(default=100)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name

    @property
    def photo(self):
        return '/static/' + upload_url(self.image) if self.image else (f'/static/{self.static_path}' if self.static_path else '')


class AboutPage(models.Model):
    seo_title = models.CharField(max_length=120, default='About Fun Family Holidays | Family Holiday Planners')
    hero_eyebrow = models.CharField(max_length=80, default='ABOUT FUN FAMILY HOLIDAYS')
    hero_title = models.CharField(max_length=120, default='Holidays planned around')
    hero_highlight = models.CharField(max_length=80, default='your family')
    hero_text = models.TextField(default='For over {years} years we have helped families, couples and groups travel across India and abroad. We listen first, then plan the route, hotels and pace around the people in your group.', help_text='{years} is replaced with the years number from Website settings.')
    photo_main = models.ImageField(upload_to='about/', blank=True)
    photo_two = models.ImageField(upload_to='about/', blank=True)
    photo_three = models.ImageField(upload_to='about/', blank=True)
    story_eyebrow = models.CharField(max_length=60, default='OUR STORY')
    story_title = models.CharField(max_length=160, default='Travel should feel easy for')
    story_highlight = models.CharField(max_length=80, default='everyone in the group')
    story_text = models.TextField(default='Some people want an early start in Jaipur’s old city. Others would happily spend an afternoon on a Kerala houseboat. A good family holiday leaves room for both.\n\nWe start by asking what a good day looks like for you, who is travelling and what you would like to spend. Then we shape an itinerary with realistic travel times, comfortable rooms and rest days where you need them.', help_text='Separate paragraphs with a blank line.')
    values_title = models.CharField(max_length=80, default='What you can expect')
    steps_title = models.CharField(max_length=80, default='From an idea to a')
    steps_highlight = models.CharField(max_length=40, default='holiday')
    cta_title = models.CharField(max_length=80, default='Have a trip in mind?')

    class Meta:
        verbose_name = 'About page'
        verbose_name_plural = 'About page'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return 'About page'

    @classmethod
    def load(cls):
        return cls.objects.first() or cls()


class AboutValue(models.Model):
    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name='values')
    icon = models.CharField(max_length=40, default='map', help_text='Bootstrap icon name, e.g. map, house-heart, headset')
    title = models.CharField(max_length=80)
    text = models.TextField()
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Feature card'


class AboutStep(models.Model):
    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name='steps')
    title = models.CharField(max_length=80)
    text = models.TextField()
    link_text = models.CharField(max_length=60, blank=True)
    link_url = models.CharField(max_length=120, blank=True)
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Step'


class PaymentPolicy(models.Model):
    flight_text = models.CharField('Flight bookings', max_length=300, default='Full payment is required at the time of booking.')
    land_heading = models.CharField(max_length=80, default='Land packages')

    class Meta:
        verbose_name = 'Payment policy'
        verbose_name_plural = 'Payment policy'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return 'Payment policy'

    @classmethod
    def load(cls):
        return cls.objects.first() or cls()


class PaymentStep(models.Model):
    policy = models.ForeignKey(PaymentPolicy, on_delete=models.CASCADE, related_name='steps')
    percent = models.CharField(max_length=10, help_text='e.g. 25%')
    text = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Payment step'


class CustomPage(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, help_text='Page address will be /p/<slug>/')
    body = models.TextField(help_text='HTML allowed: <h2>, <p>, <ul>, <a>.')
    meta_description = models.CharField(max_length=170, blank=True)
    show_in_footer = models.BooleanField(default=True)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title
