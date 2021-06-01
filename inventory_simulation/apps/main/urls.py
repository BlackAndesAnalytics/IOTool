"""inventory simulation URL Configuration"""

from django.urls import path
from .views import HomePageView, OptimizationView

#Comment when migrate
from .dash_apps import optimization_dashboard, simulation_dashboard

urlpatterns = [
    path("", HomePageView.as_view(), name="individual"),
    path("optimization",OptimizationView.as_view(), name = "global")
]
