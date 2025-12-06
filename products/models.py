from django.db import models
from django.utils import timezone
from django_ckeditor_5.fields import CKEditor5Field
from django.utils.text import slugify
from django.urls import reverse
from jalali_date import datetime2jalali, date2jalali
from accounts.models import User
from main.models import SEO
from django.db.models import Avg
import re
import random
import string


PRODUCT_TYPE_CHOICES = (
    ('single', 'Single Product'),
    ('pack', 'Pack Product'),
)

class PublishedManager(models.Manager):
    def get_queryset(self):
        return super(PublishedManager, self).get_queryset().filter(is_active=True)

class Product(models.Model):
    views = models.PositiveIntegerField (default=0, verbose_name="بازدیدها")
    phone_order_only = models.BooleanField(default=False, verbose_name='فقط سفارش تلفنی')
    meta_title = models.CharField(verbose_name='meta title', max_length=250)
    meta_description = models.TextField(verbose_name='meta description', max_length=200)  
    slug = models.SlugField(max_length=500, blank=True, null=True, unique=True, \
                            allow_unicode=True, verbose_name='پیوند یکتا')
    image = models.ImageField(verbose_name='عکس', upload_to='product/product_pictures/')
    title = models.CharField(verbose_name='نام محصول', max_length=100)
    description = CKEditor5Field(verbose_name='توضیحات', config_name='default')
    single_price = models.PositiveIntegerField(verbose_name='قیمت تک', default=0)
    pack_price = models.PositiveIntegerField(verbose_name='قیمت کارتن', 
                                             blank=True,null=True, default=0 )
    single_discounted_price = models.PositiveIntegerField(verbose_name='قیمت تخفیف دار تک', blank=True, null=True)
    pack_discounted_price = models.PositiveIntegerField(verbose_name='قیمت تخفیف دار کارتن', 
                                                        blank=True, null=True, default=0)
    single_stock = models.PositiveIntegerField(verbose_name='موجودی تک', )
    pack_stock = models.PositiveIntegerField(verbose_name='موجودی کارتن',null=True, blank=True)
    related_products = models.ManyToManyField(verbose_name='محصولات مرتبط', to='self', blank=True)
    product_categories = models.ManyToManyField(verbose_name='گروه های محصول', to='products.ProductCategory', related_name='products')
    created_at = models.DateTimeField(verbose_name='تاریخ ایجاد', default=timezone.now)
    updated_at = models.DateTimeField(verbose_name='اخرین تغییر', auto_now=True)
    tags = models.ManyToManyField('ProductTag', related_name='ProductTag', blank=True, verbose_name="هشتگ‌ها")
    is_active = models.BooleanField(verbose_name='وضعیت محصول', default=True)
    product_type = models.CharField(verbose_name='نوع محصول', choices=PRODUCT_TYPE_CHOICES, default='single', max_length=10)
    weight = models.PositiveIntegerField(verbose_name='وزن', null=True, blank=True)
    pack_weight = models.PositiveIntegerField(verbose_name='وزن کارتن', null=True, blank=True)

    # Model managers
    objects = models.Manager()  # The default manager.
    published = PublishedManager()
    

    # when we delete an object just change the "is_active" fields in database to False
    def delete(self, using=None, keep_parents=False):
        try:
            self.is_active = False
            self.save()
        except:
            super().delete(using, keep_parents)

    def save(self, *args, **kwargs):
        if not self.single_discounted_price:
            self.single_discounted_price = self.single_price
        
        if not self.pack_discounted_price:
            self.pack_discounted_price = self.pack_price

        if not self.slug:
            value = self.title
            self.slug = slugify(value, allow_unicode=True)
            if self.slug:
                # Convert any numbers in the slug to English
                self.slug = re.sub(r'\d', lambda x: str(int(x.group())), self.slug)
        super(Product, self).save(*args, **kwargs)

    def average_rating(self):
        # Aggregate the average rating from related comments
        average = self.comments.filter(active=True, rating__isnull=False).aggregate(Avg('rating'))['rating__avg']
        # If there are ratings, return the rounded average, otherwise return 0
        if average is not None:
            return round(average)
        else:
            return 5
    

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'لیست محصولات'
        ordering = ('-title', )

    def __str__(self):
        return self.title

    def increment_views(self):
        self.views += 1
        self.save()
        print("new visit added")

    def get_absolute_url(self):
        return reverse("products:product_detail", kwargs={"slug": self.slug})

    @property
    def get_views(self):
        return self.views + 100

    def get_created_at_jalali(self):
        if self.created_at is not None:  # Check if created_at is not None
            return date2jalali(self.created_at).strftime('%Y/%m/%d')
        else:
            return ''  # Return an empty string if created_at is None
    
    def get_updated_at(self):
        return datetime2jalali(self.updated_at).strftime('%H:%M - %Y/%m/%d')
    get_updated_at.short_description = 'آخرین بروزرسانی'

    def average_rating(self):
        average = self.comments.filter(active=True, rating__isnull=False).aggregate(Avg('rating'))['rating__avg']
        if average is not None:
            return round(average)
        else:
            return 5

    def average_rating_without_round(self):
        average = self.comments.filter(active=True, rating__isnull=False).aggregate(Avg('rating'))['rating__avg']
        if average is not None:
            return average
        else:
            return 5

    def outline_star(self):
        return 5 - self.average_rating()
    
    def check_discount_time(self):
        return self.discount_time > timezone.now()


    def get_single_discount_percentage(self):
        """
        Calculate the percentage discount for single price.
        """
        if self.single_price and self.single_discounted_price:
            return round(((self.single_price - self.single_discounted_price) / self.single_price) * 100)
        else:
            return None

    def get_pack_discount_percentage(self):
        """
        Calculate the percentage discount for pack price.
        """
        if self.pack_price and self.pack_discounted_price:
            return round(((self.pack_price - self.pack_discounted_price) / self.pack_price) * 100, 2)
        else:
            return None


    def get_comments_count(self):
        """
        get comments count of a product
        """
        return self.comments.filter(active=True).count()

