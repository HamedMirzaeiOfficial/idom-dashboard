from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from account.models import User


class Static_Sitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'
    protocol = 'https'

    def items(self):
        return ['main:home']

    def location(self, item):
        return reverse(item)




sitemaps_list = {
    'static_pages': Static_Sitemap,
}