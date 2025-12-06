from django.urls import path
from . views import *

app_name = 'dashboard'


urlpatterns = [
    path('', HomeView.as_view(), name='home'),

    path('orders/', OrderView.as_view(), name='orders'),
    path('orders/<int:pk>/', OrderUpdateView.as_view(), name='update-order'),

    path('products/', ProductView.as_view(), name='products'),
    path('products/create/', ProductCreateView.as_view(), name='product-create'),
    path('products/<int:pk>/', ProductUpdateView.as_view(), name='update-product'),

    
    path('coupons/', CouponView.as_view(), name='coupons'),
    path('coupons/<int:pk>/', CouponUpdateView.as_view(), name='update-coupon'),
    path('coupons/create/', CouponCreateView.as_view(), name='coupon_create'),

    path('sell_control/<int:pk>', SellControlCreateEditView.as_view(), name='sell-control-create-create'),
    path('sell_control/', SellControlCreateEditView.as_view(), name='sell-control-create-edit'),

    path('messages/', MessagesView.as_view(), name='messages'),
    path('messages/<int:pk>/', MessageDetailView.as_view(), name='message_detail'),

]