class Property(models.Model):
    product = models.ForeignKey(Product, null=True, related_name='properties', \
                                on_delete=models.CASCADE, verbose_name="ویژگی")
    name = models.CharField(max_length=100, verbose_name='نام')
    value = models.CharField(max_length=100, verbose_name='مقدار')

    class Meta:
        verbose_name = "ویژگی محصول"
        verbose_name_plural = 'ویژگی های محصول'


class ProductCategory(models.Model):
    created_at = models.DateTimeField(verbose_name='تاریخ ایجاد', auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='اخرین تغییر', auto_now=True)
    parent_category = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories', verbose_name='دسته والد')
    description = CKEditor5Field(config_name='default',verbose_name='توضیحات',null=True,blank=True )
    title = models.CharField(verbose_name='نام دسته محصول', max_length=100)
    slug = models.SlugField(blank=True, null=True, unique=True, \
                            allow_unicode=True, verbose_name='پیوند یکتا')
    picture = models.ImageField(verbose_name='عکس گروه محصول', upload_to='product/covers/', blank=True)
    meta_title = models.CharField(verbose_name='عنوان متا', max_length=200, blank=True, null=True)
    meta_description = models.TextField(verbose_name='توضیحات متا', blank=True, null=True)
    created_at = models.DateTimeField(verbose_name='تاریخ ایجاد', default=timezone.now)
    modified_datetime = models.DateTimeField(verbose_name='اخرین تغییر', auto_now=True)
    views = models.PositiveIntegerField (default=0, verbose_name="بازدیدها")
    is_active = models.BooleanField(verbose_name='وضعیت گروه محصول', default=True)
    index = models.PositiveBigIntegerField(verbose_name='ترتیب قرارگیری در سایت')

    class Meta:
        verbose_name_plural = '   دسته محصولات'
        verbose_name = 'دسته محصول'
        ordering = ('-index', 'title')

    def get_absolute_url(self):
        return reverse("products:products-category", kwargs={"slug": self.slug})


    def save(self, *args, **kwargs):
        if not self.slug:
            value = self.title
            self.slug = slugify(value, allow_unicode=True)
        super(ProductCategory, self).save(*args, **kwargs)

    def __str__(self):
        if self.title:
            return self.title
        return 'Unknown Category'
    
    def increment_views(self):
        self.views += 1
        self.save()

    def get_top_tags(self):
        return self.tags.all().order_by('-views')[:10]

    @property
    def get_views(self):
        return self.views + 100
    
    # when we delete an object just change the "is_active" fields in database to False
    def delete(self, using=None, keep_parents=False):
        try:
            self.is_active = False
            self.save()
        except:
            super().delete(using, keep_parents)

