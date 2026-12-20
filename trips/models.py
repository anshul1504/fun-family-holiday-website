import json
from pathlib import Path
PLACES = json.loads(Path(__file__).with_name('places.json').read_text())
from django.db import models

class Tour(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=[(x,x) for x in ('Domestic','International')])
    nights = models.PositiveSmallIntegerField()
    route = models.TextField()
    highlights = models.TextField()
    cover = models.CharField(max_length=200)
    priority = models.IntegerField(default=100)

    @property
    def destination(self):
        return PLACES.get(self.slug, dict(place=self.name, photo=self.cover))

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
