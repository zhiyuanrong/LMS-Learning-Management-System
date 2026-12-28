# Google sign-in

The existing Django user and session remain the source of truth for all
learning data. No Supabase Auth or Google API access/refresh tokens are used.

## Setup

- Google Auth Platform: Web application OAuth client, authorized JavaScript
  origins `http://localhost:3000` and `https://999hubuciics.com`. The GIS
  popup/JavaScript callback does not need a redirect URI.
- Vercel: `NEXT_PUBLIC_GOOGLE_CLIENT_ID`.
- Render: `GOOGLE_CLIENT_ID`, with the identical client ID. No client secret
  is needed for this ID-token-only flow.
- Local development: use the same values in the local Next.js environment and
  Django shell environment; do not commit environment files.
- Install Backend/requirements.txt and apply migrations via the existing
  Render deployment pipeline. Build the frontend again so Next.js includes
  the public client ID. Deploy backend before using the frontend button.
- Keep Google in testing while testing the flow; review Google's current
  publishing/branding requirements and publish a truthful privacy policy
  before launching broadly.

## Behavior

- Django verifies Google's ID token signature, audience, issuer and expiry
  using google-auth, checks the nonce from the Next.js sign-in initiation,
  and uses a unique Google subject to identify a linked account.
- New verified Gmail/Google Workspace users choose a unique username;
  they do not receive a redundant verification email or need a password.
- Existing users confirm their 999 HUB password before linking, even when
  the token email matches. Existing account IDs and learning data stay intact.
- For a non-Google-hosted email, first register and verify through the existing
  email flow, then link Google using the existing password. Google is not
  necessarily authoritative for that mailbox.
- Google-only accounts must continue signing in with Google. Existing
  password-based email-change and password-reset operations are not expanded
  in this patch. A separate authenticated credential-management UI can add
  or change login methods later. A changed Google email does not overwrite
  the registered 999 HUB email.

## Tests

Run with an isolated SQLite test database:
```sh
cd Backend
LMS_DB_ENGINE=sqlite python manage.py test accounts
```

The Google tests mock Google's verified token claims to exercise account
creation, linking, nonce rejection, duplicate checks, and session behavior.
A real Google sign-in test with the configured client is required after deploy.
