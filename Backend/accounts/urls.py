from django.urls import path
from . import views, avatars
from learning.progress_reset import reset_learning_progress
from .google_signin import account_google_sign_in

urlpatterns = [
    path("username-available/", views.account_username_available, name="account-username-available"),
    path("update-name/", views.account_update_name, name="account-update-name"),
    path("update-avatar/", avatars.update_avatar, name="account-update-avatar"),
    path("reset-learning-progress/", reset_learning_progress, name="account-reset-learning-progress"),
    path("avatars/<uuid:version>/", avatars.avatar_image, name="account-avatar"),
    path("request-email-change/", views.account_request_email_change, name="account-request-email-change"),
    path("confirm-email-change/", views.account_confirm_email_change, name="account-confirm-email-change"),
    path("csrf/", views.account_csrf, name="account-csrf"),
    path("google-sign-in/", account_google_sign_in, name="account-google-sign-in"),
    path("sign-in/", views.account_sign_in, name="account-sign-in"),
    path("sign-up/", views.account_sign_up, name="account-sign-up"),
    path("sign-out/", views.account_sign_out, name="account-sign-out"),
    path("verify-email/", views.account_verify_email, name="account-verify-email"),
    path("verification-status/", views.account_verification_status, name="account-verification-status"),
    path("forgot-password/", views.account_forgot_password, name="account-forgot-password"),
    path("check-reset/", views.account_check_reset, name="account-check-reset"),
    path("reset-password/", views.account_reset_password, name="account-reset-password"),
    path("resend-verification/", views.account_resend_verification, name="account-resend-verification"),
]
