""" core URL Configuration """

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from utils.sitemaps import sitemaps_list


urlpatterns = [
    path('admin/', admin.site.urls),

    # Order urls
    path('orders/', include('orders.urls', namespace='orders')), 

    # Dashboard urls
    path('dashboard/', include('dashboard.urls', namespace='dashboard')), 

    # Payment urls
    path('payments/', include('payments.urls', namespace='payments')),

    # Wishlist urls
    path('wishlist/', include('wishlist.urls', namespace='wishlist')),

    # Compare urls
    path('compare/', include('compare.urls', namespace='compare')),
    
    path('ckeditor5/', include('django_ckeditor_5.urls')),
    
    # Accounts urls 
    path('accounts/', include('accounts.urls', namespace='accounts')),

    # Main urls
    path('', include('main.urls', namespace='main')),
    
    # Product urls
    path('', include('products.urls', namespace='prodcuts')),
    
    # Articel urls
    path('', include('article.urls', namespace='articles')),

    # Cart urls
    path('cart/', include('cart.urls', namespace='cart')),  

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