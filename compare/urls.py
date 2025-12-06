from django.urls import path
from .views import CompareListView, CompareListAddView, CompareListDeleteView

app_name = 'compare'

urlpatterns = [
    path('', CompareListView.as_view(), name='compare_list'),
    path('delete_item/<int:item_id>/', CompareListDeleteView.as_view(), name='delete_item'),
    path('add_item/<int:product_id>/', CompareListAddView.as_view(), name='add_item'),
]