from django.db.models import Q,F
from django.views import generic
from django.shortcuts import render
from datetime import datetime, timedelta
from .forms import ContactForm
from django.contrib import messages
from django.http import *



class HomeView(generic.TemplateView):
    template_name = 'main/index.html'
    

class DashboardView(generic.TemplateView):
    template_name = 'main/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add any data needed for dashboard here
        # For now, return empty context - widgets will handle their own data
        return context


def handler404(request, exception, template_name="404.html"):
    return render(request, template_name, status=404)

class AboutView(generic.TemplateView):
    template_name = 'main/about.html'


class EduView(generic.TemplateView):
    template_name = 'main/edu.html'


class PrivicyView(generic.TemplateView):
    template_name = 'main/privacy.html'
    

class Privicy2View(generic.TemplateView):
    template_name = 'main/privacy2.html'


class RobotsView(generic.TemplateView):
    template_name = 'main/robots.html'


class ConfigurationView(generic.TemplateView):
    template_name = 'main/configuration.html'


class EventsView(generic.TemplateView):
    template_name = 'main/events.html'


class EventDetailView(generic.TemplateView):
    template_name = 'main/event_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event_id'] = self.kwargs.get('event_id', 1)
        return context


class TalkToCamerasView(generic.TemplateView):
    template_name = 'main/talk_to_cameras.html'
