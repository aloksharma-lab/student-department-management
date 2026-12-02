from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DashboardSummaryView, StudentViewSet

router = DefaultRouter()
router.register(r"students", StudentViewSet, basename="student")

urlpatterns = [
    path("", include(router.urls)),
    path("dashboard/summary/", DashboardSummaryView.as_view(), name="dashboard-summary"),
]
