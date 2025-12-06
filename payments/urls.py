from django.urls import path
from .views import VerifyView, success_payment_home
app_name = 'payments'

urlpatterns = [
    path('verify/', VerifyView.as_view(), name='verify'), 
    path('success_payment_home/', success_payment_home, name='success_payment_home'), 
]