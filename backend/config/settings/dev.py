from .base import *  # noqa: F401, F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Cookie
AUTH_REFRESH_COOKIE_SECURE = False

# Email
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "no-reply@highlandstudio.local"

FRONTEND_URL = "http://localhost:3000"