# -------------------------------Product Comments-------------------------------
class ProductComment(models.Model):
    body = models.TextField(max_length=300)
    created_at = models.DateTimeField(verbose_name='Created Date', blank=True, null=True)
    updated_at = models.DateTimeField(verbose_name='Updated Date', auto_now=True) 
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', 
                             related_query_name='کاربر مربوطه', null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='comments', verbose_name='محصول مربوطه')
    active = models.BooleanField(default=False, verbose_name='منتشر شود')
    email = models.EmailField()
    rating = models.PositiveIntegerField(verbose_name='امتیاز', blank=True, null=True)

    objects = models.Manager()  # The default manager.
    published = PublishedManager()  # Our custom manager.

    class Meta:
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'
        ordering = ('-created_at',)

    def __str__(self):
        if self.created_by:
            return self.body + " ---------- " + self.created_by.get_username()
        return "کاربر ناشناس"
    
    def get_created_at(self):
        if self.created_at:
            return datetime2jalali(self.created_at).strftime("%H:%M - %Y/%m/%d")
        else:
            self.created_at = timezone.now()
            self.save()
            return datetime2jalali(self.created_at).strftime("%H:%M - %Y/%m/%d")


    def get_updated_at(self):
        return datetime2jalali(self.updated_at).strftime("%H:%M - %Y/%m/%d")
    get_updated_at.short_description = "آخرین بروزرسانی"
    

    def get_rating(self):
        if self.rating is not None and self.rating != '':
            return round(float(self.rating))
        else:
            return None

    
    def outline_star(self):
        return 5 - self.get_rating()

# ----------------------------Product Gallery -----------------------------------------
class ProductGalleryImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    image = models.ImageField(verbose_name='تصویر گالری', upload_to='product/gallery_images/')

# tags in Products
class ProductTag(SEO, models.Model):
    title = models.CharField(null=True, max_length=225, verbose_name='عنوان')
    description = CKEditor5Field(config_name='default',blank=True, null=True, verbose_name='توضیحات')
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, \
                                    blank=True, null=True, related_name="tags", verbose_name='دسته بندی')
    slug = models.SlugField(max_length=225, blank=True, null=True, \
                            unique=True, allow_unicode=True, verbose_name='پیوند یکتا')
    views = models.PositiveIntegerField(default=0, verbose_name='بازدیدها')
    created_at = models.DateTimeField(verbose_name='Created Date', auto_now_add=True, null=True)
    updated_at = models.DateTimeField(verbose_name='Updated Date', auto_now=True, null=True)

    class Meta:
        verbose_name = 'هشتگ'
        verbose_name_plural = 'هشتگ‌ها'
        ordering = ('-views',)

    # get tag title for tag slugs
    def save(self, *args, **kwargs):
        if not self.slug:
            value = self.title
            self.slug = slugify(value, allow_unicode=True)
        super(ProductTag, self).save(*args, **kwargs)

    def increment_views(self):
        self.views += 1
        if self.category:
            self.category.increment_views()
        self.save()

    def __str__(self):
        return self.title

    @property
    def get_views(self):
        return self.views + 100
    
    def get_absolute_url(self):
        return reverse("products:tag_view", kwargs={"tagname": self.slug})

