from django.urls import path
from .views import EmployeeListView, EmployeeAddView

app_name = 'employees'

urlpatterns = [
    path('', EmployeeListView.as_view(), name='list'),
    path('add/', EmployeeAddView.as_view(), name='add')
]