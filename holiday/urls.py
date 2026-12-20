from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.urls import re_path
from django.views.static import serve
from trips import views

urlpatterns = [
    re_path(r'^static/uploads/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    path('search-options/',views.search_options),
    path('blog/',views.blog_list),
    path('blog/<slug:slug>/',views.blog_post),
    path('contact/',views.contact),
    path('p/<slug:slug>/',views.custom_page),
    path('feedback/',views.feedback),
    path('robots.txt',views.robots),
    path('sitemap.xml',views.sitemap),
    path('hotels/',views.hotels),
    path('hotels/<slug:slug>/',views.hotels),
    path('gallery/',views.gallery),
    path('payment-policy/',views.info,{'title':'Payment policy'}),
    path('about/', views.info, {'title':'About us'}),
    path('faq/', views.info, {'title':'Travel FAQs'}),
    path('credits/', views.info, {'title':'Photo credits'}),
    path('admin/', admin.site.urls),
    path('',views.catalog,{'home':True}),
    path('tours/',views.catalog),
    path('tours/<slug:slug>/',views.plan),
    path('plan/',views.plan),
]

