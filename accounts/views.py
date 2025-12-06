# -*- encoding: utf-8 -*-
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy,reverse
from django.contrib.auth import authenticate, login
from .forms import LoginForm, SignUpForm, CustomUserChangeForm,UserProfileForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import VerifyCode, User
from orders.models import Address
from main.services import send_sms
from django.db.models import Q
from django.views import generic
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import EmailMessage
from django.template.loader import get_template
from core.settings import USE_CELERY
from django.utils.decorators import method_decorator
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseRedirect
from sms_ir import SmsIr
from orders.models import Order
from products.models import ProductComment
from django.views.generic import TemplateView



def sms_login_signup_view(request):
    template_name = 'accounts/sms_login_form.html'
    context = {}
    next_url = request.GET.get('next')
    if next_url:
        request.session['next'] = next_url

    if request.method == 'POST':
        phone = request.POST.get('phone', None)
        request.session['phone'] = phone
        if phone:
            the_user = User.objects.filter(phone=phone).first()


            if the_user:
                # User exists, send SMS for login
                try:
                    new_verify_code = VerifyCode.objects.create(user=the_user, subject="phone")
                except Exception as e:
                    context['error'] = "خطا در ایجاد رمز ورود!"
                    return render(request, template_name, context)

                data = {
                    "receptor": the_user.phone,
                    "code": new_verify_code.code
                }

                if send_sms(data, 'phone_verify', the_user, the_user.phone, 678825):
                    return redirect('accounts:sms-login-verification', phone=the_user.phone)
                else:
                    context['error'] = "خطا در ارسال پیامک رمز ورود!"
                    return redirect('accounts:sms-login-verification', phone=the_user.phone)
            else:
                # User doesn't exist, create a new user
                try:
                    the_user = User.objects.create(phone=phone)  # Assuming phone is a field in your User model
                except Exception as e:
                    context['error'] = "خطا در ایجاد حساب کاربری!"
                    return render(request, template_name, context)

                # Generate and send verification code
                try:
                    new_verify_code = VerifyCode.objects.create(user=the_user, subject="phone")
                except Exception as e:
                    context['error'] = "خطا در ایجاد رمز ورود!"
                    return render(request, template_name, context)

                data = {
                    "receptor": the_user.phone,
                    "code": new_verify_code.code,
                }

                if send_sms(data, 'phone_verify', the_user, the_user.phone, 678825):
                    return redirect('accounts:sms-login-verification', phone=the_user.phone)
                else:
                    context['error'] = "خطا در ارسال پیامک رمز ورود!"
                    return redirect('accounts:sms-login-verification', phone=the_user.phone)

        else:
            context['error'] = "شماره تلفن وارد نشده است!"
    return render(request, template_name, context)


def sms_login_verification_view(request, phone):
    template_name = 'accounts/sms_login_confirm.html'
    context = {}

    if request.method == 'POST':
        the_user = User.objects.get(Q(phone=phone))
        verify_code = request.POST.get('verify_code', None)
        if verify_code:
            verify = VerifyCode.objects.filter(user=the_user, subject='phone', status=1)
            if verify.exists():
                verify = verify.last()
                if verify.code == verify_code:
                    verify.attempts += 1
                    verify.status = 2
                    verify.save()
                    login(request, the_user)
                    print(request.session)
                    if 'next' in request.session:
                        return redirect(request.session['next'])

                    messages.success(request, "ورود با موفقیت انجام شد")
                    return redirect("main:home")
                else:
                    verify.attempts += 1
                    if verify.attempts >= 5:
                        verify.status = 0
                    verify.save()
                    context['error'] =  "رمز ورود نامعتبر است!"
                    return render(request, template_name, context)
            else:
                context['error'] =  "رمز ورود منقضی شده است!"
                return render(request, template_name, context)
    return render(request, template_name, context)


