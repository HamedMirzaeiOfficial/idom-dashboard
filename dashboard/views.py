from django.db.models.aggregates import Sum, Count
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views import generic
from .models import *
from orders.models import *
from products.models import *
from accounts.models import *
from accounts.mixins import *
from django.db.models import Q, Count
from django.http import HttpResponse
from jalali_date import datetime2jalali, date2jalali
from datetime import datetime, timedelta
import csv, xlwt
import pandas as pd
from django.contrib import messages
from .models import SellControl
from .forms import SellControlForm
from main.models import ContactMessage


# --------------------------------- Home View ---------------------------------
class HomeView(LoginRequiredMixin, AdminAccessMixin, generic.TemplateView):
    template_name = 'dashboard/index.html'
    

# --------------------------------- Orders View ---------------------------------
class OrderView(LoginRequiredMixin, AdminAccessMixin, generic.ListView):
    model = Order
    template_name = 'dashboard/orders/orders.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_shared_context(self, context):
        context["object_name_fa"] = 'سفارش'
        context["object_name_fa_plural"] = 'سفارشات'
        context['objects_count'] = Order.objects.count()
        context['users'] = User.objects.all()
        context['shipping_status_list'] = Order.STATUS
        context['delivery_option_list'] = Order.DELIVERY_OPTIONS
        return context

    def get_context_data(self, **kwargs) -> dict[str]:
        context = super().get_context_data(**kwargs)
        context["object_name_fa"] = 'سفارش'
        context["object_name_fa_plural"] = 'سفارشات'
        context['objects_count'] = self.get_queryset().count()
        context['users'] = User.objects.all()
        context['address_list'] = Address.objects.all()
        context['shipping_status_list'] = Order.STATUS
        context['delivery_option_list'] = Order.DELIVERY_OPTIONS
        return context
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user_filter_id = self.request.GET.get('user_filter', None) 
        is_paid = self.request.GET.get('is_paid', None) 
        status = self.request.GET.get('status', None)
        delivery_option = self.request.GET.get('delivery_option', None)
        search = self.request.GET.get('search', None)


        if user_filter_id and user_filter_id != 'all':
            queryset = queryset.filter(user__id=user_filter_id)

        if is_paid and is_paid != 'None':
            is_paid = is_paid == 'True'
            queryset = queryset.filter(is_paid=is_paid)

        if status and status != 'all':
            queryset = queryset.filter(shipping_status=status)

        if delivery_option and delivery_option != 'all':
            queryset = queryset.filter(delivery_option=delivery_option)

        if search:
            queryset = queryset.filter(Q(code__icontains=search))

        return queryset


