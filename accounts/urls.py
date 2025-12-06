# -*- encoding: utf-8 -*-
from . import views

from django.urls import path
from .views import *
from django.contrib.auth.views import LogoutView

app_name = 'accounts'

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

    # profile urls:
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile_addresses/', views.ProfileAddresses.as_view(), name='profile_addresses'),
    path('profile_address_create/', views.ProfileAddressCreate.as_view(), name='profile_address_create'), 
    path('profile_address_update/<int:pk>/', views.ProfileAddressUpdate.as_view(), name='profile_address_update'),
    path('profile_orders/', views.ProfileOrders.as_view(), name='profile_orders'), 
    path('profile_order_detail/<int:pk>/', views.ProfileOrderDetail.as_view(), name='profile_order_detail'), 
    path('profile_personal_info/', views.ProfilePersonalInfo.as_view(), name='profile_personal_info'), 
    path('profile_comments/', views.ProfileComments.as_view(), name='profile_comments'), 
    path('comment_delete/<int:pk>/', views.CommentDeleteView.as_view(), name='comment_delete'),
]