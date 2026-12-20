from django.contrib import admin
from .models import Tour, Enquiry, Testimonial

@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('name','category','nights','priority')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name','phone','tour','hotel','city','departure','checkout','travellers','created','contacted')
    search_fields = ('name','phone','hotel','city','message')
    list_filter = ('contacted','created')

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name','trip','rating','approved','created')
    list_filter = ('approved','rating')
    list_editable = ('approved',)
    search_fields = ('name','trip','text')
