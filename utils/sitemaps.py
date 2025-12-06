from django.contrib.sitemaps import Sitemap
from article.models import Article
from products.models import Product, ProductCategory, ProductTag
from django.urls import reverse
from accounts.models import User


class Static_Sitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'
    protocol = 'https'

    def items(self):
        return ['main:home', 'articles:articles']

    def location(self, item):
        return reverse(item)

class ArticleSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = 'https'

    def items(self):
        return Article.published.all()

    def lastmod(self, obj):
        return obj.created_at
        
    def location(self,obj):
        return obj.get_absolute_url()


class ProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = 'https'

    def items(self):
        return Product.published.all()

    def lastmod(self, obj):
        return obj.created_at
        
    def location(self,obj):
        return obj.get_absolute_url()


class ProductCategorySitemap(Sitemap):
    changefreq = "daily"
    protocol = 'https'

    def items(self):
        return ProductCategory.objects.all()

    def lastmod(self, obj):
        return obj.updated_at
    
    def location(self,obj):
        return obj.get_absolute_url()


class ProductTagSitemap(Sitemap):
    changefreq = "daily"
    protocol = 'https'

    def items(self):
        return ProductTag.objects.all()

    def lastmod(self, obj):
        return obj.updated_at
    
    def location(self,obj):
        return obj.get_absolute_url()


sitemaps_list = {
    'static_pages': Static_Sitemap,
    'articles': ArticleSitemap,
    'products': ProductSitemap,
    'categories': ProductCategorySitemap,
    'product_tags': ProductTagSitemap, 
}