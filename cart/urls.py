from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('item_add/<int:id>/', views.item_add, name='item_add'),
    path('item_add/<int:id>/<str:product_type>/', views.item_add, name='item_add'), # optional: send single or pack.
    path('item_clear/<int:id>/', views.item_clear, name='item_clear'),
    path('update_quantity/<int:id>/', views.update_quantity, name='update_quantity'),
    path('cart_clear/', views.cart_clear, name='cart_clear'),
    path('cart_detail/',views.cart_detail,name='cart_detail'),
    # path('users_with_full_carts/',views.users_with_full_carts_view,),
]