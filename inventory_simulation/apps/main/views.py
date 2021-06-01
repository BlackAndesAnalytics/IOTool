from django.shortcuts import render
from django.views.generic import TemplateView
import json


class HomePageView(TemplateView):
    def get(self, request, *args, **kwargs):
        context = {'active_tab': 'individual', 
                    'title': 'INDIVIDUAL VIEW'}
        dash_context = request.session.get("django_plotly_dash", dict())
        request.session["django_plotly_dash"] = dash_context
        return render(request, "main/simulation.html", context=context)


class OptimizationView(TemplateView):
    def get(self, request, *args, **kwargs):
        context = {'active_tab': 'global',
                    'title': 'GLOBAL VIEW'}
        dash_context = request.session.get("django_plotly_dash", dict())
        request.session["django_plotly_dash"] = dash_context
        return render(request, "main/optimization.html", context=context)