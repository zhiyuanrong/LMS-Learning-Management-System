from django.urls import path
from . import views

urlpatterns = [
    path("csrf/", views.account_csrf, name="account-csrf"),
    path("sign-in/", views.account_sign_in, name="account-sign-in"),
    path("sign-up/", views.account_sign_up, name="account-sign-up"),
    path("sign-out/", views.account_sign_out, name="account-sign-out"),
    path("verify-email/", views.account_verify_email, name="account-verify-email"),
    path("resend-verification/", views.account_resend_verification, name="account-resend-verification"),
]
