import json
from hashlib import sha256

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")


def credentials(request):
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return body if isinstance(body, dict) else {}


def email_address(data):
    email = data.get("email")
    if not isinstance(email, str) or len(email) > 254:
        return None
    email = email.strip().lower()
    try:
        validate_email(email)
    except ValidationError:
        return None
    return email


def throttled(scope, email):
    digest = sha256(email.encode()).hexdigest()
    key = f"lms-auth:{scope}:{digest}"
    if cache.add(key, 1, timeout=300):
        return False
    try:
        return cache.incr(key) > 12
    except ValueError:
        cache.add(key, 1, timeout=300)
        return False


@never_cache
@require_GET
def account_csrf(request):
    return JsonResponse({"token": get_token(request)})


@never_cache
@require_POST
def account_sign_in(request):
    data = credentials(request)
    email = email_address(data)
    password = data.get("password")
    if not email or not isinstance(password, str) or not 0 < len(password) <= 256:
        return JsonResponse({"error": "Enter a valid email and password."}, status=400)
    if throttled("sign-in", email):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)

    users = get_user_model().objects
    matches = list(users.filter(email__iexact=email).values_list("username", flat=True)[:2])
    if len(matches) != 1:
        # Match the password hashing work performed by Django for a failed login.
        get_user_model()().set_password(password)
        return JsonResponse({"error": "Email or password is incorrect."}, status=401)
    user = authenticate(request, username=matches[0], password=password)
    if user is None:
        return JsonResponse({"error": "Email or password is incorrect."}, status=401)
    login(request, user)
    return JsonResponse({"username": user.get_username()})


@never_cache
@require_POST
def account_sign_up(request):
    data = credentials(request)
    email = email_address(data)
    username, password, confirm = (data.get(key) for key in ("username", "password", "confirm"))
    if not email or not all(isinstance(value, str) for value in (username, password, confirm)):
        return JsonResponse({"error": "Enter a username, valid email, and password."}, status=400)
    if len(username) > 150 or len(password) > 256 or len(confirm) > 256:
        return JsonResponse({"error": "The username or password is too long."}, status=400)
    if throttled("sign-up", email):
        return JsonResponse({"error": "Too many attempts. Try again in a few minutes."}, status=429)

    users = get_user_model().objects
    if users.filter(email__iexact=email).exists():
        return JsonResponse({"error": "An account already uses that email."}, status=409)
    form = SignupForm(data={"username": username, "email": email, "password1": password, "password2": confirm})
    if not form.is_valid():
        return JsonResponse({"error": next(iter(form.errors.values()))[0]}, status=400)
    try:
        with transaction.atomic():
            user = form.save()
    except IntegrityError:
        return JsonResponse({"error": "That username is already taken."}, status=409)
    login(request, user)
    return JsonResponse({"username": user.get_username()}, status=201)


@never_cache
@require_POST
def account_sign_out(request):
    logout(request)
    return JsonResponse({"signed_out": True})
