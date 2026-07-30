from .base import *  # noqa

DEBUG = True

# CORS_ALLOW_ALL_ORIGINS + credentials (cookies) can't be combined per browser spec —
# browsers reject wildcard origin when credentials are included. Since the frontend
# needs to send the Django session cookie for authenticated API calls (session auth,
# used for local dev before JWT/Phase 4 lands), we allowlist the frontend origin
# explicitly instead.
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
CORS_ALLOW_CREDENTIALS = True

# Django's CSRF protection separately checks the request Origin against this list —
# CORS_ALLOWED_ORIGINS above only governs whether the browser allows the response to
# be read, not whether Django accepts the request in the first place.
CSRF_TRUSTED_ORIGINS = ["http://localhost:3000"]