# ------------------------ProductSearchLog----------------------------------------
class ProductSearchLog(models.Model):
    body = models.TextField(null=True)
    created_at = models.DateTimeField(verbose_name='Created Date', auto_now_add=True)

    class Meta:
        verbose_name_plural = 'تاریخچه سرچ محصولات'
        verbose_name = 'تاریخچه'
        ordering = ('-created_at',)

    def get_short_body(self):
        return self.body[:20]

    def __str__(self):
        return self.get_short_body()

    def get_created_at_jalali(self):
        return date2jalali(self.created_at).strftime('%Y/%m/%d')

# ------------------------------ Coupon --------------------------------------------------
class Coupon(models.Model):

    CONDITION_CHOICES = [
        ('ALL_USERS', 'همه کاربران'),
        ('MIN_PURCHASES_3', 'کاربران با حداقل ۳ سابقه خرید'),
        ('MIN_PURCHASES_1', 'کاربران با سابقه خرید'),
    ]
    TYPE_CHOICES = [
        ('PRICE_BASE', 'بر اساس مبلغ خرید کاربر تخفیف تعیین میشود'),
    ]

    code = models.CharField(max_length=50, unique=True, verbose_name='کد تخفیف', null=True, blank=True,
                            help_text="اگر این فیلد خالی باشد کد به صورت رندوم ساخته خواهد شد")
    valid_from = models.DateTimeField(verbose_name='اعتبار از', default=timezone.now)
    valid_to = models.DateTimeField(verbose_name='اعتبار تا')
    discount = models.PositiveBigIntegerField(verbose_name='مقدار تخفیف', null=True, blank=True)
    usage_limit = models.PositiveIntegerField(verbose_name='حداکثر امکان اعمال', default=1)
    times_used = models.PositiveIntegerField(verbose_name='تعداد اعمال شده', blank=True, null=True, default=0)
    applicable_categories = models.ManyToManyField(ProductCategory, blank=True, related_name='coupons')
    applicable_products = models.ManyToManyField(Product, blank=True, related_name='coupons')
    active = models.BooleanField(default=True, verbose_name='فعال')
    user_condition = models.CharField(
        max_length=50, choices=CONDITION_CHOICES, default='ALL_USERS', verbose_name='شرایط کاربر'
    )
    coupon_type = models.CharField(
        max_length=50, choices=TYPE_CHOICES, verbose_name='نوع کوپن', null=True, blank=True
    )
    class Meta:
        verbose_name = 'تخفیف'
        verbose_name_plural = 'تخفیف‌ها'

    def __str__(self):
        return self.code

    def is_valid(self):
        now = timezone.now()
        return self.valid_from <= now <= self.valid_to and self.times_used < self.usage_limit

    def save(self, *args, **kwargs):
        # Generate a random code if not provided
        if not self.code:
            self.code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

        # make discount 0 because of price base coupon type
        if self.coupon_type =='PRICE_BASE':
            self.discount=0
        super().save(*args, **kwargs)

    def get_valid_from_jalali(self):
        return date2jalali(self.valid_from).strftime('%Y/%m/%d')

    def get_valid_to_jalali(self):
        return date2jalali(self.valid_to).strftime('%Y/%m/%d')


from django.db import models


# ------------------------------ WPCustomer --------------------------------------------------

class WPCustomer(models.Model):
    user_id = models.PositiveIntegerField(unique=True)
    username = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=18, unique=True, null=True, blank=True)
    user_role = models.CharField(max_length=50, default='customer')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    full_name = models.CharField(max_length=200)
    nickname = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    orders = models.PositiveIntegerField(blank=True, null=True)
    money_spent = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    date_registered = models.DateTimeField()
    biographical_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.full_name} ({self.username})"
