from django.urls import path
from .views import (
    OperatorRegisterView,
    OperatorProfileView,
    OperatorUpdateView,
    OperatorDashboardView
)

urlpatterns = [
    path("operator/register/", OperatorRegisterView.as_view()),
    path("operator/profile/", OperatorProfileView.as_view()),
    path("operator/profile/update/", OperatorUpdateView.as_view()),
    path("operator/dashboard/", OperatorDashboardView.as_view()),
]