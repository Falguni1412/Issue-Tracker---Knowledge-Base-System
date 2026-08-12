from django.urls import path
from .views import DashboardStatsView, TeamWorkloadView, ProductivityTrendsView

urlpatterns = [
    path('stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('team-workload/', TeamWorkloadView.as_view(), name='team-workload'),
    path('trends/', ProductivityTrendsView.as_view(), name='productivity-trends'),
]
