from django.shortcuts import render, redirect, get_object_or_404
from products.models import Product
from .cart import Cart  
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.urls import reverse
from products.forms import CouponForm



def item_add(request, id):
    product = get_object_or_404(Product, id=id)
    if request.method == 'POST':
        cart = Cart(request)
        product_type = request.POST.get('product_type', 'single')  # Default to single product

        # Determine the price based on the product type and check for discounted prices
        price = product.single_discounted_price if product_type == 'single' and product.single_discounted_price else product.single_price
        if product_type == 'pack':
            price = product.pack_discounted_price if product.pack_discounted_price else product.pack_price

        # Get quantities from the form
        single_quantity = int(request.POST.get('single_quantity', 0))
        pack_quantity = int(request.POST.get('pack_quantity', 0))

        # Determine the quantity to add based on the product type
        quantity = single_quantity if product_type == 'single' else pack_quantity
        
        if quantity <= 0:
            messages.error(request, 'لطفاً تعداد معتبری وارد کنید.')
            return redirect(request.META.get('HTTP_REFERER', '/'))

        # Add the product to the cart with the determined price and quantity
        cart.add(product=product, product_type=product_type, quantity=quantity, price=price)
        messages.success(request, f'{product.title} به سبد خرید شما اضافه شد')

        return redirect(request.GET.get('next', request.META.get('HTTP_REFERER', '/')))
    else:
        return render(request, 'home.html', {'product': product})
    

def item_clear(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.remove(product)
    messages.success(request, f'{product.title} از سبد خرید شما حذف شد')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))


def update_quantity(request, id):
    if request.method == 'POST':
        single_quantity = int(request.POST.get('single_quantity', 0))
        pack_quantity = int(request.POST.get('pack_quantity', 0))
        cart = Cart(request)
        product = Product.objects.get(id=id)
        cart.update_quantity(product=product, single_quantity=single_quantity, pack_quantity=pack_quantity)
    return redirect(request.META.get('HTTP_REFERER', '/'))


def cart_clear(request):
    cart = Cart(request)
    cart.clear()
    messages.success(request, "سبد خرید با موفقیت خالی شد.")
    return redirect("cart:cart_detail")


def cart_detail(request):
    cart = Cart(request)
    products_to_remove = []

    for item in cart:
        product = Product.objects.get(id=item['product_id'])
        item['pack_stock'] = product.pack_stock
        item['get_absolute_url'] = product.get_absolute_url()
        single_stock = product.single_stock
        pack_stock = product.pack_stock

        if single_stock == 0:
            item['single_quantity'] = 0

        if pack_stock == 0:
            item['pack_quantity'] = 0

        if single_stock == 0 and pack_stock == 0:
            products_to_remove.append(product)

    for product in products_to_remove:
        cart.remove(product)
        messages.warning(request, f'{product.title} به دلیل ناموجود شدن از سبد شما حذف شد')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            next_url = reverse('accounts:login') + f'?next={request.path}'
            return redirect(next_url)
        
        form = CouponForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            request.session['coupon_code'] = code
            request.session['coupon_applied'] = False
            discount, discounted_price , message = cart.apply_coupon(code)

            if discount is not None:
                request.session['discount_price'] = discounted_price
                messages.success(request, f"تخفیف {discount} تومان اعمال شد.")

            else:
                    messages.error(request, message)
            return redirect('cart:cart_detail')
    else:
        form = CouponForm()

    context = {
        'cart': cart,
        'form': form,
    }
    return render(request, 'cart/cart_detail.html', context)





from django.shortcuts import render
from .utils import get_users_with_full_cart  # Import the utility function

def users_with_full_carts_view(request):
    users_with_full_carts = get_users_with_full_cart()  # Function from above
    context = {
        'users': users_with_full_carts
    }
    return render(request, 'cart/users_with_cart_items.html', context)