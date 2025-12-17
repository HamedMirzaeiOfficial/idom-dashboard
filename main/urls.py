from django.urls import path
from .views import HomeView, AboutView, ContactView, PrivicyView, Privicy2View, import_customers, EduView, RobotsView, ConfigurationView, EventsView, EventDetailView, TalkToCamerasView, EmployeesView

app_name = 'main'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('درباره-ما/', AboutView.as_view(), name='about'),
    path('edu/', EduView.as_view(), name='edu'),
    path('privacy/', PrivicyView.as_view(), name='privacy'),
    path('تماس-با-ما/', ContactView.as_view(), name='contact'),
    path('سیاست-حفظ-حریم-خصوصی-2/', Privicy2View.as_view(), name='privacy2'),
    path('robots.txt/', RobotsView.as_view()),
    path('import_customers/', import_customers),
    path('configuration/', ConfigurationView.as_view(), name='configuration'),
    path('events/', EventsView.as_view(), name='events'),
    path('events/<int:event_id>/', EventDetailView.as_view(), name='event_detail'),
    path('talk-to-cameras/', TalkToCamerasView.as_view(), name='talk_to_cameras'),
    path('employees/', EmployeesView.as_view(), name='employees'),
]
