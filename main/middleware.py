from django.http import HttpResponseGone
from django.shortcuts import render

class FeedGoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.endswith('/feed/') or request.path.endswith('/feed'):
            return render(request, '410.html', status=410)
        response = self.get_response(request)
        return response
