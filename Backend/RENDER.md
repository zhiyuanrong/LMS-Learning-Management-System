# Render free-tier backend

Render settings:
- Runtime: Python 3; branch: main; region: Ohio; root directory: Backend.
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start command: `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60`
- Health check path: `/healthz/`.
- Use a single free instance for this beta setup. The start command applies pending
  migrations; review migrations and back up the database before deploying.

Add the following environment variables in Render (not to Git):
- `DJANGO_SETTINGS_MODULE=config.production`
- `DJANGO_SECRET_KEY`: generate a new random value of at least 50 characters.
- `LMS_DB_ENGINE=postgresql`
- `LMS_DB_HOST`: your Supabase session pooler host, copied from Connect.
- `LMS_DB_PORT=5432`
- `LMS_DB_NAME=postgres`
- `LMS_DB_USER`: the session pooler username, copied from Connect.
- `LMS_DB_PASSWORD`: the database password.
- `LMS_DB_SSLMODE=verify-full`
- `PGSSLROOTCERT=/etc/secrets/supabase-ca.crt`
- `FRONTEND_URL`: actual planned HTTPS Vercel site origin or custom domain (no path).
- `RESEND_API_KEY`: Resend sending API key.
- `DEFAULT_FROM_EMAIL`: verified sending address, or `onboarding@resend.dev`
  for testing with only your Resend account's email.
- `DJANGO_ALLOWED_HOSTS`: optional comma-separated exact hostnames, e.g. custom
  API domain. Render provides RENDER_EXTERNAL_HOSTNAME automatically.

In the Secret Files section upload the Supabase database CA certificate from the
project dashboard as `supabase-ca.crt`. It must be the correct trusted CA for the
pooler endpoint. Do not bypass certificate verification if a connection fails.

Remove any inherited SMTP environment settings; production uses Resend HTTPS.
Keep local settings unchanged. Configure Vercel's server-side DJANGO_API_URL to
the HTTPS Render backend URL. Do not set NEXT_PUBLIC_SUPABASE variables.

After deployment check the public HTTPS health route, static admin assets,
database-backed course APIs, and a real verification/reset email and sign-in.
HSTS starts at 300 seconds, without subdomain inclusion or preload. The
two optional HSTS deployment warnings are intentional until HTTPS is verified.
The Docker grader is not deployed with this service; coding submissions need
a separately secured worker. Do not enable public grading until it is ready.
