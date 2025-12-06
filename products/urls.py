from django.urls import path
from .views import (
                    ProductView, 
                    ProductDetailView, 
                    ProductCategoryView,
                    ProductCategoryView2,
                    ProductCategoryView3,
                    TagView,
)

                    

app_name = 'products'

urlpatterns = [
    path('shop/', ProductView.as_view(), name='products'),
    path('product-category/<str:base_cat_slug>/<str:cat_slug>/<str:sub_cat_slug>/', ProductCategoryView3.as_view(), name='products-category-3'), 
    path('product-category/<str:slug>/', ProductCategoryView.as_view(), name='products-category'),
    path('product-category/<str:base_cat_slug>/<str:cat_slug>/', ProductCategoryView2.as_view(), name='products-category-2'),
    path('product/<str:slug>/', ProductDetailView.as_view(), name='product_detail'),  
    path('product-tag/<str:tagname>/', TagView.as_view(), name='tag_view'),

]
