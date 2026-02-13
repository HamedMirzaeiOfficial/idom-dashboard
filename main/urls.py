from django.urls import path
from .views import *

app_name = 'main'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('edu/', EduView.as_view(), name='edu'),
    path('privacy/', PrivicyView.as_view(), name='privacy'),
    path('robots.txt/', RobotsView.as_view()),
    path('configuration/', ConfigurationView.as_view(), name='configuration'),
    path('events/', EventsView.as_view(), name='events'),
    path('events/<int:event_id>/', EventDetailView.as_view(), name='event_detail'),
    path('talk-to-cameras/', TalkToCamerasView.as_view(), name='talk_to_cameras'),
]
