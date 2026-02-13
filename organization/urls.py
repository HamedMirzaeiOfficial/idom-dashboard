from django.urls import path
from . import views

app_name = 'organization'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.company_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
