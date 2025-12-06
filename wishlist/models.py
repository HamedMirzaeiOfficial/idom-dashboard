"""
Copyright (c) 2025 - Hamed Mirzaei|HamedMirzaei2001Official@gmail.com
"""

from django.db import models
from core.settings import AUTH_USER_MODEL
from products.models import Product


class Wishlist(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlists')
    name = models.CharField(max_length=20)
    date_created = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'لیست علاقه مندی'
        verbose_name_plural = 'لیست های علاقه مندی'

    def add_product(self, product):
        """
        Adds the exact product to this wishlist, if it is not already there.
        """
        items = WishlistItem.objects.filter(wishlist=self, product=product)
        if not items.exists():
            item = WishlistItem.objects.create(wishlist=self, product=product)
            item.save()
        self.save() # to get the last updated timestamp for this wishlist

    def get_all_items(self):
        """
        Return all items of this wishlist
        """
        return WishlistItem.objects.filter(wishlist=self)
        
    def find_item(self, product):
        """
        For a given product, find an entry in this wishlist 
        and return the found WishlistItem or None.
        """
        return WishlistItem.objects.filter(wishlist=self, product=product)

    def delete_item(self, item_id):
        """
        A simple convenience method to delete an item from the wishlist.
        """
        WishlistItem.objects.get(pk=item_id).delete()
        self.save()


class WishlistItem(models.Model):
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='items')

    class Meta:
        verbose_name = 'ایتم'
        verbose_name_plural = 'ایتم ها'
