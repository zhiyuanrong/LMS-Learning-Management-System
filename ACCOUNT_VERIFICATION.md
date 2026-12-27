# 999 HUB — Account verification and project organization

## Where each feature belongs

| Directory / file | Responsibility |
| --- | --- |
| Backend/config/ | Django settings, infrastructure, top-level URL routing |
| Backend/accounts/ | Authentication and email verification (new app) |
| Backend/accounts/models.py | The verified email and timestamp, linked to the existing Django user |
| Backend/accounts/forms.py | Signup validation and password handling |
| Backend/accounts/tokens.py | Signed, expiring email-verification tokens |
| Backend/accounts/emails.py | Verification email content and delivery |
| Backend/accounts/views.py | Signup, login, logout, CSRF, verify and resend APIs |
| Backend/accounts/urls.py | Routes under /api/account/ |
| Backend/accounts/migrations/ | Database schema history |
| Backend/accounts/tests.py | Account API tests |
| Backend/learning/ | Course content, quizzes, dashboard, study progress |
| Backend/Forum/ | Forum posts, replies and bookmarks |
| Frontend/lms/src/app/account/ | Existing account UI and server actions |
| Frontend/lms/src/app/sign-in/ and sign-up/ | Login and signup routes |
| Frontend/lms/src/app/verify-email/ | New verification and resend UI |
| Grader/ | Isolated code-grading service |

The existing /api/account/ URLs remain unchanged. Django's built-in auth.User
remains the user table. Do not set AUTH_USER_MODEL or add another AbstractUser at
this stage: that is a separate, complex migration for an existing database.

## Apply and test

Apply the provided patch to the LMS working tree that contains the experimental
User class in Backend/learning/models.py. The patch removes that class intentionally.

Once applied, from the LMS root:

```sh
cd Backend
source .venv/bin/activate
python manage.py migrate
python manage.py test
python manage.py runserver
```

In another terminal:

```sh
cd ~/Desktop/LMS/Frontend/lms
npm run dev
```

1. Visit http://localhost:3000/sign-up and create a test account.
2. Django prints a verification link to its console, instead of sending mail.
3. Open it in the browser and press Verify email.
4. Sign in using the same credentials. Before verification, login returns 403.
5. Try the resend form at /verify-email. It permits one delivery per account per minute.
6. On a first login after the change, existing LMS users also need a verification
   link; existing sessions are not revoked by this patch. The Django admin login
   remains separate. The local test admin can use the console link.

## Real email delivery

By default, no third-party service or credentials are needed. Django 6.1 uses
MAILERS in settings.py. For a real SMTP provider, configure environment variables
in your backend hosting service (not the frontend and not Git):

```sh
export DJANGO_SECRET_KEY='<new unique random secret>'
export FRONTEND_URL='https://your-actual-lms-domain'
export EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend'
export EMAIL_HOST='<provider SMTP hostname>'
export EMAIL_PORT='587'
export EMAIL_HOST_USER='<provider SMTP user>'
export EMAIL_HOST_PASSWORD='<provider SMTP password>'
export EMAIL_USE_TLS='true'
export DEFAULT_FROM_EMAIL='999 HUB <noreply@your-verified-domain>'
```

Then restart Django. Set your host and database configuration as part of deployment,
and configure SPF, DKIM and DMARC with the provider. Use a shared cache (e.g. Redis)
and edge/IP rate limiting in production; Django's default local-memory cache is
per process. Make sure verification URLs and tokens are excluded from access logs
and analytics. Use HTTPS for production. The built-in User email field does not
have a database uniqueness constraint: existing case-insensitive signup validation
and ambiguity checks are retained, but a future migration should enforce
database-level email uniqueness after auditing duplicate existing addresses.
If you implement an email change feature later, delete the existing verification
record and invalidate old sessions when changing the email.

No real provider is configured, no production mail was sent, and no existing
database or deployment is changed by preparing this patch.
