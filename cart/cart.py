from django.conf import settings
from products.models import Product, Coupon,WPCustomer
from django.contrib import messages
from django.utils import timezone
from django.db.models import F
from orders.models import Order
from django.db import transaction  # Add this import statement
from datetime import datetime


class Cart:
    def __init__(self, request):
        self.request = request
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart
        self.coupon = self.session.get('coupon')  # Initialize the coupon attribute
        self.coupon_applied = self.session.get('coupon_applied', False)  # Get coupon_applied from session
        self.user = getattr(request, 'user', None)  # Initialize user attribute

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()

        for product in products:
            item = cart[str(product.id)]
            self._populate_item(item, product)
            yield item

    def __len__(self):
        return sum(int(item['single_quantity']) + int(item['pack_quantity']) for item in self.cart.values())

    def add(self, product, product_type, quantity=0, price=None, weight=None):
        product_id = str(product.id)
        if product_type not in ['single', 'pack']:
            return

        available_stock = getattr(product, f"{product_type}_stock", 0)

        if product_id not in self.cart:
            self.cart[product_id] = {
                'single_quantity': 0,
                'pack_quantity': 0,
                'single_price': price if product_type == 'single' else 0,
                'pack_price': price if product_type == 'pack' else 0,
                'single_weight': product.weight if product_type == 'single' else 0,
                'pack_weight': product.pack_weight if product_type == 'pack' else 0,
                'product_type': product_type,
                'added_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Add timestamp

            }

        new_quantity = self.cart[product_id][f'{product_type}_quantity'] + quantity
        if new_quantity > available_stock:
            new_quantity = available_stock
            messages.error(self.request,
                           f"خطا: تعداد محصول '{product.title}' بیشتر از موجودی فروشگاه است. حداکثر موجودی {available_stock} است")

        self.cart[product_id][f'{product_type}_quantity'] = new_quantity
        self._reset_coupon()

        self.save()


    def _reset_coupon(self):
        self.coupon_applied = False
        self.session['coupon'] = None

    def update_quantity(self, product, single_quantity=0, pack_quantity=0):
        product_id = str(product.id)

        if product_id in self.cart:
            if single_quantity == 0 and pack_quantity == 0:
                self.remove(product)
                messages.success(self.request, f"محصول '{product.title}' از سبد خرید حذف شد")
                return

            self.cart[product_id]['single_quantity'] = max(0, single_quantity)
            self.cart[product_id]['pack_quantity'] = max(0, pack_quantity)

            available_single_stock = product.single_stock
            available_pack_stock = product.pack_stock

            if single_quantity > available_single_stock:
                self.cart[product_id]['single_quantity'] = available_single_stock
                messages.error(self.request,
                               f"خطا: تعداد محصول '{product.title}' بیشتر از موجودی فروشگاه است. حداکثر تعداد {available_single_stock} تا است")

            if pack_quantity > available_pack_stock:
                self.cart[product_id]['pack_quantity'] = available_pack_stock
                messages.error(self.request,
                               f"خطا: تعداد محصول '{product.title}' بیشتر از موجودی فروشگاه است. حداکثر تعداد {available_pack_stock} تا است")
            self._reset_coupon()
            self.save()
            messages.success(self.request, "تعداد با موفقیت به روز شد")

    def calculate_discounted_price(self, product, single_quantity=0, pack_quantity=0):
        single_price = product.single_discounted_price * single_quantity
        pack_price = product.pack_discounted_price * pack_quantity
        return single_price + pack_price

    def calculate_base_price(self, product, single_quantity=0, pack_quantity=0):
        single_price = product.single_price * single_quantity
        pack_price = product.pack_price * pack_quantity
        return single_price + pack_price

    def calculate_weight(self, product, single_quantity=0, pack_quantity=0):
        pack_weight = product.pack_weight / 1000.0 if product.pack_weight else 8.0
        single_weight = product.weight / 1000.0 if product.weight else 0.8
        return (pack_weight * pack_quantity) + (single_weight * single_quantity)

    def base_single_product_price(self, product):
        return product.single_price

    def single_product_price(self, product):
        return product.single_discounted_price

    def base_pack_product_price(self, product):
        return product.pack_price

    def pack_product_price(self, product):
        return product.pack_discounted_price

    def save(self):
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session['coupon_applied'] = self.coupon_applied  # Save coupon_applied in session
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        self.session[settings.CART_SESSION_ID] = {}
        self.session.modified = True

    def get_total_price(self):
        total_price = sum(
            self.calculate_discounted_price(Product.objects.get(id=item['product_id']), item['single_quantity'],
                                            item['pack_quantity']) for item in self.cart.values())
        return total_price

    def get_total_price_after_discount(self):
        # Calculate the total price before any discounts
        total_price = self.get_total_price()

        if self.coupon_applied:
            total_price = max(total_price - self.coupon['discount'], 0)

        return total_price

    def coupon_discount(self):
        if self.coupon_applied:
            return self.coupon['discount']
        return None


    def get_total_price_without_discount(self):
        return sum(self.calculate_base_price(Product.objects.get(id=item['product_id']), item['single_quantity'],
                                             item['pack_quantity']) for item in self.cart.values())

    def get_total_weight(self):
        return sum(self.calculate_weight(Product.objects.get(id=item['product_id']), item['single_quantity'],
                                         item['pack_quantity']) for item in self.cart.values())

    def get_len(self):
        return len(self)

    def get_total_discount_difference(self):
        return self.get_total_price_without_discount() - self.get_total_price_after_discount()

    def apply_coupon(self, code):
        try:
            coupon = self._get_valid_coupon(code)
            user_condition = coupon.user_condition
            coupon_type = coupon.coupon_type
            total_price = self.get_total_price()  # Calculate the total price before any discounts

            if user_condition == 'MIN_PURCHASES_3':
                if not self.three_buy_customer():
                    return None, None, self._get_three_buy_message()
            if user_condition == 'MIN_PURCHASES_1':
                if not self.one_buy_customer():
                    return None, None, self._get_one_buy_message()
            elif user_condition == 'NEW_USERS_1_MONTH':
                pass

            if coupon_type == 'PRICE_BASE':
                # Apply tiered discount based on the total price
                if total_price >= 10_000_000:
                    discount = 500_000  # 500,000 discount
                elif total_price >= 6_000_000:
                    discount = 300_000  # 300,000 discount
                elif total_price >= 3_000_000:
                    discount = 150_000  # 150,000 discount
                else:
                    self._reset_coupon()
                    return None, None, 'برای استفاده از این کد باید حداقل 3 میلیون تومان خرید کنید'
                # Now apply the coupon with the modified discount
                discounted_price = max(total_price - discount, 0)
                self._save_coupon_details(code, discount, discounted_price)
                return discount, discounted_price, f"تخفیف {discount} تومان اعمال شد."

            if self._has_used_coupon(code):
                self._reset_coupon()
                return None, None, 'شما قبلا از این کوپن استفاده کرده‌اید'

            if not self._is_coupon_applicable(coupon):
                self._reset_coupon()
                return None, None, 'این کوپن برای محصولات سفارش شما قابل اعمال نیست'

            discount, discounted_price = self._apply_coupon(coupon)
            self._save_coupon_details(code, discount, discounted_price)

            return discount, discounted_price, f"تخفیف {discount} تومان اعمال شد."

        except Coupon.DoesNotExist:
            self._reset_coupon()
            return None, None, "کد تخفیف نامعتبر است یا منقضی شده است."
        except Coupon.MultipleObjectsReturned:
            self._reset_coupon()
            return None, None, "خطایی رخ داده است، لطفا مجددا تلاش کنید."
        except Exception as e:
            self._reset_coupon()
            return None, None, f"خطایی رخ داده است: {str(e)}"

    def three_buy_customer(self):
        if self.user:
            purchase_count = Order.objects.filter(user=self.user, is_paid=True).count()
            return purchase_count > 3
        return True

    def _get_three_buy_message(self):
        if self.user:
            purchase_count = Order.objects.filter(user=self.user, is_paid=True).count()
            return f" برای استفاده از این کوپن، باید بیش از 3 بار خرید موفقیت‌آمیز داشته باشید. تعداد خرید شما تا به حال: {purchase_count}"
        return ""

    def one_buy_customer(self):
        if self.user:
            try:
                # Check user phone with WordPress customers
                wp_customer = WPCustomer.objects.get(phone=self.user.phone)
            except WPCustomer.DoesNotExist:
                wp_customer = None

            # Check if the user has more than one paid order
            purchase_count = Order.objects.filter(user=self.user, is_paid=True).count()

            if wp_customer or purchase_count > 1:
                return True
        return False

    def _get_one_buy_message(self):
        if self.user:
            return "برای استفاده از این کد تخفیف باید یک سابقه خرید داشته باشید"
        return ""

    def _has_used_coupon(self, code):
        return Order.objects.filter(user=self.user, coupon__code=code).exists()

    def _get_valid_coupon(self, code):
        return Coupon.objects.get(
            code=code,
            active=True,
            valid_from__lte=timezone.now(),
            valid_to__gte=timezone.now(),
            times_used__lt=F('usage_limit')
        )

    def _is_coupon_applicable(self, coupon):
        # If no applicable products or categories are specified, the coupon is applicable
        if not coupon.applicable_products.exists() and not coupon.applicable_categories.exists():
            return True
        product_ids = self.cart.keys()
        cart_products = Product.objects.filter(id__in=product_ids)
        for product in cart_products:
            if (coupon.applicable_products.filter(id=product.id).exists() or coupon.applicable_categories.filter(id__in=product.product_categories.all()).exists()):
                return True
        return False

    def _apply_coupon(self, coupon):
        discount = coupon.discount
        total_price = self.get_total_price()
        discounted_price = max(total_price - discount, 0)
        return discount, discounted_price

    def _save_coupon_details(self, code, discount, discounted_price):
        self.session['coupon'] = {
            'code': code,
            'discount': discount,
            'discounted_price': discounted_price,
        }
        self.coupon_applied= True
        self.save()



    def _populate_item(self, item, product):
        item['product_id'] = product.id
        item['title'] = product.title
        item['image'] = product.image.url
        item['base_single_product_price'] = self.base_single_product_price(product)
        item['single_product_price'] = self.single_product_price(product)
        item['base_pack_product_price'] = self.base_pack_product_price(product)
        item['pack_product_price'] = self.pack_product_price(product)
        item['total_base_price'] = self.calculate_base_price(product, item['single_quantity'], item['pack_quantity'])
        item['total_price'] = self.calculate_discounted_price(product, item['single_quantity'], item['pack_quantity'])
        item['total_weight'] = self.calculate_weight(product, item['single_quantity'], item['pack_quantity'])
        item['item_pack_stock'] = product.pack_stock
        item['item_single_stock'] = product.single_stock