import os

from ..base_settings import *

# Comma separated list of the domain names or IP addresses CLAHub is served from
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("CLAHUB_HOSTS", "clahub.reachkovol.com").split(",")
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = ["https://" + host for host in ALLOWED_HOSTS]
SECRET_KEY = "vn2d2Ay46gqUzHFtfnjSrdPzy9ybNNDSCGC5nJbvXqtAmhr6h9i8ccVq"

# HTTPS
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SECURE_HSTS_SECONDS = 15768000
SECURE_HSTS_PRELOAD = True
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_BROWSER_XSS_FILTER = True