# ------------------------------ Signup Views ------------------------------
class SignUpView(generic.View):
    template_name = 'accounts/signup.html'

    def get(self, request, *args, **kwargs):
        form = SignUpForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = SignUpForm(request.POST)
        if form.is_valid():
            the_user = form.save()
            return redirect('accounts:signup-success')
        messages.error(request, "لطفاً اطلاعات را صحیح وارد کنید.")
        return render(request, self.template_name, {'form': form})


class SignUpVerificationView(generic.View):
    template_name = 'accounts/signup_verification.html'

    def get(self, request, user_id, *args, **kwargs):
            user = get_object_or_404(User, id=user_id)
            return render(request, self.template_name, {'user': user})

    def post(self, request, user_id, *args, **kwargs):
        user = get_object_or_404(User, id=user_id)
        verify_code = request.POST.get('verify_code', None)

        if verify_code:
            verify = VerifyCode.objects.filter(user=user, subject='phone', status=1)

            if verify.exists():
                verify = verify.last()

                if verify.code == verify_code:
                    verify.attempts += 1
                    verify.status = 2
                    verify.save()
                    login(request, user)
                    # Redirect to the success URL or the originally intended URL
                    original_referrer = request.session.get('next', None)
                    if original_referrer:
                        # Clear the referrer from session after using it
                        del request.session['next']
                        print(original_referrer)
                        return redirect(original_referrer)
                    return redirect('profiles:home')
                else:
                    verify.attempts += 1
                    if verify.attempts >= 5:
                        verify.status = 0
                    verify.save()
                    messages.error(request, "رمز ورود نامعتبر است!")
                    return render(request, self.template_name, {'user': user})
            else:
                messages.error(request, "رمز ورود منقضی شده است!")
                return redirect('accounts:signup-verification', user_id=user.id)

        return render(request, self.template_name, {'user': user})


@login_required
def send_phone_verification(request):
    the_user = request.user
    new_verify_code = None
    try:
        new_vertify_code = VerifyCode.objects.create(user=the_user, subject="phone")
        print(new_verify_code)
    except Exception as e:
        print(e)
        messages.error(request, "خطا در ایجاد کد تایید!")
        return redirect('accounts:phone-verification-check')
    else:
        data = {
            "receptor": the_user.phone,
            "code": new_vertify_code.code,
        }   

     
        if send_sms(data, 'phone_verify', the_user, the_user.phone, 678825):
            return redirect('accounts:sms-login-verification',  phone=the_user.phone)
        else:
            messages.error(request, "خطا در ارسال پیامک کد تایید!")
            return redirect('accounts:sms-login-verification',  phone=the_user.phone)


# ------------------------------ Profile Views --------------------
@method_decorator(login_required, name='dispatch')
class UserProfileView(generic.View):
    template_name = 'accounts/profile.html'
    success_message = 'آدرس ایجاد گردید'


    def get(self, request):
        user = request.user
        orders = Order.objects.filter(user=user)[0:10]
        form = UserProfileForm(instance=user) 
        return render(request, self.template_name, {'orders': orders, 'user': user, 'form': form})

    def post(self, request):
        user = request.user
        form = UserProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "تغییرات با موفقیت ثبت گردید")

            # Redirect to the profile page after successful form submission
            return redirect('accounts:profile')

        # If form is invalid, render the profile page with the form and any validation errors
        messages.success(request, "خطا در ایجاد تغییرات")

        return render(request, self.template_name, {'user': user, 'form': form})


