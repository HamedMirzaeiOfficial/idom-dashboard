from django.contrib import admin
from jalali_date import datetime2jalali
from jalali_date.admin import ModelAdminJalaliMixin
from openpyxl import Workbook
from django.conf import settings
from .models import (Product, Coupon, ProductCategory, ProductGalleryImage,
                    ProductComment, ProductTag, Property,WPCustomer)
from django.http import HttpResponse
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font


class ProductGalleryImageInline(admin.TabularInline):
    model = ProductGalleryImage
    extra = 3  # تعداد فیلدهای خالی برای اضافه کردن تصاویر به گالری

class PropertyInline(admin.TabularInline):
    model = Property
    fields = ('name', 'value')

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'value')
    search_fields = ('name', 'value')


@admin.register(Product)
class ProductAdmin(ModelAdminJalaliMixin, admin.ModelAdmin):
    # get jalali date time from creation datetime
    list_display = ('title', 'single_price', 'pack_price', 'get_created_at_jalali', 'get_updated_at',
                    'availability', 'is_active',)
    list_filter = ('is_active', 'product_categories', )
    search_fields = ('title', 'meta_title', 'single_price', 'pack_price',)
    inlines = [ProductGalleryImageInline, PropertyInline]
    actions = ['export_as_excel']

    def availability(self, Product):
        if Product.single_stock or Product.pack_stock:
            if Product.single_stock and Product.pack_stock:
                return 'موجود'
            elif Product.single_stock:
                return 'موجود (تک)'
            elif Product.pack_stock:
                return 'موجود (کارتن)'
        else:
            return 'ناموجود'

    availability.short_description = 'موجودی'

    def export_as_excel(self, request, queryset):
        """
        Custom admin action to export selected products' titles, categories, and image links to an Excel file.
        """
        # Create a workbook and sheet
        wb = Workbook()
        ws = wb.active
        ws.title = "محصولات"

        # Write the header (in Persian)
        ws.append(["شناسه", "نام محصول", "گروه‌های محصول", "لینک عکس"])

        # Loop through selected products
        for product in queryset:
            #condintion for getting only stocked products
            if product.single_stock > 0:
                # Get categories as a comma-separated string
                categories = ", ".join([category.title for category in product.product_categories.all()])

                # Construct the full image URL
                image_url = f'https://smart_app.com{settings.MEDIA_URL}{product.image}' if product.image else ''

                # Append the product data without image URL yet
                row = [
                    product.id,
                    product.title,
                    categories,
                ]
                ws.append(row)

                # Get the current row number
                row_num = ws.max_row

                # Add the image URL as a clickable link in the corresponding cell
                if image_url:
                    ws.cell(row=row_num, column=4).value = image_url  # Set value to URL
                    ws.cell(row=row_num, column=4).hyperlink = image_url  # Set the hyperlink
                    ws.cell(row=row_num, column=4).font = Font(color="0000FF", underline="single")  # Make it look like a clickable link

        # Adjust the column width for readability
        for col in range(1, 5):
            column_letter = get_column_letter(col)
            ws.column_dimensions[column_letter].width = 20

        # Create an HTTP response with Excel content
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=products_export_fa.xlsx'

        # Save the workbook to the response
        wb.save(response)

        return response

    export_as_excel.short_description = "استخراج عناوین، گروه‌ها و لینک عکس به اکسل"

    @admin.display(description='تاریخ ایجاد محصول')
    def get_created_at_jalali(self, obj):
        return datetime2jalali(obj.created_at).strftime('%y/%m/%d _ %H:%M:%S')
    # Define a custom function to hide the product_type field
    def get_exclude(self, request, obj=None):
        exclude = super().get_exclude(request, obj)
        return exclude + ('product_type',) if exclude else ('product_type',)


@admin.register(ProductCategory)
class ProductCategoryAdmin(ModelAdminJalaliMixin, admin.ModelAdmin):
    # get jalali date time from creation datetime
    list_display = ('title', 'get_products_count', 'get_created_at_jalali', 'is_active')
    list_filter = ('is_active', )
    search_fields = ('title', 'meta_title',)

    @admin.display(description='تاریخ ایجاد محصول')
    def get_created_at_jalali(self, obj):
        return datetime2jalali(obj.created_at).strftime('%y/%m/%d _ %H:%M:%S')

    @admin.display(description='تعداد محصولات')
    def get_products_count(self, obj):
        return obj.products.count()


class ProductCommentAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_by','created_at','product','active')
    list_filter = ['active', 'created_at']  # فیلتر کردن بر اساس وضعیت فعال بودن کامنت
    search_fields = ['body']
    actions = ['activate_comments', 'deactivate_comments']  # اضافه کردن اکشن‌های تایید و عدم تایید
    list_display_links = ['email', ]

    def activate_comments(self, request, queryset):
        queryset.update(active=True)
    activate_comments.short_description = "تایید کامنت‌های انتخاب‌شده"

    def deactivate_comments(self, request, queryset):
        queryset.update(active=False)
    deactivate_comments.short_description = "عدم تایید کامنت‌های انتخاب‌شده"

admin.site.register(ProductComment, ProductCommentAdmin)
admin.site.register(WPCustomer)

@admin.register(ProductTag)
class ProductTagAdmin(admin.ModelAdmin):
    list_display = ('title', 'views', 'slug')
    search_fields = ('title', )

@admin.register(Coupon)
class Coupondmin(admin.ModelAdmin):
    list_display = ( 'code', 'active', 'valid_from', 'valid_to')