class OrderUpdateView(LoginRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    model = Order
    fields = ('first_name', 'last_name', 'user', 'phone', 'is_paid',
              'shipping_status', 'address', 'ref_id', 'additional', 
              'total_price', 'total_price_after_discount', 'discount_price', 
              'delivery_option', 'delivery_cost', 'send_date')
    
    template_name = 'dashboard/orders/orders.html'
    success_message = 'تغییرات ثبت گردید'

    def get_success_url(self):
        return reverse('dashboard:orders') 

    def form_valid(self, form):
        # Ensure the boolean fields are correctly handled
        is_paid_value = self.request.POST.get('is_paid')
        form.instance.is_paid = is_paid_value == 'True'
        
        return super().form_valid(form)

    def form_invalid(self, form):
        # Add errors to messages
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{form.fields[field].label}: {error}")

        return self.form_invalid_redirect()

    def form_invalid_redirect(self):
        return redirect(reverse('dashboard:orders'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name_fa'] = 'سفارش'
        context['object_name_fa_plural'] = 'سفارشات'
        context['users'] = User.objects.all()
        context['shipping_status_list'] = Order.STATUS
        context['delivery_option_list'] = Order.DELIVERY_OPTIONS
        return context


# --------------------------------- Products View ---------------------------------
class ProductView(LoginRequiredMixin, AdminAccessMixin, generic.ListView):
    model = Product
    template_name = 'dashboard/products/products.html'
    context_object_name = 'products'
    paginate_by = 10

    def get_context_data(self, **kwargs) -> dict[str]:
        context = super().get_context_data(**kwargs)
        context["object_name_fa"] = 'محصول'
        context["object_name_fa_plural"] = 'محصولات'
        context['objects_count'] = self.get_queryset().count()
        context['categories'] = ProductCategory.objects.all()
        return context

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('search', None)
        category_slug = self.request.GET.get('category', None)
        is_active = self.request.GET.get('is_active', None)
        if is_active and is_active != 'None':
            print("tes")
            is_active = is_active == 'True'
            queryset = queryset.filter(is_active=is_active)
        
        if category_slug and category_slug != 'all':
            print("r")
            category_object = get_object_or_404(ProductCategory, slug=category_slug)
            queryset = queryset.filter(product_categories__in=[category_object])
        
        if search:
            queryset = queryset.filter(title__contains=search)

        return queryset


class ProductCreateView(LoginRequiredMixin, SuccessMessageMixin, generic.CreateView):
    model = Product
    fields = ('meta_title', 'meta_description', 'slug', 'image', 'title', 'description',
              'single_price', 'pack_price', 'single_discounted_price', 'pack_discounted_price' ,
              'single_stock', 'pack_stock', 'related_products', 'product_categories', 'is_active', 
              'weight', 'pack_weight')
    template_name = 'dashboard/products/products.html'
    success_message = 'کوپن با موفقیت ایجاد شد'

    def get_success_url(self):
        return reverse('dashboard:products')  

    def form_invalid(self, form):
        # Add errors to messages
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{form.fields[field].label}: {error}")

        # Store form data in session
        self.request.session['invalid_form_data'] = form.data

        return self.form_invalid_redirect()

    def form_invalid_redirect(self):
        return redirect(reverse('dashboard:products'))

    def get_initial(self):
        # Populate form with session data if available
        initial = super().get_initial()
        if 'invalid_form_data' in self.request.session:
            initial.update(self.request.session.pop('invalid_form_data'))
        return initial


class ProductUpdateView(LoginRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    model = Product
    fields = ('meta_title', 'meta_description', 'slug', 'image', 'title', 'description',
              'single_price', 'pack_price', 'single_discounted_price', 'pack_discounted_price' ,
              'single_stock', 'pack_stock', 'related_products', 'product_categories', 'is_active', 
              'weight', 'pack_weight')
    template_name = 'dashboard/products/products.html'
    success_message = 'تغییرات ثبت گردید'

    
    def get_success_url(self):
        return reverse('dashboard:products')  

    def form_invalid(self, form):
        # Add errors to messages
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{form.fields[field].label}: {error}")

        return self.form_invalid_redirect()

    def form_invalid_redirect(self):
        return redirect(reverse('dashboard:products'))


# --------------------------------- Coupons View ---------------------------------
class CouponView(LoginRequiredMixin, AdminAccessMixin, generic.ListView):
    model = Coupon
    template_name = 'dashboard/coupons/coupons.html'
    context_object_name = 'coupons'
    paginate_by = 50

    def get_context_data(self, **kwargs) -> dict[str]:
        context = super().get_context_data(**kwargs)
        context["object_name_fa"] = 'کوپن تخفیف'
        context["object_name_fa_plural"] = 'کوپن ها'
        context['objects_count'] = self.get_queryset().count()
        context['categories'] = ProductCategory.objects.all().exclude(is_active=False)
        context['products'] = Product.objects.all().exclude(is_active=False)

        return context

    def get_queryset(self):
        queryset= super().get_queryset()
        category_filter = self.request.GET.get('category', None)
        search_filter = self.request.GET.get('search', None)
        active = self.request.GET.get('active', None)


        if category_filter and category_filter != 'all':
            category = get_object_or_404(ProductCategory, slug=category_filter)
            if category:
                queryset = queryset.filter(Q(applicable_categories__in=[category]))

        if active and active != 'all':
            active = active == 'True'
            queryset = queryset.filter(active=active)

        if search_filter:
            queryset = queryset.filter(Q(code__icontains=search_filter))


        return queryset


class CouponCreateView(LoginRequiredMixin, SuccessMessageMixin, generic.CreateView):
    model = Coupon
    fields = ('code', 'active', 'valid_from', 'valid_to', 'times_used', 'applicable_categories',
              'applicable_products', 'usage_limit', 'user_condition', 'discount', 'coupon_type')
    template_name = 'dashboard/coupons/coupons.html'
    success_message = 'کوپن با موفقیت ایجاد شد'

    def get_success_url(self):
        return reverse('dashboard:coupons')  

    def form_invalid(self, form):
        # Add errors to messages
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{form.fields[field].label}: {error}")

        # Store form data in session
        self.request.session['invalid_form_data'] = form.data

        return self.form_invalid_redirect()

    def form_invalid_redirect(self):
        return redirect(reverse('dashboard:coupons'))

    def get_initial(self):
        # Populate form with session data if available
        initial = super().get_initial()
        if 'invalid_form_data' in self.request.session:
            initial.update(self.request.session.pop('invalid_form_data'))
        return initial


class CouponUpdateView(LoginRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    model = Coupon
    fields = ('code', 'active', 'valid_from', 'valid_to', 'times_used', 'applicable_categories',
              'applicable_products', 'usage_limit', 'user_condition', 'discount', 'coupon_type')
    template_name = 'dashboard/coupons/coupons.html'
    success_message = 'تغییرات ثبت گردید'

    def get_success_url(self):
        return reverse('dashboard:coupons')  

    def form_invalid(self, form):
        # Add errors to messages
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{form.fields[field].label}: {error}")

        return self.form_invalid_redirect()

    def form_invalid_redirect(self):
        return redirect(reverse('dashboard:coupons'))


# ----------------------- Sell Control Create/Edit -----------------------
class SellControlCreateEditView(LoginRequiredMixin, DashboardAccessMixin, SuccessMessageMixin, generic.View):
    model = SellControl
    form_class = SellControlForm
    template_name = 'dashboard/sell_control_create_edit.html'
    success_message = 'وضعیت فروش موفقیت ذخیره شد.'

    def get(self, request, *args, **kwargs):
        sell_control = SellControl.objects.first()
        if sell_control:
            form = self.form_class(instance=sell_control)
        else:
            form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        sell_control = SellControl.objects.first()

        if sell_control:
            form = self.form_class(request.POST, instance=sell_control)
        else:
            form = self.form_class(request.POST)
        
        if form.is_valid():
            form.save()
            if sell_control:
                messages.success(request, 'وضعیت فروش موفقیت اپدیت شد.')
            else:
                messages.success(request, 'وضعیت فروش با موفقیت اپدیت شد.')
            return redirect(reverse('dashboard:sell-control-create-edit'))
        else:
            return render(request, self.template_name, {'form': form})


# -------------------------------- Export Excel ----------------------------------
def export_xls(request, model):
    if model == 'customers':
        table_name = 'customers'
        queryset = User.objects.all()
        field_names = ["the_customer_id", "first_name", "last_name", "email", "date_last_active", \
            "date_registered", "city", "state",]
        data = queryset.annotate(the_customer_id=F('customer_id')+100000).values_list(*field_names)
        
    elif model == 'orders':
        table_name = 'orders'
        queryset = Order.objects.all()
        field_names = ["order_id", "created_at__date", "the_customer_id", "the_product_id", \
            "product_qty", "product_net_revenue", "tax_amount", "shipping_amount", \
                "product_gross_revenue", "coupon_amount",]
        data = queryset.annotate(the_customer_id=F('customer_id')+100000,\
            the_product_id=F('product_id')+10000).values_list(*field_names)
        
    elif model == 'products':
        table_name = 'products'
        queryset = Product.objects.all()
        field_names =  ["the_product_id", "type", "title", "categories", "published", \
            "visibility", "tax_status", "special_sale_price", "normal_sale_price"]
        data = queryset.annotate(the_product_id=F('product_id')+10000).values_list(*field_names)

    opts = queryset.model._meta
    today = datetime2jalali(datetime.now()).strftime('date_%Y-%m-%d__time_%H-%M')
    
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = f'attachment; filename={table_name}__{today}.xls'
    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet(table_name)

    # Sheet header, first row
    row_num = 0

    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    field_verbose_names = [field.verbose_name for field in opts.fields if field.name != "id"]

    for col_num in range(len(field_verbose_names)):
        ws.write(row_num, col_num, field_verbose_names[col_num], font_style)

    # Sheet body, remaining rows
    font_style = xlwt.XFStyle()

    for row in data:
        row_num += 1
        for col_num in range(len(row)):
            if row[col_num]:
                ws.write(row_num, col_num, str(row[col_num]), font_style)

    wb.save(response)
    return response


# -------------------------------- Export csv --------------------------------
def download_csv(request, model, *args, **kwargs):
    if request.has_admin_access:
        if model == 'customers':
            queryset = User.objects.all()
            table_name = 'Customers'
        
        elif model == 'orders':
            queryset = Order.objects.all()
            table_name = 'Orders'

        elif model == 'products':
            queryset = Product.objects.all()
            table_name = 'Products'

        elif model == 'customers_group':
            queryset = User.objects.all()
            table_name = 'Customers_group'
        
        today = datetime2jalali(datetime.now()).strftime('date_%Y-%m-%d__time_%H-%M')
        opts = queryset.model._meta
        response = HttpResponse(content_type='text/csv')

        # force download.
        response['Content-Disposition'] = f'attachment;filename={table_name}__{today}.csv'

        response.write(u'\ufeff'.encode('utf8'))
        # the csv writer
        writer = csv.writer(response)
        field_names = [field.name for field in opts.fields]
        for field in field_names:
            if field in ["id"]:
                field_names.remove(field)
        # Write a first row with header information
        writer.writerow(field_names)
        # Write data rows
        for obj in queryset:
            writer.writerow([getattr(obj, field) for field in field_names])
        return response
    
    return render(request, 'error_pages/page_403.html',status=403)


# --------------------------------messages views--------------------------------------
class MessagesView(LoginRequiredMixin, AdminAccessMixin, generic.ListView):
    model = ContactMessage
    template_name = 'dashboard/messages/messages.html'
    context_object_name = 'contact_messages'
    paginate_by = 50

    def get_context_data(self, **kwargs) -> dict[str]:
        context = super().get_context_data(**kwargs)
        context["object_name_fa"] = 'پیام'
        context["object_name_fa_plural"] = 'پیام ها'
        context['objects_count'] = self.get_queryset().count()

        return context
    def get_queryset(self):
        queryset = super().get_queryset()
        search_filter = self.request.GET.get('search', None)
        status_filter = self.request.GET.get('status', None)

        if status_filter:
            if status_filter in dict(ContactMessage.STATUS_CHOICES).keys():
                queryset = queryset.filter(status=status_filter)

        if search_filter:
            queryset = queryset.filter(Q(code__icontains=search_filter))


        return queryset


class MessageDetailView(LoginRequiredMixin, AdminAccessMixin, generic.DetailView):
    model = ContactMessage
    template_name = 'dashboard/messages/message_detail.html'
    context_object_name = 'message'
    def get_context_data(self, **kwargs) -> dict[str]:
        context = super().get_context_data(**kwargs)
        context["object_name_fa"] = 'پیام'
        context["object_name_fa_plural"] = 'پیام ها'

        return context
    def get_object(self):
        obj = super().get_object()
        # Mark as seen if not already seen
        if obj.status == 'not_seen':
            obj.status = 'seen'
            obj.seen_at = timezone.now()
            obj.save()
        return obj