# ----------------------------- show the last address that used ---
class ProfileAddresses(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        address = None
        try:
            order = Order.objects.order_by('updated_at').filter(user=request.user).last()
            if order:
                address = order.address
            else:
                address = Address.objects.filter(user=request.user).last()
        except Address.DoesNotExist:
            address = None
        return render(request, 'accounts/profile_addresses.html', {'address': address})


# ----------------------------- create address --------------------
class ProfileAddressCreate(LoginRequiredMixin, generic.CreateView, SuccessMessageMixin):
    model = Address
    fields = ['state', 'city', 'street', 'postal_code', \
              'company_name', 'country', 'phone_number','latitude','longitude']
    template_name = 'accounts/profile_address_create_or_update.html'
    success_url = reverse_lazy('accounts:profile_addresses')
    success_message = 'آدرس ایجاد گردید'

    def get_object(self):
        return Address.objects.get_or_create(user=self.request.user) 
        
    def form_valid(self, form):
        address = form.save(commit=False)
        address.user = self.request.user
        address.save()        
        return super().form_valid(form)


# ----------------------------- update address --------------------
class ProfileAddressUpdate(LoginRequiredMixin, generic.UpdateView, SuccessMessageMixin):
    model = Address
    fields = ['state', 'city', 'street', 'postal_code', \
              'company_name', 'country', 'phone_number','latitude','longitude',]
    template_name = 'accounts/profile_address_create_or_update.html'
    success_url = reverse_lazy('accounts:profile_addresses')
    success_message = 'تغییرات ثبت گردید'

    def get_object(self):
        recent_order = Order.objects.order_by('updated_at').filter(user=self.request.user).last()
        if recent_order:
            return recent_order.address
        else:
            return Address.objects.filter(user=self.request.user).last()
        
    def form_valid(self, form):
        # Get the most recent Order for the current user
        address = self.get_object()
        if address:
            initial_data = {
                'state': address.state,
                'city': address.city,
                'street': address.street,
                'postal_code': address.postal_code,
                'company_name': address.company_name,
                'country': address.country,
                'phone_number': address.phone_number,
                'latitude':address.latitude,
                'longitude':address.longitude,
            }
            form.initial = initial_data
        return super().form_valid(form)


# -------------------- show all orders ----------------------------
class ProfileOrders(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        paid_orders = request.user.orders.filter(shipping_status='Paid')
        waiting_payment_orders = request.user.orders.filter(shipping_status='Waiting_Payment')
        registered_orders= request.user.orders.filter(shipping_status='Registered')
        posted_orders = request.user.orders.filter(shipping_status='Posted')
        delivered_orders = request.user.orders.filter(shipping_status='Delivered') 
        returned_orders = request.user.orders.filter(shipping_status='Returned')
        canceled_orders = request.user.orders.filter(shipping_status='Canceled')
        context = {'paid_orders': paid_orders, 'waiting_payment_orders': waiting_payment_orders,
               'posted_orders': posted_orders, 
               'delivered_orders': delivered_orders, 'returned_orders': returned_orders, 
               'canceled_orders': canceled_orders,'registered_orders': registered_orders }

        return render(request, 'accounts/profile_orders.html', context)


# -------------------- show detail of order -----------------------
class ProfileOrderDetail(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        order = get_object_or_404(Order, pk=kwargs['pk'])
        return render(request, 'accounts/profile_order_detail.html', {'order': order})
  

# -------------------- show and edit personal info ----------------
class ProfilePersonalInfo(LoginRequiredMixin, generic.UpdateView, SuccessMessageMixin):
    model = User
    form_class = CustomUserChangeForm
    template_name = 'accounts/profile_personal_info.html'
    success_url = reverse_lazy('accounts:profile_personal_info')
    success_message = 'تغییرات ثبت گردید'

    def get_object(self):
        return User.objects.get(pk=self.request.user.pk) 


# -------------------- show all user comments ---------------------
class ProfileComments(LoginRequiredMixin, generic.View):
    def get(self, request, *args, **kwargs):
        comments = request.user.comments.all()
        return render(request, 'accounts/profile_comments.html', {'comments': comments})


# -------------------- delete comment -----------------------------
class CommentDeleteView(LoginRequiredMixin, generic.DeleteView, SuccessMessageMixin):
    model = ProductComment
    success_url = reverse_lazy('accounts:profile_comments')
    success_message = "کامنت حذف گردید"

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        success_url = self.get_success_url()
        messages.error(request, self.success_message)
        self.object.delete()
        return HttpResponseRedirect(success_url)


class SignUpSuccessView(TemplateView):
    template_name = 'accounts/signup_success.html'