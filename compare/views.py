from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from .models import CompareList, CompareListItem
from products.models import Product
from django.contrib import messages


# ----------------------- show compare_list products ----------------------
class CompareListView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        compare_list = CompareList.objects.filter(user=request.user).last()
        return render(request, 'compare/compare_list.html', {'compare_list': compare_list})
 
    
# ----------------------- add product to compare_list ----------------------
class CompareListAddView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        product = get_object_or_404(Product, id=kwargs['product_id'])
        compare_list = CompareList.objects.filter(user=request.user).last()
        if compare_list is None:
            compare_list = CompareList.objects.create(user=request.user, name='new_comparelist')
            
        compare_list.add_product(product)
        messages.success(request, 'محصول به لیست مقایسات افزوده شد')
        return redirect('compare:compare_list')
    
    
# ----------------------- delete product to compare_list ----------------------
class CompareListDeleteView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        compare_list = CompareList.objects.filter(user=request.user).last()
        compare_list.delete_item(kwargs['item_id'])
        messages.error(request, 'محصول از لیست مقایسات حذف شد')
        return redirect('compare:compare_list')