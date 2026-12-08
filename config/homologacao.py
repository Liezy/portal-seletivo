import os

import dj_database_url

from .settings import *


DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", os.getenv("RENDER_EXTERNAL_HOSTNAME", "")).split(",")
    if host.strip()
]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 3600
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

MIDDLEWARE = [
    MIDDLEWARE[0],
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[1:],
]

if os.getenv("HOMOLOGACAO_RESTRITA", "").strip().lower() in {"1", "true"}:
    HOMOLOGACAO_USUARIO = os.getenv("HOMOLOGACAO_USUARIO")
    HOMOLOGACAO_SENHA = os.getenv("HOMOLOGACAO_SENHA")
    if not HOMOLOGACAO_USUARIO or not HOMOLOGACAO_SENHA:
        raise ValueError("Preencha as credenciais de acesso à homologação.")
    MIDDLEWARE.insert(1, "config.middleware.AcessoHomologacao")

DATABASES = {
    "default": dj_database_url.parse(
        os.environ["DATABASE_URL"], conn_health_checks=True,
    ),
}
DATABASES["default"].setdefault("OPTIONS", {}).setdefault("sslmode", "require")
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

if os.getenv("NEON_STORAGE_BUCKET"):
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": os.environ["NEON_STORAGE_BUCKET"],
            "endpoint_url": os.environ["NEON_STORAGE_ENDPOINT"],
            "access_key": os.environ["NEON_STORAGE_ACCESS_KEY"],
            "secret_key": os.environ["NEON_STORAGE_SECRET_KEY"],
            "region_name": os.getenv("NEON_STORAGE_REGION", "us-east-1"),
            "addressing_style": "path",
            "signature_version": "s3v4",
            "default_acl": None,
            "file_overwrite": False,
        },
    }
