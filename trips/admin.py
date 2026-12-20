from django.contrib import admin
from django.utils.html import format_html
from .models import (Tour, Enquiry, Testimonial, TourDay, TourPhoto, SiteSetting, Hotel, HotelPhoto, FAQ, HeroSlide, BlogPost, GalleryPhoto, PLACES)


class TourDayInline(admin.StackedInline):
    model = TourDay
    extra = 0
    classes = ('collapse',)


class TourPhotoInline(admin.TabularInline):
    model = TourPhoto
    extra = 0
    classes = ('collapse',)


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'nights', 'route', 'priority', 'active')
    list_filter = ('category', 'active')
    search_fields = ('name', 'route', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('priority', 'active')
    inlines = (TourDayInline, TourPhotoInline)
    actions = ('copy_builtin_text',)
    fieldsets = (
        ('Package', {'fields': (('name', 'slug'), ('category', 'nights'), 'route', 'highlights', ('priority', 'active'))}),
        ('Content shown on the package page', {'description': 'Leave a field blank to keep the built-in text. Itinerary days below replace the built-in day plan when you add them.',
                                               'fields': ('place', 'cover_image', 'intro', 'tip')}),
    )

    @admin.action(description='Copy built-in overview and tip into editable fields')
    def copy_builtin_text(self, request, queryset):
        for t in queryset:
            base = PLACES.get(t.slug)
            if base:
                t.intro = t.intro or base.get('intro', '')
                t.tip = t.tip or base.get('tip', '')
                t.place = t.place or base.get('place', '')
                t.save()


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_link', 'email', 'subject', 'travellers', 'departure', 'created', 'status')
    list_filter = ('contacted', 'created', 'tour')
    search_fields = ('name', 'phone', 'email', 'hotel', 'city', 'message')
    date_hierarchy = 'created'
    readonly_fields = ('created',)
    actions = ('mark_contacted', 'mark_pending')
    list_per_page = 30
    fieldsets = (
        ('Customer', {'fields': (('name', 'phone', 'email'), 'contacted', 'created')}),
        ('Trip details', {'fields': ('tour', ('hotel', 'city'), ('departure', 'checkout'), 'travellers', 'message')}),
    )

    @admin.display(description='Phone')
    def phone_link(self, obj):
        digits = ''.join(c for c in obj.phone if c.isdigit())
        return format_html('<a href="https://wa.me/{}" target="_blank">{}</a>', digits, obj.phone)

    @admin.display(description='Enquiry for')
    def subject(self, obj):
        return obj.tour.name if obj.tour else (obj.hotel or (obj.message.split('\n')[0][:40] if obj.message else '-'))

    @admin.display(description='Status')
    def status(self, obj):
        return format_html('<span class="badge badge-{}">{}</span>', 'contacted' if obj.contacted else 'warning', 'Contacted' if obj.contacted else 'New')

    @admin.action(description='Mark selected as contacted')
    def mark_contacted(self, request, queryset):
        queryset.update(contacted=True)

    @admin.action(description='Mark selected as new')
    def mark_pending(self, request, queryset):
        queryset.update(contacted=False)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'trip', 'stars', 'approved', 'created')
    list_filter = ('approved', 'rating')
    list_editable = ('approved',)
    search_fields = ('name', 'trip', 'text')
    actions = ('approve',)

    @admin.display(description='Rating')
    def stars(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)

    @admin.action(description='Approve selected testimonials')
    def approve(self, request, queryset):
        queryset.update(approved=True)


admin.site.site_header = 'Fun Family Holidays'
admin.site.site_title = 'Fun Family Holidays admin'
admin.site.index_title = 'Dashboard'


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Contact', {'fields': ('phone', 'whatsapp', ('email_sales', 'email_contact', 'email_info'), 'address')}),
        ('Google reviews', {'fields': ('google_url', ('google_rating', 'google_review_count'))}),
        ('Numbers shown on the website', {'fields': (('years', 'clients'),)}),
    )

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        from django.shortcuts import redirect
        obj = SiteSetting.objects.first() or SiteSetting.objects.create()
        return redirect(f'/admin/trips/sitesetting/{obj.pk}/change/')


class HotelPhotoInline(admin.TabularInline):
    model = HotelPhoto
    extra = 1
    fields = ('image', 'static_file', 'source')


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'city', 'featured', 'active', 'order')
    list_filter = ('city', 'brand', 'featured', 'active')
    search_fields = ('name', 'brand', 'city')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('featured', 'active', 'order')
    inlines = (HotelPhotoInline,)


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'show_on_home', 'show_on_faq_page', 'order', 'active')
    list_editable = ('show_on_home', 'show_on_faq_page', 'order', 'active')
    search_fields = ('question', 'answer')


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'eyebrow', 'link_url', 'order', 'active')
    list_editable = ('order', 'active')


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'country', 'published', 'created')
    list_editable = ('published',)
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'excerpt')


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = ('caption', 'category', 'link', 'order')
    list_filter = ('category',)
    list_editable = ('order',)
