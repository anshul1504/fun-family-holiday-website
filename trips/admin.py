from django.contrib import admin
from django.utils.html import format_html
from .models import Tour, Enquiry, Testimonial


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'nights', 'route', 'priority')
    list_filter = ('category',)
    search_fields = ('name', 'route', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('priority',)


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
