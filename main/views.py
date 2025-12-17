from django.db.models import Q,F
from products.models import Product, ProductCategory, ProductSearchLog 
from article.models import Article
from django.views import generic
from django.shortcuts import render
from datetime import datetime, timedelta
from .forms import ContactForm
from django.contrib import messages
from .models import ContactMessage  
from django.http import *


class EmployeesView(generic.TemplateView):
    template_name = 'main/employees.html'



def handler404(request, exception, template_name="404.html"):
    return render(request, template_name, status=404)


class HomeView(generic.TemplateView):
    template_name = 'main/home.html'
    model = Product

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search_filter = self.request.GET.get('search', None)

        if search_filter:
            # Create a log entry for the search query
            ProductSearchLog.objects.create(body=search_filter)

            # Perform a search and update the context with the results
            products = Product.objects.filter(Q(title__icontains=search_filter))
            context['search_results'] = products



        # Rest of your code to populate the context dictionary
        context["top_products"] = self.get_queryset().order_by('-views')[:12]
        context["best_sell_products"] = self.get_queryset()[:12]
        context["last_products"] = self.get_queryset().order_by('-created_at')[:12]
        context["products_count"] = self.get_queryset().count()
        context['articles'] = Article.objects.filter(publish=True)[:7]
        context['offer_products'] = self.get_queryset().filter(
            (~Q(single_price=F('single_discounted_price')) | ~Q(pack_price=F('pack_discounted_price'))) &
            (Q(single_stock__gt=0) | Q( pack_stock__gt=0))
        )
        return context

    def get_queryset(self):
        queryset = self.model.published.all()
        return queryset

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        return render(request, self.template_name, context)  # Use render to return an HttpResponse object


class AboutView(generic.TemplateView):
    template_name = 'main/about.html'


class EduView(generic.TemplateView):
    template_name = 'main/edu.html'


class PrivicyView(generic.TemplateView):
    template_name = 'main/privacy.html'
    

class Privicy2View(generic.TemplateView):
    template_name = 'main/privacy2.html'


class ContactView(generic.FormView):
    template_name = 'main/contact.html'
    form_class = ContactForm
    success_url = '/success/' 

    def form_valid(self, form):
        name = form.cleaned_data['name']
        email = form.cleaned_data['email']
        phone = form.cleaned_data['phone']
        subject = form.cleaned_data['subject']
        message = form.cleaned_data['message']

        try:
            # ذخیره اطلاعات در مدل ContactMessage
            contact_message = ContactMessage(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message
            )
            contact_message.save()

            # نمایش پیغام موفقیت
            messages.success(self.request, 'پیغام شما با موفقیت ارسال شد.')

        except Exception as e:
            # نمایش پیغام خطا
            messages.error(self.request, 'خطایی در ارسال پیغام رخ داد. لطفا دوباره تلاش کنید.')
            print(e)  # چاپ خطا برای بررسی

        # بازگشت به صفحه فعلی
        return self.render_to_response(self.get_context_data(form=form))


class RobotsView(generic.TemplateView):
    template_name = 'main/robots.html'


class ConfigurationView(generic.TemplateView):
    template_name = 'main/configuration.html'


class EventsView(generic.TemplateView):
    template_name = 'main/events.html'


class EventDetailView(generic.TemplateView):
    template_name = 'main/event_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event_id'] = self.kwargs.get('event_id', 1)
        return context


class TalkToCamerasView(generic.TemplateView):
    template_name = 'main/talk_to_cameras.html'


def import_customers(request):
    with open("/smart_app/main/customers.csv", "r") as file:
        dbframe = pd.read_csv(file,encoding='latin-1')   
        dbframe.fillna('', inplace=True)     
        count = 0
        count_not = 0
        items = []
        bad_items = []
        row = 1
        for column in dbframe.itertuples():
            row += 1
            try:
                customer_id = column.customer_id
                print(customer_id)
                
                # items.append(customer)
            except Exception as e:
                print(e)
                count_not += 1
                bad_items.append({'row':row, 'code': column.code, "error": e})
        
        # try:
        #     if sync_on == 'invertory' and province:
        #         Product.objects.filter(province=province).update(carton_invertory=0, single_invertory=0)
        #     updated = model.objects.bulk_update(items, ['carton_invertory', 'title', 'count_in_box', 'single_unit', 'carton_unit',\
        #                                                 'carton_price', 'single_price', 'single_invertory'])
        #     updated_count = updated
        #     context['success'] = f"{updated} مورد بروزرسانی شد. تعداد خطاها: {count_not}"
        #     context['bad_items'] = bad_items
        #     return render(request, template_name, context)
        # except Exception as e:
        #     context['error'] = f"{e}"
        #     return render(request, template_name, context)
    return HttpResponse('Done.')

