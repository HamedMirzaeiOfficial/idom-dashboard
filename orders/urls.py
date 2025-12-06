from django.urls import path
from .views import OrdersView, OrderCheckoutView, PaymentInfoView, FactorView, SuccessSaveDataView

app_name = 'orders'

urlpatterns = [
    path('', OrdersView.as_view(), name='orders'),
    path('checkout/<int:order_id>/', OrderCheckoutView.as_view(), name='order_checkout'),
    path('checkout/', OrderCheckoutView.as_view(), name='order_checkout'),
    path('payment_info/', PaymentInfoView.as_view(), name='payment_info'),
    path('factor/<int:pk>/', FactorView.as_view(), name='factor_view'),
    path('success_save_data/', SuccessSaveDataView.as_view(), name='success_save_data'), 
]
