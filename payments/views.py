from django.views import View
from django.shortcuts import render, redirect
from django.urls import reverse
from .zarinpal import zpal_payment_checker
from django.conf import settings
from orders.models import Order
from products.models import Coupon
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import urllib
from main.services import send_sms
from cart.cart import Cart
from django.contrib import messages


class VerifyView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        order_id = request.session.get('order_id')
        if not order_id:
            raise Http404("سفارش پیدا نشد لطفا با پشتیبانی تماس بگیرید")

        order = get_object_or_404(Order, id=order_id, user=request.user)

        # Get payment authority and status from GET parameters
        authority = request.GET.get('Authority')
        status = request.GET.get('Status')

        # Check if status is NOK (Not OK) meaning the payment failed
        if status != 'OK':
            messages.error(request, "پرداخت ناموفق بود. لطفاً پس از چند دقیقه مجدداً امتحان کنید.")
            return redirect(
                reverse('accounts:profile_orders') + f'?message={urllib.parse.quote("پرداخت ناموفق بود.")}&tag=danger')

        if not authority:
            messages.error(request, "Invalid payment response.")
            return redirect(reverse('accounts:profile_orders'))

        # Verify the payment using the payment gateway
        try:
            is_paid, ref_id = zpal_payment_checker(settings.ZARINPAL['merchant_id'], order.total_price_after_discount,
                                                   authority)
        except Exception as e:
            messages.error(request, f"Payment verification failed: {str(e)}")
            return redirect(
                reverse('accounts:profile_orders') + f'?message={urllib.parse.quote("پرداخت ناموفق بود.")}&tag=danger')

        if is_paid:
            # Update order status and other details after successful payment
            order.is_paid = True
            order.shipping_status = 'Paid'
            order.ref_id = ref_id
            order.paid_time = timezone.now()
            order.save()

            # Handle coupon application (if any)
            coupon_dict = request.session.get('coupon', {})
            coupon_code = coupon_dict.get('code') if coupon_dict else None
            if coupon_code:
                try:
                    coupon = Coupon.objects.get(code=coupon_code)
                    coupon.times_used += 1
                    coupon.save()
                    order.coupon = coupon
                    order.save()

                    # Remove the coupon from session after usage
                    del request.session['coupon']
                except Coupon.DoesNotExist:
                    pass  # Coupon not found or already deactivated

            # Send SMS to the customer about the successful order
            data = {
                "receptor": order.phone,
                "code": order.code,
                "date": order.get_paid_time,
                "name": order.first_name
            }
            send_sms(data, 'new_order_customer', None, order.phone, 555559)

            # Notify admin about the new paid order
            admins_number = ['09123435883', '09384869414', '09360007840']
            for number in admins_number:
                admin_data = {
                    "receptor": number,
                    "code": order.code,
                    "date": order.get_paid_time,
                    "price": order.total_price_after_discount
                }
                send_sms(admin_data, 'new_order_admin', None, number, 120304)

            # Clear the cart after successful payment
            cart = Cart(request)
            cart.clear()

            # Redirect to the orders page with a success message
            success_message = 'سفارش با موفقیت برای شما ثبت شد.'
            return redirect(
                reverse('accounts:profile_orders') + f'?message={urllib.parse.quote(success_message)}&tag=success')

        else:
            # Payment failed
            error_message = 'پرداخت ناموفق بود. لطفاً پس از چند دقیقه مجدداً امتحان کنید.'
            return redirect(
                reverse('accounts:profile_orders') + f'?message={urllib.parse.quote(error_message)}&tag=danger')
@login_required
def success_payment_home(request):
    try:
        order = Order.objects.get(pk=request.session['order_id'])
    except:
        return redirect('account:profile_order')
    request.session.pop('order_id', None)
    return render(request, 'payment/success.html', {'order': order})
