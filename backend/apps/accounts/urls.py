from django.urls import path

from .views import RegisterView, ResendVerificationView, VerifyEmailView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("email/verify/", VerifyEmailView.as_view(), name="email-verify"),
    path("email/resend", ResendVerificationView.as_view(), name="email-resend"),
]
