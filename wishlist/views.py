from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import generic
from .models import Wishlist
from products.models import Product
from django.contrib import messages


# ----------------------- show wishlist products ----------------------
class WishListView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        wishlist = Wishlist.objects.filter(user=request.user).last()
        return render(request, 'wishlist/wishlist.html', {'wishlist': wishlist})
    

# ----------------------- add product to wishlist ----------------------
class WishListAddView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        product = get_object_or_404(Product, id=kwargs['product_id'])
        wishlist = Wishlist.objects.filter(user=request.user).last()
        if wishlist is None:
            wishlist = Wishlist.objects.create(user=request.user, name='new_wishlist')
        wishlist.add_product(product)
        messages.success(request, 'محصول به لیست علاقه مندی ها افزوده شد')
        return redirect('wishlist:wishlist')
    
    
# ----------------------- delete product to wishlist ----------------------
class WishListDeleteView(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        wishlist = Wishlist.objects.filter(user=request.user).last()
        wishlist.delete_item(kwargs['item_id'])
        messages.error(request, 'محصول از لیست علاقه مندی ها حذف شد')
        return redirect('wishlist:wishlist')
    