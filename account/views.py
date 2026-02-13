# -*- encoding: utf-8 -*-
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy,reverse
from django.contrib.auth import authenticate, login
from .forms import LoginForm, SignUpForm, CustomUserChangeForm,UserProfileForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import VerificationCode, User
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
from django.views.generic import TemplateView



def sms_login_signup_view(request):
    template_name = 'account/sms_login_form.html'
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
                    return redirect('account:sms-login-verification', phone=the_user.phone)
                else:
                    context['error'] = "خطا در ارسال پیامک رمز ورود!"
                    return redirect('account:sms-login-verification', phone=the_user.phone)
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
                    return redirect('account:sms-login-verification', phone=the_user.phone)
                else:
                    context['error'] = "خطا در ارسال پیامک رمز ورود!"
                    return redirect('account:sms-login-verification', phone=the_user.phone)

        else:
            context['error'] = "شماره تلفن وارد نشده است!"
    return render(request, template_name, context)


def sms_login_verification_view(request, phone):
    template_name = 'account/sms_login_confirm.html'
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
    template_name = 'account/signup.html'

    def get(self, request, *args, **kwargs):
        form = SignUpForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = SignUpForm(request.POST)
        if form.is_valid():
            the_user = form.save()
            return redirect('account:signup-success')
        messages.error(request, "لطفاً اطلاعات را صحیح وارد کنید.")
        return render(request, self.template_name, {'form': form})


class SignUpVerificationView(generic.View):
    template_name = 'account/signup_verification.html'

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
                return redirect('account:signup-verification', user_id=user.id)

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
        return redirect('account:phone-verification-check')
    else:
        data = {
            "receptor": the_user.phone,
            "code": new_vertify_code.code,
        }   

     
        if send_sms(data, 'phone_verify', the_user, the_user.phone, 678825):
            return redirect('account:sms-login-verification',  phone=the_user.phone)
        else:
            messages.error(request, "خطا در ارسال پیامک کد تایید!")
            return redirect('account:sms-login-verification',  phone=the_user.phone)


class SignUpSuccessView(TemplateView):
    template_name = 'account/signup_success.html'