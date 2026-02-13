# -*- encoding: utf-8 -*-
from . import views

from django.urls import path
from .views import *
from django.contrib.auth.views import LogoutView

app_name = 'account'

urlpatterns = [
    #-----------------------------Login urls ---------------------------------------
    path('login/', sms_login_signup_view, name="login"),
    path('login/sms/', sms_login_signup_view, name="login"),
    path('login/sms/verification/<str:phone>/', sms_login_verification_view, name="sms-login-verification"),

    #-----------------------------Logout url ---------------------------------------
    path("logout/", LogoutView.as_view(), name="logout"),

    #-----------------------------Signup urls ---------------------------------------
    path('signup/', SignUpView.as_view(), name='signup'),
    path('signup/success/', SignUpSuccessView.as_view(), name='signup-success'),
    path('signup/verification/<int:user_id>/', SignUpVerificationView.as_view(), name='signup-verification'),
    path('verification/phone/send/', send_phone_verification, name='send-phone-verification'),
]