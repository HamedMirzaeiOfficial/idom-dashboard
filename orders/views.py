from django.shortcuts import render, redirect, get_object_or_404
from django.views import generic
from .models import Order, OrderItem, Address
from .forms import OrderCheckoutForm, PaymentInfoForm
from payments.zarinpal import zpal_request_handler
from django.conf import settings
from cart.cart import Cart
from products.models import Product
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.views import generic
from .models import Order, OrderItem, Address
from .forms import OrderCheckoutForm, PaymentInfoForm
from payments.zarinpal import zpal_request_handler
from django.conf import settings
from cart.cart import Cart
from products.models import Product
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.models import SellControl



class FactorView(LoginRequiredMixin, generic.DetailView):
    model = Order
    template_name = 'orders/factor.html'
    context_object_name = 'orders'

    def get(self, request, *args, **kwargs):
        order = self.get_object()
        user = request.user
        if user.is_superuser or user.factor_access or order.user == user:
            return super().get(self)
        return redirect('/')


#----------------------- orders --------------------------
class OrdersView(LoginRequiredMixin,generic.ListView):
    model = Order
    template_name = 'orders/orders.html'
    context_object_name = 'orders'

    def get_queryset(self):
        return self.request.user.orders.all()
    

# ----------------------- create Order --------------------------

