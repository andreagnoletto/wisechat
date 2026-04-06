"""
Development settings -- extends base.
"""

from .base import *  # noqa: F401, F403

DEBUG = True

# ─── CORS: allow all in development ───────────────────────────────────────
CORS_ALLOW_ALL_ORIGINS = True

# ─── Email: print to console ──────────────────────────────────────────────
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ─── Channels: in-memory fallback if Redis unavailable ─────────────────────
# (Overridden by base.py CHANNEL_LAYERS when Redis is up)

# ─── Django Extensions ─────────────────────────────────────────────────────
INSTALLED_APPS += ["django_extensions"]  # noqa: F405

# ─── Disable throttling in dev ─────────────────────────────────────────────
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = ()  # noqa: F405
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {}  # noqa: F405
