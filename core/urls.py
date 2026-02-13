""" core URL Configuration """

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from utils.sitemaps import sitemaps_list


urlpatterns = [
    path('admin/', admin.site.urls),

    # Payment urls
    path('payment/', include('payment.urls', namespace='payment')),

    path('ckeditor5/', include('django_ckeditor_5.urls')),
    
    # Account urls 
    path('account/', include('account.urls', namespace='account')),

    # Main urls
    path('', include('main.urls', namespace='main')),
    path('employee/', include('employee.urls', namespace='employee')),
    path('organization/', include('organization.urls', namespace='organization')),
    
]

handler404 = 'main.views.handler404'


# add sitemap 
urlpatterns +=\
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps_list}, \
    name='django.contrib.sitemaps.views.sitemap'),

# Development
if bool(settings.DEBUG):
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)