class OrderCheckoutView(LoginRequiredMixin, generic.View):
    form_class = OrderCheckoutForm

    def get(self, request, *args, **kwargs):
        cart = Cart(request)
        form = self.form_class()

        # Check if the order_id is present in the session
        order_id = request.session.get('order_id')
        if order_id:
            try:
                order = Order.objects.get(id=order_id)
                # Prepopulate the form with order data if order exists
                if order:
                    initial_data = {
                        'first_name': order.first_name,
                        'last_name': order.last_name,
                        'state': order.address.state,
                        'city': order.address.city,
                        'street': order.address.street,
                        'postal_code': order.address.postal_code,
                        'company_name': order.address.company_name,
                        'phone_number': order.address.phone_number,
                        'additional': order.additional,
                        'receive_factor': order.receive_factor,
                        'delivery_option': order.delivery_option,
                        'delivery_cost': order.delivery_cost,
                        'send_date': order.send_date,
                    }
                    form = self.form_class(initial=initial_data)
            except Order.DoesNotExist:
                pass  # Order does not exist in the database

        total_price = request.session.get('total_price', 0)
        total_price_after_discount = request.session.get('total_price_after_discount', 0)
        context = {'form': form, 'cart': cart, 'total_price': total_price,
                   'total_price_after_discount': total_price_after_discount}
        return render(request, 'orders/order_checkout.html', context)

    def post(self, request, *args, **kwargs):
        cart = Cart(request)

        # Ensure cart is not empty
        if len(cart) == 0:
            messages.error(request, " سبد خرید شما خالی شد لطفا مراحل خرید را از ابتدا طی کنید")
            return redirect('main:home')  # Adjust route name to your actual home page route

        form = self.form_class(request.POST)
        delivery_option = request.POST.get('delivery_option')

        if form.is_valid():
            cleaned_data = form.cleaned_data

            # Handle order creation or update
            if kwargs.get('order_id'):
                try:
                    order = Order.objects.get(id=kwargs['order_id'])
                    # Update order with new address and other details
                    order.address.state = cleaned_data['state']
                    order.address.city = cleaned_data['city']
                    order.address.street = cleaned_data['street']
                    order.address.postal_code = cleaned_data['postal_code']
                    order.address.company_name = cleaned_data['company_name']
                    order.address.phone_number = cleaned_data['phone_number']
                    order.first_name = cleaned_data['first_name']
                    order.last_name = cleaned_data['last_name']
                    order.additional = cleaned_data['additional']
                    order.receive_factor = cleaned_data['receive_factor']
                    order.delivery_option = cleaned_data['delivery_option']
                    if cleaned_data['delivery_option'] != 'post':
                        order.delivery_cost = 0
                    else:
                        order.delivery_cost = self.request.POST.get('delivery_cost', 0)
                    order.send_date = self.request.POST.get('send-date')
                    order.save()
                    request.session['order_id'] = order.id  # Ensure order_id is in session

                except Order.DoesNotExist:
                    pass

            else:
                # Create new order and address
                address = Address.objects.create(user=request.user,
                                                 state=cleaned_data['state'],
                                                 city=cleaned_data['city'],
                                                 street=cleaned_data['street'],
                                                 postal_code=cleaned_data['postal_code'],
                                                 company_name=cleaned_data['company_name'],
                                                 phone_number=cleaned_data['phone_number'],
                                                 latitude=cleaned_data['latitude'],
                                                 longitude=cleaned_data['longitude'],
                                                 )

                # Set delivery cost
                delivery_cost = 0 if cleaned_data['delivery_option'] != 'post' else self.request.POST.get('delivery_cost', 0)

                # Create new order object
                order = Order.objects.create(
                    first_name=cleaned_data['first_name'],
                    last_name=cleaned_data['last_name'],
                    phone=cleaned_data['phone_number'],
                    user=request.user,
                    address=address,
                    additional=cleaned_data['additional'],
                    receive_factor=cleaned_data['receive_factor'],
                    total_price=0,
                    delivery_option=cleaned_data['delivery_option'],
                    delivery_cost=delivery_cost,
                    send_date=self.request.POST.get('send-date'),
                )
                request.session['order_id'] = order.id  # Ensure order_id is in session
            # Add order items from the cart
            for item in cart:
                product_id = item.get('product_id')
                product = Product.objects.get(id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=item['total_price'],
                    single_quantity=item['single_quantity'],
                    pack_quantity=item['pack_quantity'],
                    single_product_price=product.single_discounted_price,
                    pack_product_price=product.pack_discounted_price,
                )

            # Validate that the order has at least one OrderItem
            if not order.items.exists():
                # Handle the error case
                messages.error(request, 'خطا در ایجاد آیتم‌های سفارش. لطفا دوباره تلاش کنید.')
                order.delete()  # Optionally delete the order if no items are associated
                return redirect('products:products')  # Redirect the user to the cart or any other relevant page

            # Calculate total price after delivery cost
            if delivery_option == 'post':
                total_price = cart.get_total_price_without_discount() + int(order.delivery_cost)
                total_price_after_discount = cart.get_total_price_after_discount() + int(order.delivery_cost)
            else:
                total_price = cart.get_total_price_without_discount()
                total_price_after_discount = cart.get_total_price_after_discount()

            order.discount_price = cart.get_total_discount_difference()
            order.total_price = total_price
            order.total_price_after_discount = total_price_after_discount
            order.save()

            # Handle payment link generation
            payment_link, authority = zpal_request_handler(settings.ZARINPAL['merchant_id'], total_price_after_discount,
                                                           'programming and marketing services', order.user.email,
                                                           order.address.phone_number,
                                                           settings.ZARINPAL['gateway_callback_url'])

            # Store order ID for verification later
            request.session['order_id_for_verify'] = order.id
            request.session.modified = True
            sell_control = SellControl.objects.first()

            if sell_control.is_open == False:
                if request.session.get('coupon_code'):
                    del request.session['coupon_code']
                return redirect('orders:success_save_data')


            if payment_link is not None:
                if request.session.get('coupon_code'):
                    del request.session['coupon_code']
                return redirect(payment_link)
            else:
                messages.error(request, 'لینک پرداخت وجود ندارد.')

        context = {'form': form}
        return render(request, 'orders/order_checkout.html', context)

class SuccessSaveDataView(generic.View):
    template_name = 'orders/success_save_data.html'

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)





class PaymentInfoView(generic.View):
    template_name = 'orders/payment_info.html'
    form_class = PaymentInfoForm

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request, *args, **kwargs):
        cart = Cart(request)
        form = self.form_class(request.POST)
        order_id = request.session.get('order_id')

        if form.is_valid():
            cleaned_data = form.cleaned_data
            order = get_object_or_404(Order, id=order_id)
            order.ref_id = cleaned_data['ref_id']
            order.additional = cleaned_data['additional']
            order.card_number = cleaned_data['card_number']
            order.save()
            cart.clear()
            messages.success(request, 'درخواست شما ثبت شد. در اسرع وقت توسط کارکنان مجموعه بررسی میشود.')
            return redirect('accounts:profile_orders')  

        return render(request, self.template_name, {'form': form})
    