"""API URL routes for WebMorph (AdaptUI)."""
from django.urls import path

from .views import (
    AdaptView,
    AuthLoginView,
    AuthLogoutView,
    AuthRegisterView,
    EvaluationView,
    FeedbackView,
    HealthView,
    HistoryDetailView,
    HistoryListView,
    PreferencesView,
    ResetDemoView,
    SendOtpView,
    UploadCsvView,
    VerifyOtpView,
)

urlpatterns = [
    path('health/', HealthView.as_view(), name='api-health'),
    path('adapt/', AdaptView.as_view(), name='api-adapt'),
    path('feedback/', FeedbackView.as_view(), name='api-feedback'),
    path('history/', HistoryListView.as_view(), name='api-history-list'),
    path('history/<int:pk>/', HistoryDetailView.as_view(), name='api-history-detail'),
    path('preferences/', PreferencesView.as_view(), name='api-preferences'),
    path('upload-csv/', UploadCsvView.as_view(), name='api-upload-csv'),
    path('reset/', ResetDemoView.as_view(), name='api-reset'),
    path('evaluation/', EvaluationView.as_view(), name='api-evaluation'),
    path('auth/register/', AuthRegisterView.as_view(), name='api-auth-register'),
    path('auth/login/', AuthLoginView.as_view(), name='api-auth-login'),
    path('auth/send-otp/', SendOtpView.as_view(), name='api-auth-send-otp'),
    path('auth/verify-otp/', VerifyOtpView.as_view(), name='api-auth-verify-otp'),
    path('auth/logout/', AuthLogoutView.as_view(), name='api-auth-logout'),
]
