"""
Copyright (c) 2025 - Hamed Mirzaei|HamedMirzaei2001Official@gmail.com
"""

from django.db import models
from core.settings import AUTH_USER_MODEL
from products.models import Product


class CompareList(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='compare_lists')
    name = models.CharField(max_length=20)
    date_created = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'لیست مقایسه'
        verbose_name_plural = 'لیست های مقایسه'

    def add_product(self, product):
        """
        Adds the exact product to this compare list, if it is not already there.
        """
        items = CompareListItem.objects.filter(compare_list=self, product=product)
        if not items.exists():
            item = CompareListItem.objects.create(compare_list=self, product=product)
            item.save()
        self.save() # to get the last updated timestamp for this compare_list

    def get_all_items(self):
        """
        Return all items of this compare_list
        """
        return CompareListItem.objects.filter(compare_list=self)
        
    def find_item(self, product):
        """
        For a given product, find an entry in this comparelist 
        and return the found CompareListItem or None.
        """
        return CompareListItem.objects.filter(compare_list=self, product=product)

    def delete_item(self, item_id):
        """
        A simple convenience method to delete an item from the compare_list.
        """
        CompareListItem.objects.get(pk=item_id).delete()
        self.save()


class CompareListItem(models.Model):
    compare_list = models.ForeignKey(CompareList, on_delete=models.CASCADE, related_name='compare_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='compare_items')

    class Meta:
        verbose_name = 'ایتم'
        verbose_name_plural = 'ایتم ها'
