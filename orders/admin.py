from django.contrib import admin
from .models import Order, OrderItem, Address
from django.http import HttpResponse
from django.utils.html import format_html
from django.urls import reverse
import openpyxl
from openpyxl.utils import get_column_letter
from jalali_date import datetime2jalali, date2jalali
from openpyxl import Workbook
from accounts.models import User
from collections import OrderedDict

from django.utils import timezone

def export_paid_users_to_excel(modeladmin, request, queryset):
    # Create an in-memory output file for the new workbook.
    output = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    output['Content-Disposition'] = 'attachment; filename=paid_users.xlsx'

    # Create a workbook and add a worksheet.
    wb = Workbook()
    ws = wb.active
    ws.title = "کاربران با سابقه خرید"

    # Define the column headers
    columns = ['نام', 'نام خانوادگی', 'تلفن', 'ایمیل']

    # Write the column headers to the worksheet
    for col_num, column_title in enumerate(columns, 1):
        ws.cell(row=1, column=col_num, value=column_title)

    # Get all paid orders
    paid_orders = Order.objects.filter(is_paid=True).values_list('first_name', 'last_name', 'phone')

    # Use an OrderedDict to maintain the order and uniqueness of phone numbers
    unique_orders = list(
        OrderedDict((phone, (first_name, last_name, phone)) for first_name, last_name, phone in paid_orders).values())

    # Write user data to the worksheet
    for row_num, row_data in enumerate(unique_orders, 2):
        for col_num, cell_value in enumerate(row_data, 1):
            ws.cell(row=row_num, column=col_num, value=cell_value)

    # Save the workbook to the HttpResponse
    wb.save(output)
    return output

export_paid_users_to_excel.short_description = "خروجی اکسل کاربران با سابقه خرید"
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product', ]

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product',)

# Custom admin action to export orders as Excel
def export_as_excel(modeladmin, request, queryset):
    # Create an in-memory output file for the new workbook.
    # Get the date for file name
    now = timezone.now()
    jalali_now = datetime2jalali(now).strftime('%Y-%m-%d_%H-%M-%S')
    filename = f'orders_{jalali_now}.xlsx'

    output = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    output['Content-Disposition'] = f'attachment; filename={filename}'

    # Create a workbook and add a worksheet.
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'سفارشات'

    # Set the sheet view to RTL
    ws.sheet_view.rightToLeft = True

    # Define the titles for columns
    columns = [
        'کد سفارش', 'نام کامل', 'تلفن', 'کاربر', 'تاریخ پرداخت', 'پرداخت شده', 'وضعیت ارسال',
        'کد رهگیری پرداخت اینترنتی', 'قیمت بدون تخفیف', 'قیمت نهایی', 'تخفیف',
        'نحوه ارسال', 'هزینه ارسال', 'تاریخ ارسال', 'کد تخفیف', 'توضیحات'
    ]
    ws.append(columns)
    # Adjust column widths
    column_widths = [15, 15, 15, 10, 20, 10, 15, 15, 15, 15, 15, 15, 10, 20, 10, 30]
    for i, column_width in enumerate(column_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = column_width

    # Loop through queryset and write data to the worksheet
    for order in queryset:
        row = [
            order.code,
            f'{order.first_name} {order.last_name}',
            order.phone,
            order.user.username  if order.user.username else order.user.first_name if order.user.first_name else order.user.phone ,
            order.get_paid_time if order.get_paid_time else '',
            'بله' if order.is_paid else 'نه',
            order.get_status,
            order.ref_id,
            order.total_price,
            order.total_price_after_discount,
            order.discount_price,
            order.get_delivery_option,
            order.delivery_cost,
            order.send_date,
            order.coupon.code if order.coupon else '',
            order.addintial,

        ]
        ws.append(row)
        print(order.user.username)

    # Save the workbook
    wb.save(output)
    return output

export_as_excel.short_description = "دانلود اکسل سفارش های انتخاب شده"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['code', 'first_name', 'last_name', 'phone', 'get_created_at', 'is_paid', 'shipping_status',
                    'get_paid_time', 'get_factor']
    inlines = [OrderItemInline, ]
    search_fields = ['code', 'first_name', 'last_name', 'phone', 'user__phone']
    actions = [export_as_excel,export_paid_users_to_excel]
    list_filter = ['is_paid', 'user', 'delivery_cost', 'delivery_option', 'shipping_status']  
    ordering = ('-created_at', )


    def get_factor(self, obj):
        return format_html(
            '<a target="_blank" href="{}">مشاهده فاکتور</a>'.format(reverse('orders:factor_view', args=(obj.pk,))))

    get_factor.short_description = "فاکتور"

    def get_created_at(self, obj):
        return obj.get_created_at()

    get_created_at.short_description = "تاریخ ایجاد"

    def get_paid_time(self, obj):
        return obj.get_paid_time

    get_paid_time.short_description = "زمان پرداخت"

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'state', 'city', 'street', 'latitude', 'longitude']
