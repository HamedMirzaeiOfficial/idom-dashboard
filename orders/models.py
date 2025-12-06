"""
Copyright (c) 2025 - Hamed Mirzaei|HamedMirzaei2001Official@gmail.com
"""

from django.db import models
from core.settings import AUTH_USER_MODEL
from . import utils
import uuid
from django.urls import reverse
from jalali_date import datetime2jalali, date2jalali
from products.models import Product,Coupon
from main.models import General
from accounts.models import User
from django.core.exceptions import ValidationError


# ---------------------- Address Model ---------------------
class Address(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, \
                             related_name='addresses', related_query_name='کاربر مربوطه')
    state = models.CharField(max_length=200, verbose_name='استان')
    city = models.CharField(max_length=200, verbose_name='شهر')
    street = models.CharField(max_length=500, verbose_name='آدرس خیابان')
    postal_code = models.CharField(max_length=100, verbose_name='کد پستی')
    company_name = models.CharField(max_length=200, blank=True, null=True , verbose_name='نام شرکت')
    country = models.CharField(max_length=200, default='ایران', verbose_name='کشور و منطقه', \
                               null=True, blank=True)
    phone_number = models.CharField(max_length=11, verbose_name='شماره موبایل')
    latitude = models.DecimalField(max_digits=20, decimal_places=17,null=True, blank=True, verbose_name='عرض جغرافیایی')
    longitude = models.DecimalField(max_digits=20, decimal_places=17,null=True, blank=True, verbose_name='طول جغرافیایی')

    class Meta:
        verbose_name = 'آدرس'
        verbose_name_plural = 'آدرس ها'


    def get_state(self, state):
        return utils.get_state(state)

    def get_cities(self, state):
        return utils.get_cities(state)

    def __str__(self):
        return self.state + ' ' + self.city + ' ' + self.street

# ---------------------- Order Model ---------------------
class Order(General):
    DELIVERY_OPTIONS = [
        ('post', 'پست'),
        ('tikbaks', 'تیپاکس'),
        ('peyk', 'پیک'),
        ('barbari', 'باربری'),
    ]

    STATUS = (
        ('Waiting_Payment', 'در حال پرداخت'),
        ('Registered', 'ثبت شده'),
        ('Paid', 'پرداخت شده'),
        ('Sent_To_Warehouse', 'ارسال شده به انبار'),
        ('Ready_For_Shipment', 'آماده ارسال'),
        ('Delivered_To_Post_Office', 'تحویل به پست'),
        ('Shipped', 'ارسال شده'),
        ('Delivered', 'تحویل داده شده'),
        ('Returned', 'مرجوعی'),
        ('Canceled', 'لغو شده'),
    )


    first_name = models.CharField(max_length=200, verbose_name='نام')
    last_name = models.CharField(max_length=200, verbose_name='نام خانوادگی')
    phone = models.CharField(max_length=11, null=True, blank=True, verbose_name='تلفن')
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders', verbose_name="کاربر سفارش دهنده")
    paid_time = models.DateTimeField(null=True, blank=True, verbose_name="زمان پرداخت")
    is_paid = models.BooleanField(default=False, verbose_name="پرداخت شده؟")
    code = models.CharField(null=True, blank=True, editable=False ,max_length=20, verbose_name="کد پیگیری")
    shipping_status = models.CharField(choices=STATUS, max_length=100, default='Registered', verbose_name="وضعیت")
    address = models.ForeignKey(Address, on_delete=models.CASCADE, related_name='orders', verbose_name="آدرس")
    ref_id = models.CharField(max_length=128, blank=True, null=True, verbose_name="کد رهگیری پرداخت اینترنتی")
    additional = models.TextField(verbose_name="یاداشت سفارش", blank=True, null=True)
    receive_factor = models.BooleanField(default=True, blank=True, null=True, verbose_name='دریافت فاکتور')
    total_price = models.PositiveBigIntegerField(verbose_name='قیمت کل')
    total_price_after_discount = models.PositiveBigIntegerField(verbose_name='قیمت کل بعد از تخفیف', default=0)
    discount_price = models.PositiveBigIntegerField(verbose_name='مقدار تخفیف', default=0)
    delivery_option = models.CharField(verbose_name='روش ارسال', choices=DELIVERY_OPTIONS, max_length=10, null=True, blank=True)
    delivery_cost = models.PositiveBigIntegerField(verbose_name='هزینه ارسال', default=0)
    card_number = models.CharField(max_length=4, verbose_name='چهار رقم آخر شماره کارت', blank=True, null=True)
    send_date = models.CharField(max_length=400, verbose_name='زمان ارسال')
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='کوپن استفاده شده')

    class Meta:
        ordering = ('-created_at', '-paid_time')
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارشات'

    def __str__(self):
        return f'{self.first_name} {self.last_name} - {self.ref_id}'

    @property
    def get_full_name(self):
        return self.first_name + " " + self.last_name

    @property
    def get_status(self):
        try:
            if self.shipping_status:
                return dict(self.STATUS)[self.shipping_status]
            return 'بدون وضعیت'
        except:
            return 'نامشخص'

    @property
    def get_delivery_option(self):
        if self.delivery_option:
            return dict(self.DELIVERY_OPTIONS)[self.delivery_option]
        return '-'

    @property
    def get_factor_url(self):
        return reverse('orders:factor_view', args=(self.pk,))


    def get_absolute_url(self):
        return reverse('accounts:profile_order_detail', kwargs={'pk': self.id})

    def get_absolute_url_for_admin(self):
        return reverse("order:admin_order_detail", kwargs={'pk': self.id})

    def get_total_cost(self):
        return self.get_total_cost_without_delivery() + int(self.delivery_cost)

    def get_total_cost_without_delivery(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_total_cost_after_discount(self):
        return self.get_total_cost() - (self.get_total_cost() - self.total_price_after_discount)

    @property
    def get_paid_time(self):
        if self.paid_time:
            return datetime2jalali(self.paid_time).strftime('%H:%M - %Y/%m/%d')
        return '-'
    
    def get_created_at(self):
        return datetime2jalali(self.created_at).strftime('%H:%M - %Y/%m/%d')

    def show_shipping_status(self):
        return dict(self.STATUS)[self.shipping_status]

    def show_paid(self):
        if self.is_paid:
            return True
        else:
            return False

    show_paid.boolean = True
    show_paid.short_description = "وضعیت پرداخت"

    def show_all_products(self):
        products = self.items.all().values_list('product__title', flat=True)
        return ', '.join(products)



# ---------------------- Order Item Model ---------------------
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="سفارش مربوطه")
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='order_items')
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.RESTRICT, verbose_name="محصول مربوطه")
    price = models.PositiveIntegerField(verbose_name="قیمت")
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")
    product_price = models.PositiveIntegerField(null=True, blank=True)

    single_quantity = models.PositiveIntegerField(default=0, verbose_name="تعداد تک")
    pack_quantity = models.PositiveIntegerField(default=0, verbose_name="تعداد کارتن")

    single_product_price = models.PositiveIntegerField(default=0, verbose_name="قیمت تک محصول")
    pack_product_price = models.PositiveIntegerField(default=0, verbose_name="قیمت کارتن محصول")


    class Meta:
        verbose_name = "آیتم"
        verbose_name_plural = "آیتم ها"

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        return self.price
    
